"""Sales, inventory valuation, and DSA complexity reporting module."""


def format_currency(amount):
    """Format numeric currency cleanly in ASCII-safe Indian rupee notation."""
    if isinstance(amount, float) and amount.is_integer():
        amount = int(amount)
    if isinstance(amount, int):
        return f"Rs. {amount:,}"
    return f"Rs. {amount:,.2f}"


class InventoryReporter:
    """Computes operational metrics, sales reports, and complexity summaries."""

    def __init__(self, system):
        self.system = system

    def generate_sales_stats(self):
        """Aggregate inventory valuation, order counts, revenue, and top sellers."""
        products = self.system.products.values()
        total_stock_units = 0
        total_inventory_value = 0
        total_units_sold = 0

        for p in products:
            total_stock_units += p.stock
            total_inventory_value += p.price * p.stock
            total_units_sold += p.units_sold

        history = self.system.order_history.to_list()
        total_revenue = sum(order["total_amount"] for order in history)
        pending = self.system.pending_orders.to_list()
        pending_value = sum(order["total_amount"] for order in pending)

        low_stock_items = self.system.get_low_stock_products()
        top_sellers = self.system.get_top_selling_products(top_n=5)

        return {
            "total_products": len(products),
            "total_stock_units": total_stock_units,
            "total_inventory_value": total_inventory_value,
            "pending_orders": len(pending),
            "pending_order_value": pending_value,
            "processed_orders": len(history),
            "total_orders": len(pending) + len(history),
            "total_units_sold": total_units_sold,
            "total_revenue": total_revenue,
            "low_stock_count": len(low_stock_items),
            "low_stock_threshold": self.system.low_stock_threshold,
            "top_sellers": top_sellers,
            "category_summary": self.system.get_category_summary(),
        }

    def format_sales_report(self):
        """Render formatted sales and inventory report for the console."""
        stats = self.generate_sales_stats()
        lines = [
            "============================================================",
            "               SALES & INVENTORY SUMMARY REPORT             ",
            "============================================================",
            f"Total Distinct Products   : {stats['total_products']}",
            f"Total Units in Stock      : {stats['total_stock_units']}",
            f"Total Inventory Value     : Rs. {stats['total_inventory_value']:,}",
            f"Low-Stock Alerts (< {stats['low_stock_threshold']:<2})   : {stats['low_stock_count']}",
            "",
            f"Total Orders Placed       : {stats['total_orders']}",
            f"  - Pending (In Queue)    : {stats['pending_orders']} (Rs. {stats['pending_order_value']:,})",
            f"  - Processed (Completed) : {stats['processed_orders']}",
            f"Total Units Sold          : {stats['total_units_sold']}",
            f"Total Sales Revenue       : Rs. {stats['total_revenue']:,}",
            "",
            "Top 5 Best-Selling Products (Max-Heap):",
        ]
        if not stats["top_sellers"]:
            lines.append("  No processed sales recorded yet.")
        else:
            for rank, prod in enumerate(stats["top_sellers"], start=1):
                rev = prod.units_sold * prod.price
                lines.append(
                    f"  {rank}. {prod.product_id} | {prod.name:<14} | "
                    f"Sold: {prod.units_sold:>3} | Revenue: Rs. {rev:,}"
                )

        lines.extend(["", "Category-Wise Inventory Valuation:"])
        for row in stats["category_summary"]:
            lines.append(
                f"  - {row['category']:<14}: {row['product_count']} items, "
                f"{row['total_stock']} units, Rs. {row['inventory_value']:,}"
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
                "Product & Cust. Map   | HashTable (Chaining)   | O(1) / O(n)      | O(n)",
                "Pending Order Queue   | Linked Queue (FIFO)    | O(1) / O(1)      | O(n)",
                "Undo History          | Linked Stack (LIFO)    | O(1) / O(1)      | O(k)",
                "Low-Stock Alerts      | Binary Min-Heap        | O(log n) pop     | O(n)",
                "Top-Selling Products  | Binary Max-Heap        | O(log n) pop     | O(n)",
                "Order & Stock Logs    | Singly Linked List     | O(1) append/O(n) | O(n)",
                "Product Sorting       | Merge Sort             | O(n log n)       | O(n)",
                "Product Sorting       | Quick Sort (Med-of-3)  | O(n log n)/O(n^2)| O(log n)",
                "ID / Exact Lookup     | Binary Search          | O(log n)         | O(1)",
                "Partial Name Search   | Linear Search          | O(n)             | O(k)",
                "==========================================================================",
            ]
        )
