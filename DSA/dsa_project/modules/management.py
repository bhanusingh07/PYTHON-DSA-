"""Core hospital management operations built on manual DSA implementations.

Priority Convention:
    0 = Critical
    1 = Emergency
    2 = Urgent
    3 = Normal

Tie-Breaking Rule:
    When two emergency patients share the same numerical priority, the patient with
    the smaller monotonic arrival_seq (earlier arrival) is processed first.
"""

from datetime import datetime
import json
import os

from algorithms.searching import binary_search, binary_search_all, linear_search
from algorithms.sorting import merge_sort, quick_sort
from data_structures.hash_table import HashTable
from data_structures.heap import MinHeap
from data_structures.linked_list import SinglyLinkedList
from data_structures.queue import Queue
from data_structures.stack import Stack

PRIORITY_LABELS = {
    0: "Critical",
    1: "Emergency",
    2: "Urgent",
    3: "Normal",
}

CATEGORY_TO_PRIORITY = {
    "critical": 0,
    "emergency": 1,
    "urgent": 2,
    "normal": 3,
}

VALID_PRIORITIES = (0, 1, 2, 3)


class Patient:
    """Represents a registered patient and their linked-list visit history."""

    def __init__(self, patient_id, name, age, contact, category="Normal", priority=3):
        self.patient_id = patient_id
        self.name = name
        self.age = age
        self.contact = contact
        self.category = category
        self.priority = priority
        self.visit_history = SinglyLinkedList()

    def to_dict(self):
        """Serialize patient record and visit history for JSON persistence."""
        return {
            "patient_id": self.patient_id,
            "name": self.name,
            "age": self.age,
            "contact": self.contact,
            "category": self.category,
            "priority": self.priority,
            "visit_history": self.visit_history.to_list(),
        }


class Doctor:
    """Represents a hospital doctor with availability and consultation estimate."""

    def __init__(self, doctor_id, name, specialty, available=True, avg_consult_minutes=15):
        self.doctor_id = doctor_id
        self.name = name
        self.specialty = specialty
        self.available = available
        self.avg_consult_minutes = avg_consult_minutes
        self.appointment_queue = Queue()

    def to_dict(self):
        """Serialize doctor metadata."""
        return {
            "doctor_id": self.doctor_id,
            "name": self.name,
            "specialty": self.specialty,
            "available": self.available,
            "avg_consult_minutes": self.avg_consult_minutes,
        }


class HospitalManagementSystem:
    """Coordinates patient records, queues, emergency priority heap, appointments, and undo."""

    def __init__(self, data_file=None, undo_limit=20):
        self.data_file = data_file
        self.patients = HashTable()
        self.doctors = HashTable()
        self.normal_queue = Queue()
        self.emergency_heap = MinHeap(key=lambda entry: (entry["priority"], entry["arrival_seq"]))
        self.appointments = []
        self.undo_stack = Stack(max_size=undo_limit)

        self._arrival_seq = 0
        self._appointment_seq = 1000
        self._visit_seq = 1000

        if data_file and os.path.exists(data_file):
            self.load_from_json(data_file)

    # ------------------------------------------------------------------
    # Validation helpers
    # ------------------------------------------------------------------
    @staticmethod
    def validate_priority(priority):
        """Validate and return integer priority in 0..3."""
        if isinstance(priority, bool) or not isinstance(priority, int):
            raise ValueError("Priority must be an integer (0=Critical, 1=Emergency, 2=Urgent, 3=Normal).")
        if priority not in VALID_PRIORITIES:
            raise ValueError("Priority must be between 0 (Critical) and 3 (Normal).")
        return priority

    @staticmethod
    def validate_non_empty(value, field_name):
        """Validate that a string input is non-empty after stripping."""
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field_name} cannot be empty.")
        return value.strip()

    @staticmethod
    def validate_age(age):
        """Validate patient age is an integer between 0 and 130."""
        if isinstance(age, bool) or not isinstance(age, int) or age < 0 or age > 130:
            raise ValueError("Age must be a valid integer between 0 and 130.")
        return age

    @staticmethod
    def validate_datetime_fields(date_str, time_str):
        """Validate appointment date (YYYY-MM-DD) and time (HH:MM)."""
        date_clean = HospitalManagementSystem.validate_non_empty(date_str, "Appointment date")
        time_clean = HospitalManagementSystem.validate_non_empty(time_str, "Appointment time")
        try:
            datetime.strptime(date_clean, "%Y-%m-%d")
        except ValueError as exc:
            raise ValueError("Date must follow YYYY-MM-DD format (e.g., 2026-12-05).") from exc
        try:
            datetime.strptime(time_clean, "%H:%M")
        except ValueError as exc:
            raise ValueError("Time must follow 24-hour HH:MM format (e.g., 14:30).") from exc
        return date_clean, time_clean

    def _resolve_category_and_priority(self, category=None, priority=None):
        """Normalize category label and integer priority consistently."""
        if priority is not None:
            prio = self.validate_priority(priority)
            return PRIORITY_LABELS[prio], prio
        if category is not None:
            cat_key = self.validate_non_empty(category, "Category").lower()
            if cat_key not in CATEGORY_TO_PRIORITY:
                raise ValueError("Category must be Critical, Emergency, Urgent, or Normal.")
            prio = CATEGORY_TO_PRIORITY[cat_key]
            return PRIORITY_LABELS[prio], prio
        return "Normal", 3

    def _next_arrival_seq(self):
        self._arrival_seq += 1
        return self._arrival_seq

    def _next_appointment_id(self):
        self._appointment_seq += 1
        return f"A{self._appointment_seq}"

    def _next_visit_id(self):
        self._visit_seq += 1
        return f"V{self._visit_seq}"

    def _record_operation(self, op_type, description, payload):
        """Push a reversible operation record onto the manual Stack."""
        self.undo_stack.push(
            {
                "op_type": op_type,
                "description": description,
                "payload": payload,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
        )

    # ------------------------------------------------------------------
    # Patient Registration & Lookup
    # ------------------------------------------------------------------
    def register_patient(self, patient_id, name, age, contact, category="Normal", priority=None):
        """Register a new patient with a unique patient ID in the HashTable."""
        pid = self.validate_non_empty(patient_id, "Patient ID").upper()
        if self.patients.contains(pid):
            raise ValueError(f"Patient ID '{pid}' is already registered.")

        clean_name = self.validate_non_empty(name, "Patient name")
        valid_age = self.validate_age(age)
        clean_contact = self.validate_non_empty(contact, "Contact")
        clean_category, valid_priority = self._resolve_category_and_priority(category, priority)

        patient = Patient(
            patient_id=pid,
            name=clean_name,
            age=valid_age,
            contact=clean_contact,
            category=clean_category,
            priority=valid_priority,
        )
        self.patients.put(pid, patient)
        self._record_operation(
            "register_patient",
            f"Registered patient {pid} ({clean_name})",
            {"patient_id": pid},
        )
        return patient

    def get_patient(self, patient_id):
        """Fetch patient by ID in O(1) average time via HashTable."""
        pid = self.validate_non_empty(patient_id, "Patient ID").upper()
        return self.patients.get(pid)

    def search_patient(self, query):
        """Search patients by ID (HashTable / Binary Search) or name (Binary + Linear Search).

        Returns a dict with:
            - 'results': list of matching Patient objects
            - 'method': description of the search algorithm used
        """
        clean_query = self.validate_non_empty(query, "Search query")
        upper_query = clean_query.upper()

        # 1. Exact ID lookup via HashTable O(1) average + Binary Search verification
        if self.patients.contains(upper_query):
            sorted_by_id = merge_sort(self.patients.values(), key=lambda p: p.patient_id)
            idx = binary_search(sorted_by_id, upper_query, key=lambda p: p.patient_id)
            if idx != -1:
                return {
                    "results": [sorted_by_id[idx]],
                    "method": "HashTable O(1) lookup + Binary Search on Patient ID",
                }

        all_patients = self.patients.values()
        if not all_patients:
            return {"results": [], "method": "No patient records available"}

        # 2. Exact name match using Merge Sort + Binary Search
        sorted_by_name = merge_sort(all_patients, key=lambda p: p.name.lower())
        exact_matches = binary_search_all(
            sorted_by_name, clean_query.lower(), key=lambda p: p.name.lower()
        )
        if exact_matches:
            return {
                "results": exact_matches,
                "method": "Merge Sort + Binary Search (exact name match)",
            }

        # 3. Partial case-insensitive name or ID match via Linear Search
        lower_query = clean_query.lower()
        partial_matches = linear_search(
            sorted_by_name,
            predicate=lambda p: lower_query in p.name.lower() or lower_query in p.patient_id.lower(),
        )
        return {
            "results": partial_matches,
            "method": "Linear Search (partial name/ID match)",
        }

    def list_patients_sorted(self, sort_by="id", algorithm="merge", reverse=False):
        """Return all registered patients sorted manually by id, name, or priority."""
        patients_list = self.patients.values()
        key_map = {
            "id": lambda p: p.patient_id,
            "name": lambda p: p.name.lower(),
            "priority": lambda p: (p.priority, p.patient_id),
            "age": lambda p: p.age,
        }
        if sort_by not in key_map:
            raise ValueError("sort_by must be one of: id, name, priority, age.")

        sorter = merge_sort if algorithm == "merge" else quick_sort
        return sorter(patients_list, key=key_map[sort_by], reverse=reverse)

    # ------------------------------------------------------------------
    # Doctor & Appointment Management
    # ------------------------------------------------------------------
    def list_doctors(self):
        """Return all doctors sorted by doctor_id using Merge Sort."""
        return merge_sort(self.doctors.values(), key=lambda d: d.doctor_id)

    def set_doctor_availability(self, doctor_id, available):
        """Toggle a doctor's availability status."""
        did = self.validate_non_empty(doctor_id, "Doctor ID").upper()
        doctor = self.doctors.get(did)
        if doctor is None:
            raise ValueError(f"Doctor ID '{did}' not found.")
        doctor.available = bool(available)
        return doctor

    def book_appointment(self, patient_id, doctor_id, date_str, time_str, reason):
        """Book an appointment and add the patient to the normal FIFO queue."""
        pid = self.validate_non_empty(patient_id, "Patient ID").upper()
        patient = self.patients.get(pid)
        if patient is None:
            raise ValueError(f"Patient ID '{pid}' is not registered. Please register first.")

        did = self.validate_non_empty(doctor_id, "Doctor ID").upper()
        doctor = self.doctors.get(did)
        if doctor is None:
            raise ValueError(f"Doctor ID '{did}' not found.")
        if not doctor.available:
            raise ValueError(f"{doctor.name} ({did}) is currently unavailable.")

        clean_date, clean_time = self.validate_datetime_fields(date_str, time_str)
        clean_reason = self.validate_non_empty(reason, "Appointment reason")

        appointment_id = self._next_appointment_id()
        appointment = {
            "appointment_id": appointment_id,
            "patient_id": pid,
            "doctor_id": did,
            "date": clean_date,
            "time": clean_time,
            "reason": clean_reason,
            "status": "Scheduled",
        }
        self.appointments.append(appointment)

        queue_entry = {
            "patient_id": pid,
            "appointment_id": appointment_id,
            "doctor_id": did,
            "reason": clean_reason,
            "enqueued_at": f"{clean_date} {clean_time}",
        }
        self.normal_queue.enqueue(queue_entry)
        doctor.appointment_queue.enqueue(queue_entry)

        self._record_operation(
            "book_appointment",
            f"Booked appointment {appointment_id} for {pid} with {did}",
            {"appointment_id": appointment_id, "doctor_id": did, "patient_id": pid},
        )
        return appointment

    def get_sorted_appointments(self, sort_by="datetime", algorithm="merge", reverse=False):
        """Sort scheduled/all appointments manually using Merge Sort or Quick Sort."""
        key_map = {
            "datetime": lambda a: (a["date"], a["time"], a["appointment_id"]),
            "patient": lambda a: (
                self.patients.get(a["patient_id"]).name.lower()
                if self.patients.get(a["patient_id"])
                else a["patient_id"]
            ),
            "doctor": lambda a: a["doctor_id"],
            "status": lambda a: (a["status"], a["date"], a["time"]),
            "id": lambda a: a["appointment_id"],
        }
        if sort_by not in key_map:
            raise ValueError("sort_by must be one of: datetime, patient, doctor, status, id.")
        if algorithm not in ("merge", "quick"):
            raise ValueError("algorithm must be 'merge' or 'quick'.")

        sorter = merge_sort if algorithm == "merge" else quick_sort
        return sorter(self.appointments, key=key_map[sort_by], reverse=reverse)

    def cancel_appointment(self, appointment_id):
        """Cancel a scheduled appointment and remove it from pending queues."""
        aid = self.validate_non_empty(appointment_id, "Appointment ID").upper()
        matches = linear_search(self.appointments, predicate=lambda a: a["appointment_id"] == aid)
        if not matches:
            raise ValueError(f"Appointment ID '{aid}' not found.")

        appointment = matches[0]
        if appointment["status"] != "Scheduled":
            raise ValueError(
                f"Appointment '{aid}' cannot be cancelled (current status: {appointment['status']})."
            )

        previous_status = appointment["status"]
        appointment["status"] = "Cancelled"

        removed_normal = self.normal_queue.remove_where(
            lambda q: q.get("appointment_id") == aid
        )
        doctor = self.doctors.get(appointment["doctor_id"])
        removed_doc = None
        if doctor is not None:
            removed_doc = doctor.appointment_queue.remove_where(
                lambda q: q.get("appointment_id") == aid
            )

        self._record_operation(
            "cancel_appointment",
            f"Cancelled appointment {aid}",
            {
                "appointment_id": aid,
                "previous_status": previous_status,
                "removed_normal": removed_normal,
                "removed_doc": removed_doc,
                "doctor_id": appointment["doctor_id"],
            },
        )
        return appointment

    # ------------------------------------------------------------------
    # Emergency Registration & Queue Inspection
    # ------------------------------------------------------------------
    def add_emergency_patient(
        self,
        patient_id,
        priority,
        symptoms,
        doctor_id="D102",
        name=None,
        age=None,
        contact=None,
    ):
        """Register an emergency case in the Min-Heap priority queue.

        If the patient ID is not yet registered and name/age/contact are supplied,
        registers the patient automatically first.
        """
        pid = self.validate_non_empty(patient_id, "Patient ID").upper()
        valid_prio = self.validate_priority(priority)
        clean_symptoms = self.validate_non_empty(symptoms, "Symptoms")
        did = self.validate_non_empty(doctor_id, "Doctor ID").upper()
        if not self.doctors.contains(did):
            raise ValueError(f"Doctor ID '{did}' not found.")

        patient = self.patients.get(pid)
        auto_registered = False
        if patient is None:
            if name is None or age is None or contact is None:
                raise ValueError(
                    f"Patient '{pid}' is not registered. Provide name, age, and contact to register."
                )
            patient = Patient(
                patient_id=pid,
                name=self.validate_non_empty(name, "Patient name"),
                age=self.validate_age(age),
                contact=self.validate_non_empty(contact, "Contact"),
                category=PRIORITY_LABELS[valid_prio],
                priority=valid_prio,
            )
            self.patients.put(pid, patient)
            auto_registered = True
        else:
            # Update patient's active urgency classification if emergency is higher urgency
            if valid_prio < patient.priority:
                patient.priority = valid_prio
                patient.category = PRIORITY_LABELS[valid_prio]

        arrival_seq = self._next_arrival_seq()
        entry = {
            "patient_id": pid,
            "priority": valid_prio,
            "arrival_seq": arrival_seq,
            "symptoms": clean_symptoms,
            "doctor_id": did,
            "registered_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        }
        self.emergency_heap.push(entry)

        self._record_operation(
            "add_emergency",
            f"Added emergency case for {pid} (Priority {valid_prio}: {PRIORITY_LABELS[valid_prio]})",
            {
                "patient_id": pid,
                "arrival_seq": arrival_seq,
                "auto_registered": auto_registered,
            },
        )
        return entry

    def get_normal_queue_details(self):
        """Return normal FIFO queue entries enriched with patient, doctor, and wait estimates."""
        raw_items = self.normal_queue.to_list()
        details = []
        cumulative_wait = 0

        for position, item in enumerate(raw_items, start=1):
            patient = self.patients.get(item["patient_id"])
            doctor = self.doctors.get(item.get("doctor_id", ""))
            consult_mins = doctor.avg_consult_minutes if doctor else 15
            details.append(
                {
                    "position": position,
                    "patient_id": item["patient_id"],
                    "patient_name": patient.name if patient else "Unknown",
                    "appointment_id": item.get("appointment_id", "-"),
                    "doctor_id": item.get("doctor_id", "-"),
                    "doctor_name": doctor.name if doctor else "Unassigned",
                    "reason": item.get("reason", "-"),
                    "enqueued_at": item.get("enqueued_at", "-"),
                    "estimated_wait_mins": cumulative_wait,
                }
            )
            cumulative_wait += consult_mins
        return details

    def get_emergency_queue_ordered(self):
        """Return emergency heap items ordered by (priority, arrival_seq) without mutating heap."""
        items = self.emergency_heap.to_list()
        ordered = merge_sort(items, key=lambda e: (e["priority"], e["arrival_seq"]))
        details = []
        for position, item in enumerate(ordered, start=1):
            patient = self.patients.get(item["patient_id"])
            doctor = self.doctors.get(item.get("doctor_id", ""))
            details.append(
                {
                    "position": position,
                    "patient_id": item["patient_id"],
                    "patient_name": patient.name if patient else "Unknown",
                    "category": PRIORITY_LABELS[item["priority"]],
                    "priority": item["priority"],
                    "arrival_seq": item["arrival_seq"],
                    "symptoms": item["symptoms"],
                    "doctor_name": doctor.name if doctor else "On-Call Physician",
                    "registered_at": item.get("registered_at", "-"),
                }
            )
        return details

    # ------------------------------------------------------------------
    # Processing Patients & Visit History
    # ------------------------------------------------------------------
    def process_next_patient(self):
        """Process highest-priority emergency patient first, or next FIFO normal patient.

        Returns a dict describing the processed patient, or None if both queues are empty.
        """
        if not self.emergency_heap.is_empty():
            entry = self.emergency_heap.pop()
            patient = self.patients.get(entry["patient_id"])
            doctor = self.doctors.get(entry.get("doctor_id", ""))
            visit_id = self._next_visit_id()
            now = datetime.now()
            visit_record = {
                "visit_id": visit_id,
                "date": now.strftime("%Y-%m-%d"),
                "time": now.strftime("%H:%M"),
                "doctor_id": entry.get("doctor_id", "D102"),
                "doctor_name": doctor.name if doctor else "On-Call Physician",
                "category": PRIORITY_LABELS[entry["priority"]],
                "priority": entry["priority"],
                "notes": f"Emergency triage: {entry['symptoms']}",
            }
            if patient is not None:
                patient.visit_history.append(visit_record)

            self._record_operation(
                "process_emergency",
                f"Processed emergency patient {entry['patient_id']} ({PRIORITY_LABELS[entry['priority']]})",
                {
                    "entry": entry,
                    "visit_id": visit_id,
                    "patient_id": entry["patient_id"],
                },
            )
            return {
                "source": "emergency",
                "patient_id": entry["patient_id"],
                "patient_name": patient.name if patient else "Unknown",
                "category": PRIORITY_LABELS[entry["priority"]],
                "priority": entry["priority"],
                "symptoms_or_reason": entry["symptoms"],
                "doctor_name": doctor.name if doctor else "On-Call Physician",
                "visit_id": visit_id,
                "message": "Patient sent for immediate attention.",
            }

        if not self.normal_queue.is_empty():
            entry = self.normal_queue.dequeue()
            patient = self.patients.get(entry["patient_id"])
            doctor = self.doctors.get(entry.get("doctor_id", ""))
            if doctor is not None:
                doctor.appointment_queue.remove_where(
                    lambda q: q.get("appointment_id") == entry.get("appointment_id")
                )

            previous_appt_status = None
            aid = entry.get("appointment_id")
            if aid:
                matches = linear_search(self.appointments, predicate=lambda a: a["appointment_id"] == aid)
                if matches:
                    previous_appt_status = matches[0]["status"]
                    matches[0]["status"] = "Completed"

            visit_id = self._next_visit_id()
            now = datetime.now()
            visit_record = {
                "visit_id": visit_id,
                "date": now.strftime("%Y-%m-%d"),
                "time": now.strftime("%H:%M"),
                "doctor_id": entry.get("doctor_id", "D101"),
                "doctor_name": doctor.name if doctor else "Attending Physician",
                "category": "Normal",
                "priority": 3,
                "notes": f"Routine consultation: {entry.get('reason', 'General checkup')}",
            }
            if patient is not None:
                patient.visit_history.append(visit_record)

            self._record_operation(
                "process_normal",
                f"Processed normal queue patient {entry['patient_id']}",
                {
                    "entry": entry,
                    "visit_id": visit_id,
                    "patient_id": entry["patient_id"],
                    "previous_appt_status": previous_appt_status,
                },
            )
            return {
                "source": "normal",
                "patient_id": entry["patient_id"],
                "patient_name": patient.name if patient else "Unknown",
                "category": "Normal",
                "priority": 3,
                "symptoms_or_reason": entry.get("reason", "Routine consultation"),
                "doctor_name": doctor.name if doctor else "Attending Physician",
                "visit_id": visit_id,
                "message": "Patient checked in with attending doctor.",
            }

        return None

    def get_patient_history(self, patient_id):
        """Return a patient and their visit history list from their SinglyLinkedList."""
        pid = self.validate_non_empty(patient_id, "Patient ID").upper()
        patient = self.patients.get(pid)
        if patient is None:
            raise ValueError(f"Patient ID '{pid}' not found.")
        return patient, patient.visit_history.to_list()

    # ------------------------------------------------------------------
    # Stack-based Recent Operations & Undo
    # ------------------------------------------------------------------
    def get_recent_operations(self):
        """Return recent operations from top of stack to bottom."""
        return self.undo_stack.to_list()

    def undo_last_operation(self):
        """Revert the most recent reversible operation popped from undo_stack."""
        if self.undo_stack.is_empty():
            return None

        op = self.undo_stack.pop()
        op_type = op["op_type"]
        payload = op["payload"]

        if op_type == "register_patient":
            pid = payload["patient_id"]
            if self.patients.contains(pid):
                self.patients.remove(pid)

        elif op_type == "book_appointment":
            aid = payload["appointment_id"]
            for idx, appt in enumerate(self.appointments):
                if appt["appointment_id"] == aid:
                    self.appointments.pop(idx)
                    break
            self.normal_queue.remove_where(lambda q: q.get("appointment_id") == aid)
            doc = self.doctors.get(payload["doctor_id"])
            if doc is not None:
                doc.appointment_queue.remove_where(lambda q: q.get("appointment_id") == aid)

        elif op_type == "add_emergency":
            seq = payload["arrival_seq"]
            self.emergency_heap.remove_where(lambda e: e["arrival_seq"] == seq)
            if payload.get("auto_registered"):
                pid = payload["patient_id"]
                if self.patients.contains(pid):
                    self.patients.remove(pid)

        elif op_type == "cancel_appointment":
            aid = payload["appointment_id"]
            matches = linear_search(self.appointments, predicate=lambda a: a["appointment_id"] == aid)
            if matches:
                matches[0]["status"] = payload["previous_status"]
            if payload.get("removed_normal") is not None:
                self.normal_queue.enqueue(payload["removed_normal"])
            if payload.get("removed_doc") is not None:
                doc = self.doctors.get(payload["doctor_id"])
                if doc is not None:
                    doc.appointment_queue.enqueue(payload["removed_doc"])

        elif op_type == "process_emergency":
            pid = payload["patient_id"]
            patient = self.patients.get(pid)
            if patient is not None and not patient.visit_history.is_empty():
                patient.visit_history.delete(lambda v: v["visit_id"] == payload["visit_id"])
            self.emergency_heap.push(payload["entry"])

        elif op_type == "process_normal":
            pid = payload["patient_id"]
            entry = payload["entry"]
            patient = self.patients.get(pid)
            if patient is not None and not patient.visit_history.is_empty():
                patient.visit_history.delete(lambda v: v["visit_id"] == payload["visit_id"])
            aid = entry.get("appointment_id")
            if aid and payload.get("previous_appt_status") is not None:
                matches = linear_search(self.appointments, predicate=lambda a: a["appointment_id"] == aid)
                if matches:
                    matches[0]["status"] = payload["previous_appt_status"]
            # Restore entry to the front of normal_queue by rebuilding FIFO order
            existing = self.normal_queue.to_list()
            self.normal_queue.clear()
            self.normal_queue.enqueue(entry)
            for item in existing:
                self.normal_queue.enqueue(item)

        return op

    # ------------------------------------------------------------------
    # JSON Persistence
    # ------------------------------------------------------------------
    def load_from_json(self, file_path):
        """Load hospital state from a JSON file into manual data structures."""
        with open(file_path, "r", encoding="utf-8") as fh:
            data = json.load(fh)

        self.patients.clear()
        self.doctors.clear()
        self.normal_queue.clear()
        self.emergency_heap.clear()
        self.appointments = []
        self.undo_stack.clear()

        for doc_data in data.get("doctors", []):
            doc = Doctor(
                doctor_id=doc_data["doctor_id"],
                name=doc_data["name"],
                specialty=doc_data["specialty"],
                available=doc_data.get("available", True),
                avg_consult_minutes=doc_data.get("avg_consult_minutes", 15),
            )
            self.doctors.put(doc.doctor_id, doc)

        for p_data in data.get("patients", []):
            patient = Patient(
                patient_id=p_data["patient_id"],
                name=p_data["name"],
                age=p_data["age"],
                contact=p_data["contact"],
                category=p_data.get("category", "Normal"),
                priority=p_data.get("priority", 3),
            )
            for visit in p_data.get("visit_history", []):
                patient.visit_history.append(visit)
            self.patients.put(patient.patient_id, patient)

        for appt in data.get("appointments", []):
            self.appointments.append(dict(appt))

        for q_item in data.get("normal_queue", []):
            entry = dict(q_item)
            self.normal_queue.enqueue(entry)
            doc = self.doctors.get(entry.get("doctor_id", ""))
            if doc is not None:
                doc.appointment_queue.enqueue(entry)

        for e_item in data.get("emergency_queue", []):
            self.emergency_heap.push(dict(e_item))

        counters = data.get("counters", {})
        self._arrival_seq = counters.get("arrival_seq", 0)
        self._appointment_seq = counters.get("appointment_seq", 1000)
        self._visit_seq = counters.get("visit_seq", 1000)

    def save_to_json(self, file_path=None):
        """Persist current hospital state to JSON."""
        target_path = file_path or self.data_file
        if not target_path:
            raise ValueError("No target file path provided for saving.")

        sorted_doctors = merge_sort(self.doctors.values(), key=lambda d: d.doctor_id)
        sorted_patients = merge_sort(self.patients.values(), key=lambda p: p.patient_id)
        ordered_emergencies = merge_sort(
            self.emergency_heap.to_list(), key=lambda e: (e["priority"], e["arrival_seq"])
        )

        payload = {
            "doctors": [d.to_dict() for d in sorted_doctors],
            "patients": [p.to_dict() for p in sorted_patients],
            "appointments": list(self.appointments),
            "normal_queue": self.normal_queue.to_list(),
            "emergency_queue": ordered_emergencies,
            "counters": {
                "arrival_seq": self._arrival_seq,
                "appointment_seq": self._appointment_seq,
                "visit_seq": self._visit_seq,
            },
        }
        os.makedirs(os.path.dirname(target_path), exist_ok=True)
        with open(target_path, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, indent=2)
        return target_path
