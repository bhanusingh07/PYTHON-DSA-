"""Test cases for Hospital Emergency & Appointment Management System."""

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
from data_structures.heap import MinHeap
from data_structures.linked_list import SinglyLinkedList
from data_structures.queue import Queue
from data_structures.stack import Stack
from modules.management import HospitalManagementSystem
from modules.reporting import HospitalReporter

SAMPLE_DATA_PATH = os.path.join(BASE_DIR, "data", "sample_data.json")


class TestDataStructures(unittest.TestCase):
    """Normal, boundary, and invalid-input tests for all manual data structures."""

    def test_hash_table_operations_and_resize(self):
        ht = HashTable(initial_capacity=2)
        for idx in range(20):
            ht.put(f"H{100 + idx}", f"Patient{idx}")
        self.assertEqual(len(ht), 20)
        self.assertEqual(ht.get("H105"), "Patient5")
        ht.put("H105", "Updated")
        self.assertEqual(ht.get("H105"), "Updated")
        self.assertEqual(ht.remove("H105"), "Updated")
        self.assertFalse(ht.contains("H105"))
        self.assertIsNone(ht.get("MISSING"))
        with self.assertRaises(KeyError):
            ht.remove("MISSING")
        with self.assertRaises(ValueError):
            ht.put(None, "Invalid")
        with self.assertRaises(ValueError):
            HashTable(initial_capacity=0)

    def test_stack_lifo_bounded_and_empty(self):
        stack = Stack(max_size=3)
        with self.assertRaises(IndexError):
            stack.pop()
        with self.assertRaises(IndexError):
            stack.peek()
        stack.push("op1")
        stack.push("op2")
        stack.push("op3")
        stack.push("op4")  # evicts op1
        self.assertEqual(stack.size(), 3)
        self.assertEqual(stack.peek(), "op4")
        self.assertEqual(stack.pop(), "op4")
        self.assertEqual(stack.to_list(), ["op3", "op2"])
        with self.assertRaises(ValueError):
            Stack(max_size=0)

    def test_queue_fifo_and_remove_where(self):
        q = Queue()
        with self.assertRaises(IndexError):
            q.dequeue()
        with self.assertRaises(IndexError):
            q.peek()
        q.enqueue("A")
        q.enqueue("B")
        q.enqueue("C")
        self.assertEqual(q.peek(), "A")
        self.assertEqual(q.dequeue(), "A")
        removed = q.remove_where(lambda x: x == "C")
        self.assertEqual(removed, "C")
        self.assertEqual(q.to_list(), ["B"])
        self.assertEqual(q.dequeue(), "B")
        self.assertTrue(q.is_empty())

    def test_linked_list_operations(self):
        ll = SinglyLinkedList()
        with self.assertRaises(IndexError):
            ll.pop_last()
        ll.append("visit1")
        ll.append("visit2")
        ll.prepend("visit0")
        self.assertEqual(ll.to_list(), ["visit0", "visit1", "visit2"])
        self.assertEqual(ll.find(lambda v: v == "visit1"), "visit1")
        self.assertTrue(ll.delete(lambda v: v == "visit1"))
        self.assertFalse(ll.delete(lambda v: v == "missing"))
        self.assertEqual(ll.pop_last(), "visit2")
        self.assertEqual(ll.to_list(), ["visit0"])

    def test_min_heap_priority_and_tie_breaking(self):
        heap = MinHeap(key=lambda item: (item[0], item[1]))
        with self.assertRaises(IndexError):
            heap.pop()
        with self.assertRaises(IndexError):
            heap.peek()

        # Priority 1 arrived at seq 1 and seq 3; Priority 0 arrived at seq 2
        heap.push((1, 1, "Priya"))
        heap.push((0, 2, "Neha"))
        heap.push((1, 3, "Karan"))
        heap.push((2, 4, "UrgentPatient"))

        self.assertEqual(heap.pop()[2], "Neha")
        self.assertEqual(heap.pop()[2], "Priya")
        self.assertEqual(heap.pop()[2], "Karan")
        self.assertEqual(heap.pop()[2], "UrgentPatient")
        self.assertTrue(heap.is_empty())


class TestAlgorithms(unittest.TestCase):
    """Tests for manual Merge Sort, Quick Sort, Linear Search, and Binary Search."""

    def test_sorting_empty_single_duplicates_and_reverse(self):
        self.assertEqual(merge_sort([]), [])
        self.assertEqual(quick_sort([]), [])
        self.assertEqual(merge_sort([42]), [42])
        self.assertEqual(quick_sort([42]), [42])

        data = [5, 1, 9, 1, 3, 7, 2]
        self.assertEqual(merge_sort(data), [1, 1, 2, 3, 5, 7, 9])
        self.assertEqual(quick_sort(data), [1, 1, 2, 3, 5, 7, 9])
        self.assertEqual(merge_sort(data, reverse=True), [9, 7, 5, 3, 2, 1, 1])
        self.assertEqual(quick_sort(data, reverse=True), [9, 7, 5, 3, 2, 1, 1])

        # Stability check for merge_sort
        pairs = [("b", 1), ("a", 2), ("a", 3), ("b", 4)]
        sorted_pairs = merge_sort(pairs, key=lambda x: x[0])
        self.assertEqual(sorted_pairs, [("a", 2), ("a", 3), ("b", 1), ("b", 4)])

        with self.assertRaises(ValueError):
            merge_sort(None)
        with self.assertRaises(ValueError):
            quick_sort(None)

    def test_searching_algorithms(self):
        records = [
            {"id": "H101", "name": "Amit"},
            {"id": "H102", "name": "Karan"},
            {"id": "H103", "name": "Neha"},
            {"id": "H104", "name": "Priya"},
            {"id": "H105", "name": "Priya"},
        ]
        idx = binary_search(records, "H103", key=lambda r: r["id"])
        self.assertEqual(idx, 2)
        self.assertEqual(binary_search(records, "H999", key=lambda r: r["id"]), -1)
        self.assertEqual(binary_search([], "H101", key=lambda r: r["id"]), -1)

        sorted_by_name = merge_sort(records, key=lambda r: r["name"])
        all_priya = binary_search_all(sorted_by_name, "Priya", key=lambda r: r["name"])
        self.assertEqual(len(all_priya), 2)

        partial = linear_search(records, predicate=lambda r: "ri" in r["name"].lower())
        self.assertEqual(len(partial), 2)

        with self.assertRaises(ValueError):
            binary_search(None, "H101")
        with self.assertRaises(ValueError):
            linear_search(None, "H101")


class TestHospitalManagementSystem(unittest.TestCase):
    """End-to-end functional, boundary, and error-handling tests for Project 03."""

    def setUp(self):
        self.hms = HospitalManagementSystem(data_file=SAMPLE_DATA_PATH)

    def test_starter_dataset_and_process_order(self):
        # First patient out must be H104 Neha (Critical, Priority 0)
        first = self.hms.process_next_patient()
        self.assertEqual(first["patient_id"], "H104")
        self.assertEqual(first["patient_name"], "Neha")
        self.assertEqual(first["category"], "Critical")
        self.assertEqual(first["priority"], 0)

        # Next two are Emergency (Priority 1): H102 Priya (seq 1) before H105 Karan (seq 3)
        second = self.hms.process_next_patient()
        third = self.hms.process_next_patient()
        self.assertEqual(second["patient_id"], "H102")
        self.assertEqual(third["patient_id"], "H105")

        # After emergencies are empty, normal queue processes FIFO: H101 then H103
        fourth = self.hms.process_next_patient()
        fifth = self.hms.process_next_patient()
        self.assertEqual(fourth["patient_id"], "H101")
        self.assertEqual(fifth["patient_id"], "H103")

        # Empty queues return None cleanly
        self.assertIsNone(self.hms.process_next_patient())

    def test_patient_registration_search_and_history(self):
        new_p = self.hms.register_patient("H106", "Sana", 28, "9998887776", priority=2)
        self.assertEqual(new_p.category, "Urgent")

        # Search by ID
        res_id = self.hms.search_patient("H106")
        self.assertEqual(len(res_id["results"]), 1)
        self.assertEqual(res_id["results"][0].name, "Sana")

        # Search by partial name
        res_name = self.hms.search_patient("rah")
        self.assertEqual(res_name["results"][0].patient_id, "H101")

        # History grows when processed (H104 arrived earlier with priority 0, then H106)
        self.hms.add_emergency_patient("H106", 0, "Acute allergic reaction")
        first_out = self.hms.process_next_patient()
        self.assertEqual(first_out["patient_id"], "H104")
        second_out = self.hms.process_next_patient()
        self.assertEqual(second_out["patient_id"], "H106")
        _, visits = self.hms.get_patient_history("H106")
        self.assertEqual(len(visits), 1)
        self.assertIn("Acute allergic reaction", visits[0]["notes"])

    def test_appointment_booking_sorting_and_cancellation(self):
        appt = self.hms.book_appointment("H105", "D101", "2026-12-01", "08:30", "Follow-up")
        sorted_merge = self.hms.get_sorted_appointments(sort_by="datetime", algorithm="merge")
        sorted_quick = self.hms.get_sorted_appointments(sort_by="datetime", algorithm="quick")
        self.assertEqual(sorted_merge[0]["appointment_id"], appt["appointment_id"])
        self.assertEqual(
            [a["appointment_id"] for a in sorted_merge],
            [a["appointment_id"] for a in sorted_quick],
        )

        cancelled = self.hms.cancel_appointment(appt["appointment_id"])
        self.assertEqual(cancelled["status"], "Cancelled")
        with self.assertRaises(ValueError):
            self.hms.cancel_appointment(appt["appointment_id"])

    def test_undo_stack_operations(self):
        self.hms.register_patient("H200", "TempUser", 22, "9000000000")
        self.assertTrue(self.hms.patients.contains("H200"))
        reverted = self.hms.undo_last_operation()
        self.assertEqual(reverted["op_type"], "register_patient")
        self.assertFalse(self.hms.patients.contains("H200"))

        # Undo processing an emergency patient restores them back to the top of heap
        processed = self.hms.process_next_patient()
        self.assertEqual(processed["patient_id"], "H104")
        self.hms.undo_last_operation()
        next_again = self.hms.process_next_patient()
        self.assertEqual(next_again["patient_id"], "H104")

    def test_invalid_inputs(self):
        # Duplicate patient ID
        with self.assertRaises(ValueError):
            self.hms.register_patient("H101", "Duplicate", 30, "12345")
        # Invalid priority
        with self.assertRaises(ValueError):
            self.hms.register_patient("H107", "BadPrio", 30, "12345", priority=5)
        # Invalid age
        with self.assertRaises(ValueError):
            self.hms.register_patient("H108", "BadAge", -5, "12345")
        # Unregistered patient booking
        with self.assertRaises(ValueError):
            self.hms.book_appointment("H999", "D101", "2026-12-05", "10:00", "Checkup")
        # Invalid date format
        with self.assertRaises(ValueError):
            self.hms.book_appointment("H101", "D101", "05-12-2026", "10:00", "Checkup")
        # Unavailable doctor
        self.hms.set_doctor_availability("D101", False)
        with self.assertRaises(ValueError):
            self.hms.book_appointment("H101", "D101", "2026-12-05", "10:00", "Checkup")

    def test_reporting_and_json_round_trip(self):
        reporter = HospitalReporter(self.hms)
        stats = reporter.generate_summary_stats()
        self.assertEqual(stats["total_patients"], 5)
        self.assertEqual(stats["emergency_queue_size"], 3)
        self.assertEqual(stats["normal_queue_size"], 2)

        with tempfile.TemporaryDirectory() as tmpdir:
            temp_json = os.path.join(tmpdir, "state.json")
            self.hms.save_to_json(temp_json)
            reloaded = HospitalManagementSystem(data_file=temp_json)
            self.assertEqual(len(reloaded.patients), 5)
            self.assertEqual(reloaded.emergency_heap.size(), 3)
            self.assertEqual(reloaded.normal_queue.size(), 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
