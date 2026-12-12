"""Console-based Intelligent Inventory & Order Management System (Project 02)."""

import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from modules.management import InventoryManagementSystem
from modules.reporting import InventoryReporter

DEFAULT_DATA_FILE = os.path.join(BASE_DIR, "data", "sample_data.json")


def _format_currency(amount):
    """Format numeric currency cleanly in Rs."""
    if isinstance(amount, float) and not amount.is_integer():
        return f"Rs. {amount:,.2f}"
    return f"Rs. {int(amount):,}"


def _prompt_int(message):
    """Read and parse an integer from console input."""
    raw = input(message).strip()
    try:
        return int(raw)
    except ValueError as exc:
        raise ValueError(f"Invalid integer input: '{raw}'.") from exc


def _prompt_number(message):
    """Read and parse a positive/numeric value from console input."""
    raw = input(message).strip()
    try:
        num = float(raw)
        return int(num) if num.is_integer() else num
    except ValueError as exc:
        raise ValueError(f"Invalid numeric input: '{raw}'.") from exc


def _print_menu():
    """Display main console menu (options 1-8 match PDF specification + extended modules)."""
    print("\nINTELLIGENT INVENTORY MANAGEMENT")
    print("1. Add Product")
    print("2. Search Product")
    print("3. Display Inventory")
    print("4. Sort Products")
    print("5. Place Order")
    print("6. Process Order")
    print("7. Low Stock Report")
    print("8. Sales Report")
    print("9. Update / Delete Product")
    print("10. Top 5 Best-Selling Products (Max-Heap)")
    print("11. Order Queue, History & Customer Purchases")
    print("12. Recent Operations & Undo (Stack)")
    print("13. Save / Reload Data")
    print("14. View DSA Complexity Summary")
    print("0. Exit")


def _print_product_table(products):
    """Render a tabular view of Product objects."""
    if not products:
        print("No products available.")
        return

    print(
        f"{'ID':<6} | {'Product':<16} | {'Category':<13} | "
        f"{'Price':>12} | {'Stock':>6} | {'Sold':>5}"
    )
    print("-" * 71)
    for p in products:
        print(
            f"{p.product_id:<6} | {p.name:<16} | {p.category:<13} | "
            f"{_format_currency(p.price):>12} | {p.stock:>6} | {p.units_sold:>5}"
        )


def handle_add_product(ims):
    """Handle Option 1: Add a new product to the HashTable."""
    print("\n--- Add Product ---")
    product_id = input("Product ID (e.g., P108): ").strip()
    name = input("Product Name: ").strip()
    price = _prompt_number("Price (Rs.): ")
    stock = _prompt_int("Initial Stock Quantity: ")
    category = input("Category [default General]: ").strip() or "General"

    product = ims.add_product(
        product_id=product_id,
        name=name,
        price=price,
        stock=stock,
        category=category,
    )
    print(
        f"Product added: {product.product_id} | {product.name} ({product.category}) | "
        f"{_format_currency(product.price)} | Stock: {product.stock}"
    )


def handle_search_product(ims):
    """Handle Option 2: Search products by ID or name."""
    print("\n--- Search Product ---")
    query = input("Enter Product ID or Name: ").strip()
    outcome = ims.search_product(query)
    print(f"Search Method: {outcome['method']}")
    _print_product_table(outcome["results"])


def handle_display_inventory(ims):
    """Handle Option 3: Display full or category-wise inventory."""
    print("\n--- Display Inventory ---")
    print("1. All Products")
    print("2. Filter by Category")
    print("3. Category-wise Summary")
    sub = input("Choose view [default 1]: ").strip() or "1"

    if sub == "3":
        summary = ims.get_category_summary()
        if not summary:
            print("Inventory is empty.")
            return
        print("\nCategory-Wise Inventory Summary:")
        for row in summary:
            print(
                f"  {row['category']:<14} | Products: {row['product_count']:<3} | "
                f"Units: {row['total_stock']:<5} | Value: {_format_currency(row['inventory_value'])}"
            )
        return

    category = input("Enter Category Name: ").strip() if sub == "2" else None
    products = ims.get_inventory(category=category)
    _print_product_table(products)


def handle_sort_products(ims):
    """Handle Option 4: Sort products manually using Merge Sort or Quick Sort."""
    print("\n--- Sort Products ---")
    print("Sort by: price | quantity | name | id | units_sold")
    sort_by = (input("Field [default price]: ").strip() or "price").lower()
    algo = (input("Algorithm (merge / quick) [default merge]: ").strip() or "merge").lower()
    desc_raw = input("Descending order? (y/n) [default n]: ").strip().lower()
    reverse = desc_raw == "y"

    sorted_items = ims.sort_products(sort_by=sort_by, algorithm=algo, reverse=reverse)
    order_label = "descending" if reverse else "ascending"
    print(f"\nProducts sorted by '{sort_by}' ({order_label}) using {algo.title()} Sort:")
    _print_product_table(sorted_items)


def handle_place_order(ims):
    """Handle Option 5: Create an order for one or more products."""
    items = []
    while True:
        pid = input("Product ID: ").strip()
        qty = _prompt_int("Quantity: ")
        items.append((pid, qty))

        more = input("Add another product to this order? (y/n) [n]: ").strip().lower()
        if more != "y":
            break

    customer_name = input("Customer Name [Walk-in Customer]: ").strip() or "Walk-in Customer"
    order = ims.place_order(items=items, customer_name=customer_name)

    print("\nOrder placed successfully!")
    print(f"Order ID: {order['order_id']}")
    if len(order["items"]) == 1:
        line = order["items"][0]
        print(f"Product: {line['product_name']}")
        print(f"Quantity: {line['quantity']}")
        print(f"Total amount: {_format_currency(order['total_amount'])}")
        print(f"Available stock: {line['remaining_stock']}")
    else:
        print(f"Customer: {order['customer_name']}")
        for line in order["items"]:
            print(
                f"  - {line['product_id']} ({line['product_name']}) x {line['quantity']} = "
                f"{_format_currency(line['subtotal'])} | Available stock: {line['remaining_stock']}"
            )
        print(f"Total amount: {_format_currency(order['total_amount'])}")


def handle_process_order(ims):
    """Handle Option 6: Process the next pending order in FIFO arrival order."""
    print("\n--- Process Next Order (FIFO Queue) ---")
    order = ims.process_next_order()
    if order is None:
        print("No pending orders in the queue.")
        return

    print(f"Processed Order ID : {order['order_id']}")
    print(f"Customer           : {order['customer_name']}")
    for line in order["items"]:
        print(
            f"  - {line['product_id']} ({line['product_name']}) x {line['quantity']} = "
            f"{_format_currency(line['subtotal'])}"
        )
    print(f"Total Billed       : {_format_currency(order['total_amount'])}")
    print(f"Status             : {order['status']} at {order['processed_at']}")


def handle_low_stock_report(ims):
    """Handle Option 7: Min-Heap low-stock alerts, threshold configuration, and restock tips."""
    print(f"\n--- Low Stock Report (Min-Heap | Threshold: < {ims.low_stock_threshold}) ---")
    change = input("Enter new threshold or press Enter to keep current: ").strip()
    if change:
        ims.set_low_stock_threshold(int(change))
        print(f"Low-stock threshold updated to < {ims.low_stock_threshold}.")

    alerts = ims.get_replenishment_suggestions()
    if not alerts:
        print(f"All products have stock >= {ims.low_stock_threshold}.")
        return

    print("Items needing replenishment (ordered by lowest stock):")
    for item in alerts:
        print(
            f"  - {item['product_id']} | {item['name']:<14} ({item['category']}) | "
            f"Stock: {item['current_stock']:>3} | Suggested Restock: +{item['recommended_restock_qty']} units "
            f"(Est. Value: {_format_currency(item['estimated_value'])})"
        )


def handle_update_delete_product(ims):
    """Handle Option 9: Update or delete a product."""
    print("\n--- Update / Delete Product ---")
    print("1. Update Product")
    print("2. Delete Product")
    sub = input("Choose action: ").strip()

    if sub == "1":
        pid = input("Product ID to update: ").strip()
        existing = ims.products.get(pid.upper())
        if existing is None:
            raise ValueError(f"Product ID '{pid.upper()}' not found.")
        print(
            f"Current: {existing.name} | Category: {existing.category} | "
            f"Price: {existing.price} | Stock: {existing.stock}"
        )
        name_raw = input("New Name (Enter to keep): ").strip()
        price_raw = input("New Price (Enter to keep): ").strip()
        stock_raw = input("New Stock (Enter to keep): ").strip()
        cat_raw = input("New Category (Enter to keep): ").strip()

        parsed_price = None
        if price_raw:
            num = float(price_raw)
            parsed_price = int(num) if num.is_integer() else num

        updated = ims.update_product(
            pid,
            name=name_raw or None,
            price=parsed_price,
            stock=int(stock_raw) if stock_raw else None,
            category=cat_raw or None,
        )
        print(
            f"Updated {updated.product_id}: {updated.name} | "
            f"{_format_currency(updated.price)} | Stock: {updated.stock}"
        )
    elif sub == "2":
        pid = input("Product ID to delete: ").strip()
        deleted = ims.delete_product(pid)
        print(f"Deleted product {deleted['product_id']} ({deleted['name']}).")
    else:
        print("Invalid sub-option.")


def handle_top_selling(ims):
    """Handle Option 10: Display Top 5 best-selling products via Max-Heap."""
    print("\n--- Top 5 Best-Selling Products (Max-Heap) ---")
    top_items = ims.get_top_selling_products(top_n=5)
    if not top_items:
        print("No processed sales recorded yet.")
        return

    for rank, prod in enumerate(top_items, start=1):
        revenue = prod.units_sold * prod.price
        print(
            f"  {rank}. {prod.product_id} | {prod.name:<14} | "
            f"Units Sold: {prod.units_sold:>3} | Revenue: {_format_currency(revenue)}"
        )


def handle_queues_and_history(ims):
    """Handle Option 11: View pending FIFO queue, order history, customer history, and stock log."""
    print("\n--- Order Queue, History & Stock Movements ---")
    print("1. View Pending Orders (FIFO Queue)")
    print("2. View Processed Order History (Linked List)")
    print("3. View Customer Purchase History")
    print("4. View Stock Movement Log (Linked List)")
    sub = input("Choose view: ").strip()

    if sub == "1":
        pending = ims.get_pending_orders()
        if not pending:
            print("Pending order queue is empty.")
            return
        for idx, order in enumerate(pending, start=1):
            desc = ", ".join(f"{i['product_name']} x{i['quantity']}" for i in order["items"])
            print(
                f"  {idx}. {order['order_id']} | {order['customer_name']} | "
                f"{desc} | {_format_currency(order['total_amount'])}"
            )
    elif sub == "2":
        history = ims.get_order_history()
        if not history:
            print("No processed orders yet.")
            return
        for order in history:
            desc = ", ".join(f"{i['product_name']} x{i['quantity']}" for i in order["items"])
            print(
                f"  {order['order_id']} | {order['processed_at']} | {order['customer_name']} | "
                f"{desc} | {_format_currency(order['total_amount'])}"
            )
    elif sub == "3":
        cust = input("Enter Customer Name: ").strip()
        records = ims.get_customer_purchase_history(cust)
        if not records:
            print(f"No processed orders found for '{cust}'.")
            return
        for order in records:
            desc = ", ".join(f"{i['product_name']} x{i['quantity']}" for i in order["items"])
            print(
                f"  {order['order_id']} | {order['processed_at']} | "
                f"{desc} | {_format_currency(order['total_amount'])}"
            )
    elif sub == "4":
        movements = ims.get_stock_movements()
        if not movements:
            print("No stock movements recorded yet.")
            return
        for mov in movements:
            sign = f"+{mov['change']}" if mov["change"] >= 0 else str(mov["change"])
            print(
                f"  [{mov['movement_id']}] {mov['timestamp']} | {mov['product_id']} | "
                f"{sign} | {mov['reason']}"
            )
    else:
        print("Invalid sub-option.")


def handle_undo_stack(ims):
    """Handle Option 12: View recent operations stack and optionally undo latest action."""
    print("\n--- Recent Operations Stack (LIFO) ---")
    ops = ims.get_recent_operations()
    if not ops:
        print("No reversible operations in stack.")
        return

    for idx, op in enumerate(ops, start=1):
        print(f"  {idx}. [{op['timestamp']}] {op['description']}")

    confirm = input("Undo the most recent operation? (y/n): ").strip().lower()
    if confirm == "y":
        reverted = ims.undo_last_operation()
        if reverted:
            print(f"Undone: {reverted['description']}")


def handle_persistence(ims):
    """Handle Option 13: Save or reload JSON data."""
    print("\n--- Save / Reload Data ---")
    print("1. Save current state to sample_data.json")
    print("2. Reload starter state from sample_data.json")
    sub = input("Choose action: ").strip()
    if sub == "1":
        path = ims.save_to_json(DEFAULT_DATA_FILE)
        print(f"Saved state to {path}")
    elif sub == "2":
        ims.load_from_json(DEFAULT_DATA_FILE)
        print("Reloaded state from sample_data.json.")
    else:
        print("Invalid sub-option.")


def main():
    """Run the Intelligent Inventory & Order Management System console UI."""
    print("#-------INTELLIGENT INVENTORY & ORDER MANAGEMENT SYSTEM----------#")
    ims = InventoryManagementSystem(data_file=DEFAULT_DATA_FILE)
    reporter = InventoryReporter(ims)

    actions = {
        "1": handle_add_product,
        "2": handle_search_product,
        "3": handle_display_inventory,
        "4": handle_sort_products,
        "5": handle_place_order,
        "6": handle_process_order,
        "7": handle_low_stock_report,
        "8": lambda _sys: print("\n" + reporter.format_sales_report()),
        "9": handle_update_delete_product,
        "10": handle_top_selling,
        "11": handle_queues_and_history,
        "12": handle_undo_stack,
        "13": handle_persistence,
        "14": lambda _sys: print("\n" + reporter.format_complexity_table()),
    }

    while True:
        _print_menu()
        choice = input("\nEnter choice: ").strip()
        if choice == "0":
            print("Exiting Intelligent Inventory Management System. Goodbye!")
            break

        handler = actions.get(choice)
        if handler is None:
            print("Invalid choice. Please enter a number from 0 to 14.")
            continue

        try:
            handler(ims)
        except ValueError as err:
            print(f"Input Error: {err}")
        except Exception as err:
            print(f"Operation Error: {err}")


if __name__ == "__main__":
    main()
