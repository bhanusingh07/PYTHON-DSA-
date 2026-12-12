# Intelligent Inventory & Order Management System (Project 02)

A console-based Python 3 application implementing **Project 02** from the DSA Project Mastersheet. All core data structures and sorting/searching algorithms are implemented manually without relying on built-in substitutes (`sort()`, `sorted()`, `heapq`, or `collections.deque`).

---

## Functional Modules Implemented

- **Product Management (`HashTable`)**: Add, update, and delete products with unique IDs (`P101`–`P107` starter dataset).
- **Product Search (`HashTable`, `Binary Search`, `Linear Search`)**: Search by exact product ID, exact name, or partial name/category match.
- **Inventory Display & Category Summary**: View full inventory, filter by category, or inspect category-wise stock & valuation.
- **Manual Sorting (`Merge Sort`, `Quick Sort`)**: Sort products by price, quantity, name, ID, or units sold.
- **Order Placement & FIFO Processing (`Queue`)**: Create single-item or multi-item customer orders with stock validation, and process pending orders in arrival order.
- **Low-Stock Alerts & Replenishment (`MinHeap`)**: Identify products below a configurable stock threshold and suggest restock quantities.
- **Best-Selling Products (`MaxHeap`)**: Extract Top 5 best-selling products by units sold and revenue.
- **Order & Stock History (`SinglyLinkedList`)**: Maintain chronological processed order history, per-customer purchase history, and stock movement logs.
- **Undo Support (`Stack`)**: Revert the most recent product or order operation.
- **Sales Report (`InventoryReporter`)**: Display order counts, revenue totals, low-stock counts, top sellers, and category valuation.

---

## Project Structure

```text
DSA_P2/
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

| Component / Purpose | Chosen DSA | Why Selected (vs. Alternatives) | Time Complexity | Space Complexity |
| --- | --- | --- | --- | --- |
| Product & Customer Lookup | **Hash Table** (Separate Chaining + Resizing) | $O(1)$ average lookup by product ID vs. $O(n)$ linear list scan. | `put`/`get`/`remove`: $O(1)$ avg, $O(n)$ worst | $O(n + \text{capacity})$ |
| Pending Orders | **Linked Queue (FIFO)** | Head/tail pointers process orders in arrival order in $O(1)$ vs. $O(n)$ list front-popping. | `enqueue`/`dequeue`/`peek`: $O(1)$ | $O(n)$ |
| Undo Recent Action | **Linked Stack (LIFO)** | Last-In, First-Out naturally reverses the latest inventory or order mutation in $O(1)$. | `push`/`pop`/`peek`: $O(1)$ | $O(k)$ |
| Low-Stock Replenishment | **Binary Min-Heap** | Efficiently retrieves the lowest-stock items in $O(\log n)$ per extraction vs. $O(n \log n)$ full sort. | `push`/`pop`: $O(\log n)$, `peek`: $O(1)$ | $O(n)$ |
| Top-Selling Products | **Binary Max-Heap** | Extracts top-$k$ best sellers in $O(n + k \log n)$ without sorting the entire catalog. | `push`/`pop`: $O(\log n)$, `peek`: $O(1)$ | $O(n)$ |
| Order & Stock Audit Logs | **Singly Linked List** | Tail pointer enables $O(1)$ chronological append without array resizing. | `append`: $O(1)$, `delete`/`find`: $O(n)$ | $O(n)$ |
| Inventory Sorting | **Merge Sort & Quick Sort** | Both achieve $O(n \log n)$ scaling vs. $O(n^2)$ quadratic sorts; Merge Sort is stable, Quick Sort uses median-of-three pivots. | Merge: $O(n \log n)$; Quick: $O(n \log n)$ avg, $O(n^2)$ worst | Merge: $O(n)$; Quick: $O(\log n)$ stack |
| Product Search | **Binary Search & Linear Search** | Binary Search gives $O(\log n)$ exact lookups on sorted views; Linear Search handles substring/category queries in $O(n)$. | Binary: $O(\log n)$; Linear: $O(n)$ | Binary: $O(1)$; Linear: $O(k)$ |

---

## Running the Application

From `d:\python basics\DSA\DSA_P2`:

```bash
python main.py
```

## Running Tests

```bash
python -m unittest tests/test_cases.py -v
```
