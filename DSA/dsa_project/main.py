"""Console-based Hospital Emergency & Appointment Management System (Project 03)."""

import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from modules.management import PRIORITY_LABELS, HospitalManagementSystem
from modules.reporting import HospitalReporter

DEFAULT_DATA_FILE = os.path.join(BASE_DIR, "data", "sample_data.json")


def _prompt_int(message):
    """Prompt until the user enters a valid integer."""
    raw = input(message).strip()
    try:
        return int(raw)
    except ValueError as exc:
        raise ValueError(f"Invalid integer input: '{raw}'.") from exc


def _print_menu():
    """Display main console menu (options 1-8 match PDF specification + extended modules)."""
    print("\nHOSPITAL MANAGEMENT SYSTEM")
    print("1. Register Patient")
    print("2. Book Appointment")
    print("3. Add Emergency Patient")
    print("4. View Normal Patient Queue")
    print("5. Process Next Patient")
    print("6. Search Patient")
    print("7. View Patient History")
    print("8. Generate Report")
    print("9. View Emergency Priority Queue")
    print("10. Manage & Sort Appointments")
    print("11. View Doctors & Toggle Availability")
    print("12. Recent Operations & Undo (Stack)")
    print("13. Save / Reload Data")
    print("14. View DSA Complexity Summary")
    print("0. Exit")


def handle_register_patient(hms):
    """Handle Option 1: Register a new patient."""
    print("\n--- Register New Patient ---")
    patient_id = input("Patient ID (e.g., H106): ").strip()
    name = input("Patient Name: ").strip()
    age = _prompt_int("Age: ")
    contact = input("Contact Number: ").strip()
    print("Priority Convention: 0 = Critical, 1 = Emergency, 2 = Urgent, 3 = Normal")
    prio_raw = input("Priority [default 3 - Normal]: ").strip()
    priority = 3 if prio_raw == "" else int(prio_raw)

    patient = hms.register_patient(
        patient_id=patient_id,
        name=name,
        age=age,
        contact=contact,
        priority=priority,
    )
    print(
        f"Patient registered successfully: {patient.patient_id} | "
        f"{patient.name} | Category: {patient.category} (Priority {patient.priority})"
    )


def handle_book_appointment(hms):
    """Handle Option 2: Book an appointment with a doctor."""
    print("\n--- Book Appointment ---")
    print("Available Doctors:")
    for doc in hms.list_doctors():
        status = "Available" if doc.available else "Unavailable"
        print(f"  {doc.doctor_id} - {doc.name} ({doc.specialty}) [{status}]")

    patient_id = input("Patient ID: ").strip()
    doctor_id = input("Doctor ID: ").strip()
    date_str = input("Date (YYYY-MM-DD): ").strip()
    time_str = input("Time (HH:MM, 24h): ").strip()
    reason = input("Reason for Visit: ").strip()

    appt = hms.book_appointment(patient_id, doctor_id, date_str, time_str, reason)
    print(
        f"Appointment booked! ID: {appt['appointment_id']} | "
        f"Patient: {appt['patient_id']} | Doctor: {appt['doctor_id']} | "
        f"Slot: {appt['date']} {appt['time']}"
    )


def handle_add_emergency(hms):
    """Handle Option 3: Add an emergency patient to the Min-Heap."""
    print("\n--- Add Emergency Patient ---")
    print("Priority Convention: 0 = Critical, 1 = Emergency, 2 = Urgent, 3 = Normal")
    patient_id = input("Patient ID: ").strip().upper()
    existing = hms.patients.get(patient_id)

    name = age = contact = None
    if existing is None:
        print(f"Patient '{patient_id}' not found. Enter registration details:")
        name = input("Patient Name: ").strip()
        age = _prompt_int("Age: ")
        contact = input("Contact Number: ").strip()
    else:
        print(f"Found registered patient: {existing.name} (Age {existing.age})")

    priority = _prompt_int("Priority (0-3): ")
    symptoms = input("Symptoms / Triage Notes: ").strip()
    doctor_id = input("Assigned Doctor ID [default D102]: ").strip() or "D102"

    entry = hms.add_emergency_patient(
        patient_id=patient_id,
        priority=priority,
        symptoms=symptoms,
        doctor_id=doctor_id,
        name=name,
        age=age,
        contact=contact,
    )
    print(
        f"Emergency case queued! Patient: {entry['patient_id']} | "
        f"Category: {PRIORITY_LABELS[entry['priority']]} (Priority {entry['priority']}) | "
        f"Arrival Seq: #{entry['arrival_seq']}"
    )


def handle_view_normal_queue(hms):
    """Handle Option 4: View normal FIFO waiting queue."""
    print("\n--- Normal Patient Queue (FIFO) ---")
    details = hms.get_normal_queue_details()
    if not details:
        print("Normal patient queue is currently empty.")
        return

    for item in details:
        print(
            f"{item['position']}. {item['patient_id']} - {item['patient_name']} | "
            f"Appt: {item['appointment_id']} | Doctor: {item['doctor_name']} | "
            f"Reason: {item['reason']} | Est. Wait: {item['estimated_wait_mins']} mins"
        )


def handle_process_next(hms):
    """Handle Option 5: Process next highest-priority emergency or FIFO normal patient."""
    print("Processing next patient...")
    result = hms.process_next_patient()
    if result is None:
        print("\nNo patients waiting in either Emergency or Normal queues.")
        return

    print()
    print(f"Patient ID: {result['patient_id']}")
    print(f"Patient name: {result['patient_name']}")
    print(f"Category: {result['category']}")
    print(f"Priority: {result['priority']}")
    print(f"Attending Doctor: {result['doctor_name']}")
    print(f"Visit Record ID: {result['visit_id']}")
    print()
    print(result["message"])


def handle_search_patient(hms):
    """Handle Option 6: Search patient records by ID or name."""
    print("\n--- Search Patient ---")
    query = input("Enter Patient ID or Name: ").strip()
    outcome = hms.search_patient(query)
    print(f"Search Method: {outcome['method']}")
    results = outcome["results"]
    if not results:
        print("No matching patient records found.")
        return

    for p in results:
        print(
            f"- {p.patient_id} | {p.name} | Age: {p.age} | Contact: {p.contact} | "
            f"Category: {p.category} (Priority {p.priority}) | Visits: {p.visit_history.size()}"
        )


def handle_view_history(hms):
    """Handle Option 7: View patient visit history stored in a Singly Linked List."""
    print("\n--- Patient Visit History (Linked List) ---")
    patient_id = input("Enter Patient ID: ").strip()
    patient, visits = hms.get_patient_history(patient_id)
    print(f"Patient: {patient.patient_id} - {patient.name} (Category: {patient.category})")
    if not visits:
        print("No previous visits recorded.")
        return

    for idx, visit in enumerate(visits, start=1):
        print(
            f"  {idx}. [{visit['visit_id']}] {visit['date']} {visit['time']} | "
            f"{visit['doctor_name']} | {visit['category']} (P{visit['priority']}) | "
            f"Notes: {visit['notes']}"
        )


def handle_view_emergency_queue(hms):
    """Handle Option 9: View emergency Min-Heap ordered by priority and arrival_seq."""
    print("\n--- Emergency Priority Queue (Min-Heap) ---")
    entries = hms.get_emergency_queue_ordered()
    if not entries:
        print("Emergency priority queue is currently empty.")
        return

    for item in entries:
        print(
            f"{item['position']}. {item['patient_id']} - {item['patient_name']} | "
            f"{item['category']} (P{item['priority']}, Seq #{item['arrival_seq']}) | "
            f"Doctor: {item['doctor_name']} | Symptoms: {item['symptoms']}"
        )


def handle_manage_appointments(hms):
    """Handle Option 10: Display, sort (Merge/Quick Sort), or cancel appointments."""
    print("\n--- Appointment Management ---")
    print("1. View Appointments (Sorted)")
    print("2. Cancel Appointment")
    sub = input("Choose action: ").strip()

    if sub == "1":
        print("Sort by: datetime | patient | doctor | status | id")
        sort_by = (input("Field [default datetime]: ").strip() or "datetime").lower()
        algo = (input("Algorithm (merge / quick) [default merge]: ").strip() or "merge").lower()
        rev_raw = input("Descending order? (y/n) [default n]: ").strip().lower()
        reverse = rev_raw == "y"

        sorted_appts = hms.get_sorted_appointments(sort_by=sort_by, algorithm=algo, reverse=reverse)
        if not sorted_appts:
            print("No appointments found.")
            return
        print(f"\nAppointments sorted by '{sort_by}' using {algo.title()} Sort:")
        for appt in sorted_appts:
            patient = hms.patients.get(appt["patient_id"])
            doctor = hms.doctors.get(appt["doctor_id"])
            p_name = patient.name if patient else appt["patient_id"]
            d_name = doctor.name if doctor else appt["doctor_id"]
            print(
                f"  {appt['appointment_id']} | {appt['date']} {appt['time']} | "
                f"{p_name} ({appt['patient_id']}) -> {d_name} | "
                f"[{appt['status']}] | {appt['reason']}"
            )
    elif sub == "2":
        appt_id = input("Enter Appointment ID to cancel (e.g., A1001): ").strip()
        cancelled = hms.cancel_appointment(appt_id)
        print(f"Appointment {cancelled['appointment_id']} has been cancelled.")
    else:
        print("Invalid sub-option.")


def handle_doctors(hms):
    """Handle Option 11: View doctors and toggle availability."""
    print("\n--- Doctors & Availability ---")
    for doc in hms.list_doctors():
        status = "Available" if doc.available else "Unavailable"
        print(
            f"  {doc.doctor_id} | {doc.name} ({doc.specialty}) | "
            f"Status: {status} | Queue Size: {doc.appointment_queue.size()}"
        )
    toggle = input("Toggle availability for a doctor? Enter Doctor ID or press Enter to skip: ").strip()
    if toggle:
        doc = hms.doctors.get(toggle.upper())
        if doc is None:
            print(f"Doctor ID '{toggle}' not found.")
            return
        updated = hms.set_doctor_availability(doc.doctor_id, not doc.available)
        state = "Available" if updated.available else "Unavailable"
        print(f"Updated {updated.name} ({updated.doctor_id}) -> {state}.")


def handle_undo_stack(hms):
    """Handle Option 12: View recent operations stack or undo last operation."""
    print("\n--- Recent Operations Stack (LIFO) ---")
    ops = hms.get_recent_operations()
    if not ops:
        print("No recent operations recorded.")
        return

    for idx, op in enumerate(ops, start=1):
        print(f"  {idx}. [{op['timestamp']}] {op['description']}")

    confirm = input("Undo the most recent operation? (y/n): ").strip().lower()
    if confirm == "y":
        reverted = hms.undo_last_operation()
        if reverted:
            print(f"Reverted operation: {reverted['description']}")


def handle_persistence(hms):
    """Handle Option 13: Save current state to JSON or reload starter data."""
    print("\n--- Data Persistence ---")
    print("1. Save current state to sample_data.json")
    print("2. Reload data from sample_data.json")
    choice = input("Choose action: ").strip()
    if choice == "1":
        path = hms.save_to_json(DEFAULT_DATA_FILE)
        print(f"Data saved to {path}")
    elif choice == "2":
        hms.load_from_json(DEFAULT_DATA_FILE)
        print("Data reloaded from sample_data.json.")
    else:
        print("Invalid option.")


def main():
    """Run the interactive Hospital Emergency & Appointment Management System console."""
    print("#-------HOSPITAL MANAGEMENT SYSTEM----------#")
    print("Academic Simulation Notice: Not a clinically validated triage system.")
    print("Do not use this application for real medical decisions.")

    hms = HospitalManagementSystem(data_file=DEFAULT_DATA_FILE)
    reporter = HospitalReporter(hms)

    actions = {
        "1": handle_register_patient,
        "2": handle_book_appointment,
        "3": handle_add_emergency,
        "4": handle_view_normal_queue,
        "5": handle_process_next,
        "6": handle_search_patient,
        "7": handle_view_history,
        "8": lambda system: print("\n" + reporter.format_report()),
        "9": handle_view_emergency_queue,
        "10": handle_manage_appointments,
        "11": handle_doctors,
        "12": handle_undo_stack,
        "13": handle_persistence,
        "14": lambda _system: print("\n" + reporter.format_complexity_table()),
    }

    while True:
        _print_menu()
        choice = input("\nEnter choice: ").strip()
        if choice == "0":
            print("Exiting Hospital Management System. Goodbye!")
            break

        handler = actions.get(choice)
        if handler is None:
            print("Invalid choice. Please enter a number from 0 to 14.")
            continue

        try:
            handler(hms)
        except ValueError as err:
            print(f"Input Error: {err}")
        except Exception as err:
            print(f"Operation Error: {err}")


if __name__ == "__main__":
    main()
