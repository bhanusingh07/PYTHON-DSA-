"""Reporting and statistics module for the Hospital Management System."""

from algorithms.sorting import merge_sort
from modules.management import PRIORITY_LABELS


class HospitalReporter:
    """Computes operational statistics and complexity summaries from HospitalManagementSystem."""

    def __init__(self, system):
        self.system = system

    def generate_summary_stats(self):
        """Aggregate patient, queue, appointment, doctor, and visit statistics."""
        patients = self.system.patients.values()
        category_counts = {label: 0 for label in PRIORITY_LABELS.values()}
        total_completed_visits = 0

        for patient in patients:
            label = PRIORITY_LABELS.get(patient.priority, patient.category)
            category_counts[label] = category_counts.get(label, 0) + 1
            total_completed_visits += patient.visit_history.size()

        emergency_waiting = self.system.emergency_heap.to_list()
        emergency_breakdown = {label: 0 for label in PRIORITY_LABELS.values()}
        for item in emergency_waiting:
            label = PRIORITY_LABELS[item["priority"]]
            emergency_breakdown[label] += 1

        appt_status_counts = {"Scheduled": 0, "Completed": 0, "Cancelled": 0}
        for appt in self.system.appointments:
            status = appt["status"]
            appt_status_counts[status] = appt_status_counts.get(status, 0) + 1

        normal_details = self.system.get_normal_queue_details()
        avg_normal_wait = (
            sum(item["estimated_wait_mins"] for item in normal_details) / len(normal_details)
            if normal_details
            else 0.0
        )

        doctors = merge_sort(self.system.doctors.values(), key=lambda d: d.doctor_id)
        doctor_stats = []
        for doc in doctors:
            scheduled_count = 0
            for appt in self.system.appointments:
                if appt["doctor_id"] == doc.doctor_id and appt["status"] == "Scheduled":
                    scheduled_count += 1
            doctor_stats.append(
                {
                    "doctor_id": doc.doctor_id,
                    "name": doc.name,
                    "specialty": doc.specialty,
                    "available": doc.available,
                    "queued_patients": doc.appointment_queue.size(),
                    "scheduled_appointments": scheduled_count,
                }
            )

        return {
            "total_patients": len(patients),
            "category_counts": category_counts,
            "emergency_queue_size": self.system.emergency_heap.size(),
            "emergency_breakdown": emergency_breakdown,
            "normal_queue_size": self.system.normal_queue.size(),
            "avg_normal_wait_mins": round(avg_normal_wait, 1),
            "total_appointments": len(self.system.appointments),
            "appointment_status_counts": appt_status_counts,
            "total_recorded_visits": total_completed_visits,
            "undo_history_depth": self.system.undo_stack.size(),
            "doctor_stats": doctor_stats,
        }

    def format_report(self):
        """Render a readable console report of hospital statistics."""
        stats = self.generate_summary_stats()
        lines = [
            "============================================================",
            "          HOSPITAL OPERATIONS & DSA SUMMARY REPORT          ",
            "============================================================",
            f"Total Registered Patients : {stats['total_patients']}",
            "  Patient Category Breakdown:",
        ]
        for label, count in stats["category_counts"].items():
            lines.append(f"    - {label:<10}: {count}")

        lines.extend(
            [
                "",
                f"Emergency Priority Queue  : {stats['emergency_queue_size']} waiting",
            ]
        )
        for label, count in stats["emergency_breakdown"].items():
            if count > 0:
                lines.append(f"    - {label:<10}: {count}")

        lines.extend(
            [
                f"Normal Appointment Queue  : {stats['normal_queue_size']} waiting "
                f"(Avg est. wait: {stats['avg_normal_wait_mins']} mins)",
                "",
                f"Total Appointments        : {stats['total_appointments']}",
                f"  - Scheduled : {stats['appointment_status_counts'].get('Scheduled', 0)}",
                f"  - Completed : {stats['appointment_status_counts'].get('Completed', 0)}",
                f"  - Cancelled : {stats['appointment_status_counts'].get('Cancelled', 0)}",
                "",
                f"Total Recorded Visits     : {stats['total_recorded_visits']}",
                f"Undo Stack Depth          : {stats['undo_history_depth']}",
                "",
                "Doctor Workload & Availability:",
            ]
        )
        for doc in stats["doctor_stats"]:
            avail = "Available" if doc["available"] else "Unavailable"
            lines.append(
                f"  - {doc['doctor_id']} | {doc['name']} ({doc['specialty']}) "
                f"[{avail}] -> Scheduled: {doc['scheduled_appointments']}, "
                f"In Queue: {doc['queued_patients']}"
            )
        lines.append("============================================================")
        return "\n".join(lines)

    @staticmethod
    def format_complexity_table():
        """Return a formatted reference table of DSA selections and complexities."""
        return "\n".join(
            [
                "==========================================================================",
                "                  DATA STRUCTURES & ALGORITHMS COMPLEXITY                 ",
                "==========================================================================",
                "Component             | Structure / Algorithm  | Time (Avg/Worst) | Space",
                "----------------------+------------------------+------------------+-------",
                "Patient & Doctor Map  | HashTable (Chaining)   | O(1) / O(n)      | O(n)",
                "Normal Patient Queue  | Linked Queue (FIFO)    | O(1) / O(1)      | O(n)",
                "Emergency Triage      | Binary Min-Heap        | O(log n)/O(log n)| O(n)",
                "Patient Visit History | Singly Linked List     | O(1) append/O(n) | O(n)",
                "Recent Ops / Undo     | Linked Stack (LIFO)    | O(1) / O(1)      | O(k)",
                "Appointment Sorting   | Merge Sort             | O(n log n)       | O(n)",
                "Appointment Sorting   | Quick Sort (Med-of-3)  | O(n log n)/O(n^2)| O(log n)",
                "ID / Exact Lookup     | Binary Search          | O(log n)         | O(1)",
                "Partial Name Search   | Linear Search          | O(n)             | O(k)",
                "==========================================================================",
            ]
        )
