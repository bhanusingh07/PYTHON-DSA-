"""Test suite for Project 02: Intelligent Inventory & Order Management System."""

import os
import sys
import tempfile
import unittest

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from algorithms.searching import binary_search, binary_search_all, linear_search
from algorithms.sorting import merge_sort, quick_sort
from data_structures.hash_table import HashTable
from data_structures.heap import MaxHeap, MinHeap
from data_structures.linked_list import SinglyLinkedList
from data_structures.queue import Queue
from data_structures.stack import Stack
from modules.management import InventoryManagementSystem
from modules.reporting import InventoryReporter

SAMPLE_DATA_PATH = os.path.join(BASE_DIR, "data", "sample_data.json")


class TestDataStructures(unittest.TestCase):
    """Normal, boundary, and invalid-input tests for manual data structures."""

    def test_hash_table_put_get_remove_and_resize(self):
        ht = HashTable(initial_capacity=2)
        for idx in range(25):
            ht.put(f"P{100 + idx}", idx)
        self.assertEqual(len(ht), 25)
        self.assertEqual(ht.get("P110"), 10)
        ht.put("P110", 99)
        self.assertEqual(ht.get("P110"), 99)
        self.assertEqual(ht.remove("P110"), 99)
        self.assertFalse(ht.contains("P110"))
        with self.assertRaises(KeyError):
            ht.remove("UNKNOWN")
        with self.assertRaises(ValueError):
            ht.put(None, 1)
        with self.assertRaises(ValueError):
            HashTable(initial_capacity=0)

    def test_stack_lifo_and_bounded_eviction(self):
        stack = Stack(max_size=2)
        with self.assertRaises(IndexError):
            stack.pop()
        with self.assertRaises(IndexError):
            stack.peek()
        stack.push("A")
        stack.push("B")
        stack.push("C")
        self.assertEqual(stack.size(), 2)
        self.assertEqual(stack.peek(), "C")
        self.assertEqual(stack.pop(), "C")
        self.assertEqual(stack.pop(), "B")
        self.assertTrue(stack.is_empty())
        with self.assertRaises(ValueError):
            Stack(max_size=-1)

    def test_queue_fifo_and_remove_where(self):
        q = Queue()
        with self.assertRaises(IndexError):
            q.dequeue()
        with self.assertRaises(IndexError):
            q.peek()
        q.enqueue("O1001")
        q.enqueue("O1002")
        q.enqueue("O1003")
        self.assertEqual(q.peek(), "O1001")
        self.assertEqual(q.remove_where(lambda oid: oid == "O1002"), "O1002")
        self.assertEqual(q.dequeue(), "O1001")
        self.assertEqual(q.dequeue(), "O1003")
        self.assertTrue(q.is_empty())

    def test_linked_list_operations(self):
        ll = SinglyLinkedList()
        with self.assertRaises(IndexError):
            ll.pop_last()
        ll.append("m1")
        ll.append("m2")
        ll.prepend("m0")
        self.assertEqual(ll.to_list(), ["m0", "m1", "m2"])
        self.assertTrue(ll.delete(lambda x: x == "m1"))
        self.assertFalse(ll.delete(lambda x: x == "missing"))
        self.assertEqual(ll.pop_last(), "m2")
        self.assertEqual(ll.to_list(), ["m0"])

    def test_min_and_max_heaps(self):
        min_h = MinHeap()
        max_h = MaxHeap()
        with self.assertRaises(IndexError):
            min_h.pop()
        with self.assertRaises(IndexError):
            max_h.peek()

        for val in [15, 5, 40, 8, 12]:
            min_h.push(val)
            max_h.push(val)

        self.assertEqual([min_h.pop() for _ in range(5)], [5, 8, 12, 15, 40])
        self.assertEqual([max_h.pop() for _ in range(5)], [40, 15, 12, 8, 5])


class TestAlgorithms(unittest.TestCase):
    """Tests for manual Merge Sort, Quick Sort, Linear Search, and Binary Search."""

    def test_merge_and_quick_sort(self):
        self.assertEqual(merge_sort([]), [])
        self.assertEqual(quick_sort([]), [])
        self.assertEqual(merge_sort([7]), [7])
        self.assertEqual(quick_sort([7]), [7])

        nums = [12000, 600, 55000, 1200, 15000, 1200]
        self.assertEqual(merge_sort(nums), [600, 1200, 1200, 12000, 15000, 55000])
        self.assertEqual(quick_sort(nums), [600, 1200, 1200, 12000, 15000, 55000])
        self.assertEqual(merge_sort(nums, reverse=True), [55000, 15000, 12000, 1200, 1200, 600])
        self.assertEqual(quick_sort(nums, reverse=True), [55000, 15000, 12000, 1200, 1200, 600])

        # Stability test for merge_sort
        tagged = [(10, "first"), (5, "only"), (10, "second")]
        self.assertEqual(
            merge_sort(tagged, key=lambda t: t[0]),
            [(5, "only"), (10, "first"), (10, "second")],
        )

        with self.assertRaises(ValueError):
            merge_sort(None)
        with self.assertRaises(ValueError):
            quick_sort(None)

    def test_linear_and_binary_search(self):
        items = [
            {"id": "P101", "name": "Headphones"},
            {"id": "P102", "name": "Keyboard"},
            {"id": "P103", "name": "Laptop"},
            {"id": "P104", "name": "Monitor"},
            {"id": "P105", "name": "Mouse"},
        ]
        self.assertEqual(binary_search(items, "P104", key=lambda x: x["id"]), 3)
        self.assertEqual(binary_search(items, "P999", key=lambda x: x["id"]), -1)
        self.assertEqual(binary_search([], "P101", key=lambda x: x["id"]), -1)

        sorted_names = merge_sort(items, key=lambda x: x["name"])
        self.assertEqual(
            len(binary_search_all(sorted_names, "Monitor", key=lambda x: x["name"])),
            1,
        )
        partial = linear_search(items, predicate=lambda x: "mo" in x["name"].lower())
        self.assertEqual([x["id"] for x in partial], ["P104", "P105"])

        with self.assertRaises(ValueError):
            binary_search(None, "P101")
        with self.assertRaises(ValueError):
            linear_search(None, "P101")


class TestInventoryOrderSystem(unittest.TestCase):
    """End-to-end functional, boundary, and error-handling tests for Project 02."""

    def setUp(self):
        self.ims = InventoryManagementSystem(data_file=SAMPLE_DATA_PATH)

    def test_illustrative_order_and_fifo_processing(self):
        # Matches PDF Page 6 illustrative output: P104 Monitor x2 -> O1001, Rs. 24,000, stock 6
        order1 = self.ims.place_order([("P104", 2)], customer_name="Asha")
        self.assertEqual(order1["order_id"], "O1001")
        self.assertEqual(order1["total_amount"], 24000)
        self.assertEqual(self.ims.products.get("P104").stock, 6)

        # Multi-product order
        order2 = self.ims.place_order([("P102", 2), ("P103", 3)], customer_name="Ravi")
        self.assertEqual(order2["order_id"], "O1002")
        self.assertEqual(order2["total_amount"], 2 * 1200 + 3 * 600)

        # FIFO processing order
        p1 = self.ims.process_next_order()
        p2 = self.ims.process_next_order()
        self.assertEqual(p1["order_id"], "O1001")
        self.assertEqual(p2["order_id"], "O1002")
        self.assertIsNone(self.ims.process_next_order())

        self.assertEqual(self.ims.products.get("P104").units_sold, 2)
        self.assertEqual(len(self.ims.get_order_history()), 2)
        self.assertEqual(len(self.ims.get_customer_purchase_history("Asha")), 1)

    def test_product_crud_search_and_sort(self):
        added = self.ims.add_product("P108", "SSD 1TB", 6500, 18, category="Storage")
        self.assertEqual(added.product_id, "P108")

        self.ims.update_product("P108", price=6200, stock=20)
        self.assertEqual(self.ims.products.get("P108").price, 6200)
        self.assertEqual(self.ims.products.get("P108").stock, 20)

        # Search by ID, exact name, partial name
        self.assertEqual(self.ims.search_product("P108")["results"][0].name, "SSD 1TB")
        self.assertEqual(self.ims.search_product("Monitor")["results"][0].product_id, "P104")
        self.assertGreaterEqual(len(self.ims.search_product("peripherals")["results"]), 3)

        # Sort consistency between Merge Sort and Quick Sort
        by_price_merge = self.ims.sort_products(sort_by="price", algorithm="merge")
        by_price_quick = self.ims.sort_products(sort_by="price", algorithm="quick")
        self.assertEqual(
            [p.product_id for p in by_price_merge],
            [p.product_id for p in by_price_quick],
        )
        self.assertEqual(by_price_merge[0].product_id, "P103")  # Mouse Rs. 600

        deleted = self.ims.delete_product("P108")
        self.assertEqual(deleted["product_id"], "P108")
        self.assertFalse(self.ims.products.contains("P108"))

    def test_heaps_low_stock_and_top_sellers(self):
        # Default threshold is 10: P106 (stock 5) and P104 (stock 8)
        low = self.ims.get_low_stock_products()
        self.assertEqual([item.product_id for item in low], ["P106", "P104"])

        self.ims.set_low_stock_threshold(15)
        low_15 = self.ims.get_low_stock_products()
        self.assertEqual([item.product_id for item in low_15], ["P106", "P104", "P107"])

        # Top-selling Max-Heap
        self.ims.place_order([("P103", 10), ("P102", 4)])
        self.ims.place_order([("P101", 2)])
        self.ims.process_next_order()
        self.ims.process_next_order()
        top = self.ims.get_top_selling_products(top_n=2)
        self.assertEqual([p.product_id for p in top], ["P103", "P102"])

    def test_undo_stack_for_inventory_and_orders(self):
        self.ims.add_product("P199", "USB Hub", 900, 10)
        self.assertTrue(self.ims.products.contains("P199"))
        self.ims.undo_last_operation()
        self.assertFalse(self.ims.products.contains("P199"))

        # Undo place_order restores stock and removes from pending queue
        self.ims.place_order([("P104", 3)])
        self.assertEqual(self.ims.products.get("P104").stock, 5)
        self.ims.undo_last_operation()
        self.assertEqual(self.ims.products.get("P104").stock, 8)
        self.assertEqual(len(self.ims.get_pending_orders()), 0)

        # Undo process_order moves order back to pending queue and reverts units_sold
        self.ims.place_order([("P101", 1)])
        self.ims.process_next_order()
        self.assertEqual(self.ims.products.get("P101").units_sold, 1)
        self.ims.undo_last_operation()
        self.assertEqual(self.ims.products.get("P101").units_sold, 0)
        self.assertEqual(len(self.ims.get_pending_orders()), 1)

    def test_invalid_inputs_and_integrity_checks(self):
        # Duplicate ID
        with self.assertRaises(ValueError):
            self.ims.add_product("P101", "Dup Laptop", 1000, 5)
        # Negative stock / zero price
        with self.assertRaises(ValueError):
            self.ims.add_product("P111", "Bad", 0, 5)
        with self.assertRaises(ValueError):
            self.ims.add_product("P112", "Bad", 500, -1)
        # Insufficient stock (single and split duplicate lines)
        with self.assertRaises(ValueError):
            self.ims.place_order([("P106", 6)])
        with self.assertRaises(ValueError):
            self.ims.place_order([("P106", 3), ("P106", 3)])
        # Deleting product referenced in pending order blocked
        self.ims.place_order([("P106", 1)])
        with self.assertRaises(ValueError):
            self.ims.delete_product("P106")

    def test_reporting_and_json_round_trip(self):
        self.ims.place_order([("P104", 2)], customer_name="Neha")
        self.ims.process_next_order()

        reporter = InventoryReporter(self.ims)
        stats = reporter.generate_sales_stats()
        self.assertEqual(stats["total_products"], 7)
        self.assertEqual(stats["processed_orders"], 1)
        self.assertEqual(stats["total_units_sold"], 2)
        self.assertEqual(stats["total_revenue"], 24000)

        with tempfile.TemporaryDirectory() as tmpdir:
            temp_file = os.path.join(tmpdir, "inventory.json")
            self.ims.save_to_json(temp_file)
            reloaded = InventoryManagementSystem(data_file=temp_file)
            self.assertEqual(len(reloaded.products), 7)
            self.assertEqual(reloaded.products.get("P104").stock, 6)
            self.assertEqual(len(reloaded.get_order_history()), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
