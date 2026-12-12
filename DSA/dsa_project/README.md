# Hospital Emergency & Appointment Management System (Project 03)

A console-based Python 3 application implementing **Project 03** from the Data Structures & Algorithms (DSA) project specification. All required data structures and sorting/searching algorithms are implemented manually without relying on built-in substitutes such as `sort()`, `sorted()`, `heapq`, or `collections.deque`.

> **Academic Simulation Notice:** This is a simplified academic simulation, not a clinically validated triage system. It must not be used to make real medical decisions.

---

## Project Objectives & Functional Modules

- **Patient Registration (`HashTable`)**: Register patients with unique IDs (`H101`, `H102`, ...).
- **Patient Search (`HashTable`, `Binary Search`, `Linear Search`)**: Search by exact patient ID, exact name, or partial name.
- **Appointment Booking & Management (`Queue`, `Merge Sort`, `Quick Sort`)**: Schedule appointments with doctors, display/sort appointments by date/time, patient, doctor, status, or ID, and cancel appointments.
- **Normal Patient Queue (`Queue`)**: Maintain routine appointments in strict FIFO order with estimated waiting times.
- **Emergency Registration & Triage (`MinHeap`)**: Prioritize emergency cases using a binary min-heap.
- **Patient Visit History (`SinglyLinkedList`)**: Maintain chronological visit records per patient.
- **Recent Operations & Undo (`Stack`)**: Track recent operations and undo the latest reversible action.
- **Doctor Availability & Reporting (`HospitalReporter`)**: Track doctor availability, queue workload, category counts, and operational summaries.

---

## Priority Convention & Tie-Breaking Rule

| Priority Value | Category  | Meaning |
| :-: | --- | --- |
| `0` | Critical  | Highest urgency; immediate life-threatening care |
| `1` | Emergency | Urgent emergency care |
| `2` | Urgent    | Elevated priority |
| `3` | Normal    | Routine appointment |

- **Lower numerical values indicate higher priority.**
- **Tie-Breaking Rule:** Each emergency entry receives a monotonically increasing `arrival_seq` integer (`1, 2, 3, ...`). The Min-Heap compares `(priority, arrival_seq)`, ensuring that when two patients share the same priority, the patient who arrived earlier is served first (FIFO within priority).

---

## Project Structure

```text
dsa_project/
|-- main.py
|-- modules/
|   |-- __init__.py
|   |-- management.py
|   |-- reporting.py
|-- data_structures/
|   |-- __init__.py
|   |-- hash_table.py
|   |-- stack.py
|   |-- queue.py
|   |-- linked_list.py
|   |-- heap.py
|-- algorithms/
|   |-- __init__.py
|   |-- sorting.py
|   |-- searching.py
|-- data/
|   |-- sample_data.json
|-- tests/
|   |-- test_cases.py
|-- README.md
```

---

## Data Structure Selection & Complexity Analysis

| Module / Purpose | Chosen DSA | Why Selected (vs. Alternatives) | Time Complexity | Space Complexity |
| --- | --- | --- | --- | --- |
| Patient & Doctor Records | **Hash Table** (Separate Chaining + Dynamic Resize) | Provides $O(1)$ average lookup by unique ID vs. $O(n)$ in an unsorted list or $O(\log n)$ in a balanced BST. | `put`/`get`/`remove`: $O(1)$ avg, $O(n)$ worst | $O(n + \text{capacity})$ |
| Normal Patient Queue | **Linked Queue (FIFO)** | Head/tail pointers give $O(1)$ enqueue and dequeue without array shifting ($O(n)$ on `list.pop(0)`). | `enqueue`/`dequeue`/`peek`: $O(1)$ | $O(n)$ |
| Emergency Triage | **Binary Min-Heap** | Finds and removes the minimum-priority patient in $O(\log n)$ vs. $O(n)$ scanning an unsorted list or $O(n)$ shifting a sorted array. | `push`/`pop`: $O(\log n)$, `peek`: $O(1)$, `heapify`: $O(n)$ | $O(n)$ |
| Patient Visit History | **Singly Linked List** | Tail pointer supports $O(1)$ chronological append and grows dynamically per patient without contiguous array reallocation. | `append`: $O(1)$, `find`/`delete`: $O(n)$ | $O(n)$ |
| Recent Operations / Undo | **Linked Stack (LIFO)** | Last-In, First-Out naturally matches undo rollback semantics in $O(1)$ per push/pop. | `push`/`pop`/`peek`: $O(1)$ | $O(k)$ |
| Appointment & Patient Sorting | **Merge Sort & Quick Sort** | Both deliver $O(n \log n)$ performance vs. $O(n^2)$ bubble/insertion sort; Merge Sort guarantees stability for multi-field sorting, while Quick Sort (median-of-three) offers fast average sorting. | Merge: $O(n \log n)$ worst; Quick: $O(n \log n)$ avg, $O(n^2)$ worst | Merge: $O(n)$, Quick: $O(\log n)$ stack |
| Record Search | **Binary Search & Linear Search** | Binary Search finds exact ID/name in $O(\log n)$ on sorted views; Linear Search supports partial substring matching in $O(n)$. | Binary: $O(\log n)$; Linear: $O(n)$ | Binary: $O(1)$; Linear: $O(k)$ |

---

## Running the Application

From `d:\python basics\DSA\dsa_project`:

```bash
python main.py
```

## Running the Test Suite

```bash
python -m unittest tests/test_cases.py -v
```
