"""Core inventory and order management operations built on manual DSA structures."""

from datetime import datetime
import json
import os

from algorithms.searching import binary_search, binary_search_all, linear_search
from algorithms.sorting import merge_sort, quick_sort
from data_structures.hash_table import HashTable
from data_structures.heap import MaxHeap, MinHeap
from data_structures.linked_list import SinglyLinkedList
from data_structures.queue import Queue
from data_structures.stack import Stack


class Product:
    """Represents a retail product record stored in the inventory HashTable."""

    def __init__(self, product_id, name, price, stock, category="General", units_sold=0):
        self.product_id = product_id
        self.name = name
        self.price = price
        self.stock = stock
        self.category = category
        self.units_sold = units_sold

    def to_dict(self):
        """Serialize product fields for JSON persistence or undo snapshots."""
        return {
            "product_id": self.product_id,
            "name": self.name,
            "category": self.category,
            "price": self.price,
            "stock": self.stock,
            "units_sold": self.units_sold,
        }


class InventoryManagementSystem:
    """Coordinates products, sorting/searching, FIFO orders, heaps, undo stack, and history."""

    def __init__(self, data_file=None, undo_limit=25, low_stock_threshold=10):
        self.data_file = data_file
        self.low_stock_threshold = self.validate_threshold(low_stock_threshold)

        self.products = HashTable()
        self.customer_orders = HashTable()
        self.pending_orders = Queue()
        self.order_history = SinglyLinkedList()
        self.stock_movements = SinglyLinkedList()
        self.undo_stack = Stack(max_size=undo_limit)

        self._order_seq = 1000
        self._movement_seq = 1000

        if data_file and os.path.exists(data_file):
            self.load_from_json(data_file)

    # ------------------------------------------------------------------
    # Validation Helpers
    # ------------------------------------------------------------------
    @staticmethod
    def validate_non_empty(value, field_name):
        """Ensure string input is non-empty after stripping whitespace."""
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field_name} cannot be empty.")
        return value.strip()

    @staticmethod
    def validate_price(price):
        """Ensure price is a positive int or float."""
        if isinstance(price, bool) or not isinstance(price, (int, float)) or price <= 0:
            raise ValueError("Price must be a positive number.")
        return int(price) if isinstance(price, float) and price.is_integer() else price

    @staticmethod
    def validate_stock(stock):
        """Ensure stock quantity is a non-negative integer."""
        if isinstance(stock, bool) or not isinstance(stock, int) or stock < 0:
            raise ValueError("Stock quantity must be a non-negative integer.")
        return stock

    @staticmethod
    def validate_quantity(quantity):
        """Ensure order quantity is a positive integer."""
        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
            raise ValueError("Order quantity must be a positive integer.")
        return quantity

    @staticmethod
    def validate_threshold(threshold):
        """Ensure low-stock threshold is a positive integer."""
        if isinstance(threshold, bool) or not isinstance(threshold, int) or threshold <= 0:
            raise ValueError("Low-stock threshold must be a positive integer.")
        return threshold

    def _next_order_id(self):
        self._order_seq += 1
        return f"O{self._order_seq}"

    def _next_movement_id(self):
        self._movement_seq += 1
        return f"M{self._movement_seq}"

    def _log_stock_movement(self, product_id, delta, reason):
        """Append a stock adjustment entry to the SinglyLinkedList audit trail."""
        movement = {
            "movement_id": self._next_movement_id(),
            "product_id": product_id,
            "delta": delta,
            "reason": reason,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        self.stock_movements.append(movement)
        return movement

    def _record_operation(self, op_type, description, payload):
        """Push a reversible inventory/order action onto the LIFO undo stack."""
        self.undo_stack.push(
            {
                "op_type": op_type,
                "description": description,
                "payload": payload,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
        )

    # ------------------------------------------------------------------
    # Product Management (HashTable)
    # ------------------------------------------------------------------
    def add_product(self, product_id, name, price, stock, category="General"):
        """Add a new product with a unique product_id to the HashTable."""
        pid = self.validate_non_empty(product_id, "Product ID").upper()
        if self.products.contains(pid):
            raise ValueError(f"Product ID '{pid}' already exists.")

        clean_name = self.validate_non_empty(name, "Product name")
        valid_price = self.validate_price(price)
        valid_stock = self.validate_stock(stock)
        clean_category = self.validate_non_empty(category, "Category")

        product = Product(
            product_id=pid,
            name=clean_name,
            price=valid_price,
            stock=valid_stock,
            category=clean_category,
            units_sold=0,
        )
        self.products.put(pid, product)
        mov = self._log_stock_movement(pid, valid_stock, f"Initial stock for {clean_name}")
        self._record_operation(
            "add_product",
            f"Added product {pid} ({clean_name})",
            {"product_id": pid, "movement_id": mov["movement_id"]},
        )
        return product

    def update_product(self, product_id, name=None, price=None, stock=None, category=None):
        """Update fields of an existing product and log undo snapshot."""
        pid = self.validate_non_empty(product_id, "Product ID").upper()
        product = self.products.get(pid)
        if product is None:
            raise ValueError(f"Product ID '{pid}' not found.")

        previous_snapshot = product.to_dict()

        if name is not None:
            product.name = self.validate_non_empty(name, "Product name")
        if price is not None:
            product.price = self.validate_price(price)
        if category is not None:
            product.category = self.validate_non_empty(category, "Category")

        mov_id = None
        if stock is not None:
            new_stock = self.validate_stock(stock)
            delta = new_stock - product.stock
            product.stock = new_stock
            if delta != 0:
                mov = self._log_stock_movement(pid, delta, "Manual stock update")
                mov_id = mov["movement_id"]

        self._record_operation(
            "update_product",
            f"Updated product {pid} ({product.name})",
            {"previous": previous_snapshot, "movement_id": mov_id},
        )
        return product

    def delete_product(self, product_id):
        """Delete a product if not referenced by any pending order."""
        pid = self.validate_non_empty(product_id, "Product ID").upper()
        product = self.products.get(pid)
        if product is None:
            raise ValueError(f"Product ID '{pid}' not found.")

        for order in self.pending_orders.to_list():
            for line in order["items"]:
                if line["product_id"] == pid:
                    raise ValueError(
                        f"Cannot delete '{pid}' while pending order {order['order_id']} references it."
                    )

        snapshot = product.to_dict()
        self.products.remove(pid)
        self._record_operation(
            "delete_product",
            f"Deleted product {pid} ({snapshot['name']})",
            {"snapshot": snapshot},
        )
        return snapshot

    # ------------------------------------------------------------------
    # Search, Display & Sorting (Manual Merge/Quick Sort & Binary/Linear Search)
    # ------------------------------------------------------------------
    def search_product(self, query):
        """Search products by ID (HashTable + Binary Search) or name (Binary + Linear Search)."""
        clean_query = self.validate_non_empty(query, "Search query")
        upper_query = clean_query.upper()

        # 1. Exact ID lookup via HashTable + Binary Search verification
        if self.products.contains(upper_query):
            sorted_by_id = merge_sort(self.products.values(), key=lambda p: p.product_id)
            idx = binary_search(sorted_by_id, upper_query, key=lambda p: p.product_id)
            if idx != -1:
                return {
                    "results": [sorted_by_id[idx]],
                    "method": "HashTable O(1) lookup + Binary Search on Product ID",
                }

        all_products = self.products.values()
        if not all_products:
            return {"results": [], "method": "Inventory is empty"}

        # 2. Exact name lookup using Merge Sort + Binary Search
        sorted_by_name = merge_sort(all_products, key=lambda p: p.name.lower())
        exact_matches = binary_search_all(
            sorted_by_name, clean_query.lower(), key=lambda p: p.name.lower()
        )
        if exact_matches:
            return {
                "results": exact_matches,
                "method": "Merge Sort + Binary Search (exact product name)",
            }

        # 3. Partial match by name, category, or ID using Linear Search
        lower_query = clean_query.lower()
        partial = linear_search(
            sorted_by_name,
            predicate=lambda p: (
                lower_query in p.name.lower()
                or lower_query in p.category.lower()
                or lower_query in p.product_id.lower()
            ),
        )
        return {
            "results": partial,
            "method": "Linear Search (partial name/category/ID match)",
        }

    def get_inventory(self, category=None):
        """Return inventory products sorted by product_id (optionally filtered by category)."""
        items = self.products.values()
        if category is not None:
            cat_clean = self.validate_non_empty(category, "Category").lower()
            items = linear_search(items, predicate=lambda p: p.category.lower() == cat_clean)
        return merge_sort(items, key=lambda p: p.product_id)

    def get_category_summary(self):
        """Aggregate product count, units, and valuation per category."""
        cat_map = HashTable()
        for product in self.products.values():
            entry = cat_map.get(product.category)
            if entry is None:
                entry = {
                    "category": product.category,
                    "product_count": 0,
                    "total_stock": 0,
                    "inventory_value": 0,
                }
                cat_map.put(product.category, entry)
            entry["product_count"] += 1
            entry["total_stock"] += product.stock
            entry["inventory_value"] += product.price * product.stock
        return merge_sort(cat_map.values(), key=lambda row: row["category"].lower())

    def sort_products(self, sort_by="price", algorithm="merge", reverse=False):
        """Sort products manually by price, quantity, name, id, or units_sold."""
        key_map = {
            "price": lambda p: (p.price, p.product_id),
            "quantity": lambda p: (p.stock, p.product_id),
            "stock": lambda p: (p.stock, p.product_id),
            "name": lambda p: (p.name.lower(), p.product_id),
            "id": lambda p: p.product_id,
            "units_sold": lambda p: (p.units_sold, p.product_id),
            "sales": lambda p: (p.units_sold, p.product_id),
        }
        if sort_by not in key_map:
            raise ValueError(
                "sort_by must be one of: price, quantity, stock, name, id, sales, units_sold."
            )
        if algorithm not in ("merge", "quick"):
            raise ValueError("algorithm must be 'merge' or 'quick'.")

        sorter = merge_sort if algorithm == "merge" else quick_sort
        return sorter(self.products.values(), key=key_map[sort_by], reverse=reverse)

    def get_sorted_products(self, sort_by="price", algorithm="merge", reverse=False):
        """Alias for sort_products for consistent reporting/UI access."""
        return self.sort_products(sort_by=sort_by, algorithm=algorithm, reverse=reverse)

    # ------------------------------------------------------------------
    # Order Placement & FIFO Processing
    # ------------------------------------------------------------------
    def place_order(self, items, customer_name="Walk-in Customer"):
        """Create and enqueue an order for one or more (product_id, quantity) pairs."""
        if not items:
            raise ValueError("An order must contain at least one product.")

        clean_customer = self.validate_non_empty(customer_name, "Customer name")

        # Validate every line item and aggregate quantities per product_id before mutating stock
        requested_totals = HashTable()
        normalized_lines = []
        for raw_pid, raw_qty in items:
            pid = self.validate_non_empty(raw_pid, "Product ID").upper()
            qty = self.validate_quantity(raw_qty)
            product = self.products.get(pid)
            if product is None:
                raise ValueError(f"Product ID '{pid}' not found.")

            current_req = requested_totals.get(pid, 0) + qty
            if current_req > product.stock:
                raise ValueError(
                    f"Insufficient stock for {pid} ({product.name}): "
                    f"requested {current_req}, available {product.stock}."
                )
            requested_totals.put(pid, current_req)
            normalized_lines.append((pid, qty))

        order_id = self._next_order_id()
        order_lines = []
        movement_ids = []
        total_amount = 0

        for pid, qty in normalized_lines:
            product = self.products.get(pid)
            product.stock -= qty
            subtotal = product.price * qty
            total_amount += subtotal
            order_lines.append(
                {
                    "product_id": pid,
                    "product_name": product.name,
                    "unit_price": product.price,
                    "quantity": qty,
                    "subtotal": subtotal,
                    "remaining_stock": product.stock,
                }
            )
            mov = self._log_stock_movement(pid, -qty, f"Reserved for Order {order_id}")
            movement_ids.append(mov["movement_id"])

        order = {
            "order_id": order_id,
            "customer_name": clean_customer,
            "items": order_lines,
            "total_amount": total_amount,
            "status": "Pending",
            "placed_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "processed_at": None,
        }
        self.pending_orders.enqueue(order)

        self._record_operation(
            "place_order",
            f"Placed order {order_id} (Rs. {total_amount:,})",
            {"order_id": order_id, "items": normalized_lines, "movement_ids": movement_ids},
        )
        return order

    def process_next_order(self):
        """Dequeue and fulfill the oldest pending order in FIFO arrival order."""
        if self.pending_orders.is_empty():
            return None

        order = self.pending_orders.dequeue()
        order["status"] = "Processed"
        order["processed_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        for line in order["items"]:
            product = self.products.get(line["product_id"])
            if product is not None:
                product.units_sold += line["quantity"]

        self.order_history.append(order)
        self._append_customer_order(order)

        self._record_operation(
            "process_order",
            f"Processed order {order['order_id']} for {order['customer_name']}",
            {"order": order},
        )
        return order

    def _append_customer_order(self, order):
        """Record processed order under customer's Linked List history."""
        key = order["customer_name"].lower()
        history = self.customer_orders.get(key)
        if history is None:
            history = SinglyLinkedList()
            self.customer_orders.put(key, history)
        history.append(order)

    def get_pending_orders(self):
        """Return pending orders in FIFO arrival order."""
        return self.pending_orders.to_list()

    def get_order_history(self):
        """Return all processed orders from the SinglyLinkedList."""
        return self.order_history.to_list()

    def get_customer_purchase_history(self, customer_name):
        """Return processed orders for a specific customer."""
        key = self.validate_non_empty(customer_name, "Customer name").lower()
        history = self.customer_orders.get(key)
        return history.to_list() if history is not None else []

    def get_stock_movements(self):
        """Return chronological stock movements from the SinglyLinkedList."""
        return self.stock_movements.to_list()

    # ------------------------------------------------------------------
    # Heap-based Low-Stock Alerts & Best-Selling Products
    # ------------------------------------------------------------------
    def set_low_stock_threshold(self, threshold):
        """Update configurable low-stock threshold."""
        self.low_stock_threshold = self.validate_threshold(threshold)
        return self.low_stock_threshold

    def get_low_stock_products(self, threshold=None):
        """Use a Min-Heap to return Product objects strictly below threshold ordered by stock."""
        limit = self.validate_threshold(threshold) if threshold is not None else self.low_stock_threshold
        heap = MinHeap(key=lambda p: (p.stock, p.product_id))
        for product in self.products.values():
            heap.push(product)

        alerts = []
        while not heap.is_empty() and heap.peek().stock < limit:
            alerts.append(heap.pop())
        return alerts

    def get_replenishment_suggestions(self, threshold=None, target_multiplier=2):
        """Compute suggested restock quantities and estimated value for low-stock items."""
        limit = self.validate_threshold(threshold) if threshold is not None else self.low_stock_threshold
        low_products = self.get_low_stock_products(threshold=limit)
        suggestions = []
        for product in low_products:
            recommended_qty = max(limit * target_multiplier - product.stock, limit)
            suggestions.append(
                {
                    "product_id": product.product_id,
                    "name": product.name,
                    "category": product.category,
                    "current_stock": product.stock,
                    "threshold": limit,
                    "recommended_restock_qty": recommended_qty,
                    "estimated_value": recommended_qty * product.price,
                }
            )
        return suggestions

    def get_top_selling_products(self, top_n=5):
        """Use a Max-Heap to retrieve the top N best-selling products."""
        if top_n <= 0:
            raise ValueError("top_n must be a positive integer.")

        heap = MaxHeap(key=lambda p: (p.units_sold, p.units_sold * p.price))
        for product in self.products.values():
            if product.units_sold > 0:
                heap.push(product)

        top_items = []
        while not heap.is_empty() and len(top_items) < top_n:
            top_items.append(heap.pop())
        return top_items

    # ------------------------------------------------------------------
    # Stack-based Recent Operations & Undo
    # ------------------------------------------------------------------
    def get_recent_operations(self):
        """Return undo stack entries from most recent to oldest."""
        return self.undo_stack.to_list()

    def undo_last_operation(self):
        """Revert the latest reversible inventory or order operation from undo_stack."""
        if self.undo_stack.is_empty():
            return None

        op = self.undo_stack.pop()
        op_type = op["op_type"]
        payload = op["payload"]

        if op_type == "add_product":
            pid = payload["product_id"]
            if self.products.contains(pid):
                self.products.remove(pid)
            self.stock_movements.delete(lambda m: m["movement_id"] == payload["movement_id"])

        elif op_type == "update_product":
            prev = payload["previous"]
            product = self.products.get(prev["product_id"])
            if product is not None:
                product.name = prev["name"]
                product.category = prev["category"]
                product.price = prev["price"]
                product.stock = prev["stock"]
                product.units_sold = prev["units_sold"]
            if payload.get("movement_id"):
                self.stock_movements.delete(lambda m: m["movement_id"] == payload["movement_id"])

        elif op_type == "delete_product":
            snap = payload["snapshot"]
            restored = Product(
                product_id=snap["product_id"],
                name=snap["name"],
                price=snap["price"],
                stock=snap["stock"],
                category=snap["category"],
                units_sold=snap["units_sold"],
            )
            self.products.put(restored.product_id, restored)

        elif op_type == "place_order":
            oid = payload["order_id"]
            self.pending_orders.remove_where(lambda o: o["order_id"] == oid)
            for pid, qty in payload["items"]:
                product = self.products.get(pid)
                if product is not None:
                    product.stock += qty
            for mov_id in payload["movement_ids"]:
                self.stock_movements.delete(lambda m: m["movement_id"] == mov_id)

        elif op_type == "process_order":
            order = payload["order"]
            oid = order["order_id"]
            order["status"] = "Pending"
            order["processed_at"] = None
            for line in order["items"]:
                product = self.products.get(line["product_id"])
                if product is not None:
                    product.units_sold = max(0, product.units_sold - line["quantity"])
            self.order_history.delete(lambda o: o["order_id"] == oid)
            cust_hist = self.customer_orders.get(order["customer_name"].lower())
            if cust_hist is not None:
                cust_hist.delete(lambda o: o["order_id"] == oid)

            # Restore order to the front of pending_orders preserving FIFO order
            existing = self.pending_orders.to_list()
            self.pending_orders.clear()
            self.pending_orders.enqueue(order)
            for item in existing:
                self.pending_orders.enqueue(item)

        return op

    # ------------------------------------------------------------------
    # JSON Persistence
    # ------------------------------------------------------------------
    def load_from_json(self, file_path):
        """Load inventory state from a JSON file into manual data structures."""
        with open(file_path, "r", encoding="utf-8") as fh:
            data = json.load(fh)

        self.products.clear()
        self.customer_orders.clear()
        self.pending_orders.clear()
        self.order_history.clear()
        self.stock_movements.clear()
        self.undo_stack.clear()

        self.low_stock_threshold = self.validate_threshold(
            data.get("low_stock_threshold", 10)
        )

        for p_data in data.get("products", []):
            product = Product(
                product_id=p_data["product_id"],
                name=p_data["name"],
                price=p_data["price"],
                stock=p_data["stock"],
                category=p_data.get("category", "General"),
                units_sold=p_data.get("units_sold", 0),
            )
            self.products.put(product.product_id, product)

        for order in data.get("pending_orders", []):
            self.pending_orders.enqueue(dict(order))

        for order in data.get("order_history", []):
            order_copy = dict(order)
            self.order_history.append(order_copy)
            self._append_customer_order(order_copy)

        for mov in data.get("stock_movements", []):
            self.stock_movements.append(dict(mov))

        counters = data.get("counters", {})
        self._order_seq = counters.get("order_seq", 1000)
        self._movement_seq = counters.get("movement_seq", 1000)

    def save_to_json(self, file_path=None):
        """Save current inventory, queues, and history to JSON."""
        target_path = file_path or self.data_file
        if not target_path:
            raise ValueError("No target file path provided for saving.")

        sorted_products = merge_sort(self.products.values(), key=lambda p: p.product_id)
        payload = {
            "low_stock_threshold": self.low_stock_threshold,
            "products": [p.to_dict() for p in sorted_products],
            "pending_orders": self.pending_orders.to_list(),
            "order_history": self.order_history.to_list(),
            "stock_movements": self.stock_movements.to_list(),
            "counters": {
                "order_seq": self._order_seq,
                "movement_seq": self._movement_seq,
            },
        }
        os.makedirs(os.path.dirname(target_path), exist_ok=True)
        with open(target_path, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, indent=2)
        return target_path
