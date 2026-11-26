# Smart Canteen Order and Stock Management
# Processes successive customer orders, calculates customer bills, updates stock
# for valid/available quantities, rejects unavailable quantities, and generates
# a daily sales and remaining inventory summary.

DEFAULT_MENU = {
    "SAMOSA": {"price": 15.0, "stock": 40},
    "IDLI PLATE": {"price": 35.0, "stock": 30},
    "VEG PUFF": {"price": 25.0, "stock": 25},
    "MASALA DOSA": {"price": 50.0, "stock": 20},
    "COLD COFFEE": {"price": 45.0, "stock": 25},
    "TEA": {"price": 12.0, "stock": 50},
}


def initialize_inventory(menu_items):
    """Creates a clean working copy of menu prices, initial stock, and current stock."""
    inventory = {}
    for raw_name, details in menu_items.items():
        name = raw_name.strip().upper()
        if not name:
            raise ValueError("Item name cannot be empty.")
        price = float(details["price"])
        stock = int(details["stock"])
        if price < 0 or stock < 0:
            raise ValueError(f"Item '{name}' cannot have negative price or stock.")
        inventory[name] = {
            "price": price,
            "initial_stock": stock,
            "remaining_stock": stock,
            "units_sold": 0,
            "revenue": 0.0,
        }
    return inventory


def process_order(inventory, order_items, tax_percent=5.0, discount_percent=0.0):
    """
    order_items: list of dicts with keys 'item' (str) and 'quantity' (int)
    Validates each requested item and quantity against remaining stock.
    If an item is unavailable or requested quantity exceeds stock, rejects that item
    and leaves inventory unchanged for it.
    """
    accepted_lines = []
    rejected_lines = []
    subtotal = 0.0

    for entry in order_items:
        item_name = entry["item"].strip().upper()
        qty = int(entry["quantity"])

        if qty <= 0:
            rejected_lines.append({
                "item": item_name,
                "requested": qty,
                "reason": "Quantity must be a positive integer.",
            })
            continue

        if item_name not in inventory:
            rejected_lines.append({
                "item": item_name,
                "requested": qty,
                "reason": "Item not found on canteen menu.",
            })
            continue

        item_rec = inventory[item_name]
        available = item_rec["remaining_stock"]

        if qty > available:
            rejected_lines.append({
                "item": item_name,
                "requested": qty,
                "reason": f"Insufficient stock (Available: {available}).",
            })
            continue

        line_total = item_rec["price"] * qty
        item_rec["remaining_stock"] -= qty
        item_rec["units_sold"] += qty
        item_rec["revenue"] += line_total
        subtotal += line_total

        accepted_lines.append({
            "item": item_name,
            "unit_price": item_rec["price"],
            "quantity": qty,
            "line_total": line_total,
        })

    discount_amount = subtotal * (max(0.0, discount_percent) / 100.0)
    taxable_amount = subtotal - discount_amount
    tax_amount = taxable_amount * (max(0.0, tax_percent) / 100.0)
    final_bill = taxable_amount + tax_amount

    return {
        "accepted": accepted_lines,
        "rejected": rejected_lines,
        "subtotal": subtotal,
        "discount": discount_amount,
        "tax": tax_amount,
        "final_bill": final_bill,
    }


def print_order_bill(order_num, bill, currency="INR"):
    print("\n" + "-" * 60)
    print(f"CUSTOMER ORDER #{order_num} BILL")
    print("-" * 60)

    if bill["accepted"]:
        for line in bill["accepted"]:
            print(
                f"  {line['item']:<16} x {line['quantity']:<3} @ {line['unit_price']:>6.2f} "
                f"= {line['line_total']:>8.2f} {currency}"
            )
    else:
        print("  No items accepted in this order.")

    if bill["rejected"]:
        print("\n  Rejected Items:")
        for rej in bill["rejected"]:
            print(f"    ! {rej['item']} (Qty: {rej['requested']}) -> {rej['reason']}")

    print("-" * 60)
    print(f"  Subtotal   : {bill['subtotal']:>8.2f} {currency}")
    if bill["discount"] > 0:
        print(f"  Discount   : -{bill['discount']:>7.2f} {currency}")
    if bill["tax"] > 0:
        print(f"  Tax        : +{bill['tax']:>7.2f} {currency}")
    print(f"  Total Bill : {bill['final_bill']:>8.2f} {currency}")
    print("-" * 60)


def print_daily_summary(inventory, total_orders, total_revenue, currency="INR"):
    print("\n" + "=" * 78)
    print("DAILY CANTEEN SALES & REMAINING STOCK SUMMARY")
    print("=" * 78)
    print(f"{'Item':<16} | {'Init':>5} | {'Sold':>5} | {'Left':>5} | {'Price':>7} | {'Sales':>9}")
    print("-" * 78)

    total_units_sold = 0
    total_remaining = 0

    for name, rec in inventory.items():
        total_units_sold += rec["units_sold"]
        total_remaining += rec["remaining_stock"]
        print(
            f"{name:<16} | {rec['initial_stock']:>5} | {rec['units_sold']:>5} | "
            f"{rec['remaining_stock']:>5} | {rec['price']:>7.2f} | {rec['revenue']:>9.2f}"
        )

    print("-" * 78)
    print(f"Orders Processed   : {total_orders}")
    print(f"Total Units Sold   : {total_units_sold}")
    print(f"Total Units Left   : {total_remaining}")
    print(f"Total Daily Sales  : {total_revenue:.2f} {currency}")
    print("=" * 78)


def display_menu(inventory, currency="INR"):
    print("\nCurrent Canteen Menu & Stock:")
    for name, rec in inventory.items():
        status = f"Stock: {rec['remaining_stock']}" if rec["remaining_stock"] > 0 else "SOLD OUT"
        print(f"  - {name:<15} | {rec['price']:>6.2f} {currency} | {status}")


def main():
    print("Smart Canteen Order and Stock Management System")
    tax_pct = float(input("Enter tax percentage (e.g., 5): ") or 5.0)
    discount_pct = float(input("Enter flat order discount percentage (e.g., 0): ") or 0.0)

    inventory = initialize_inventory(DEFAULT_MENU)
    order_count = 0
    total_daily_revenue = 0.0

    while True:
        display_menu(inventory)
        start_order = input("\nStart a new customer order? (y/n): ").strip().lower()
        if start_order not in ("y", "yes"):
            break

        order_count += 1
        order_items = []
        print(f"\n--- Entering Items for Order #{order_count} ---")

        while True:
            item_name = input("  Enter item name (or 'done' to finish order): ").strip()
            if item_name.lower() == "done":
                break
            qty_raw = input("  Enter quantity: ").strip()
            if not qty_raw.lstrip("-").isdigit():
                print("  Invalid quantity; please enter a whole number.")
                continue
            order_items.append({"item": item_name, "quantity": int(qty_raw)})

        bill = process_order(
            inventory=inventory,
            order_items=order_items,
            tax_percent=tax_pct,
            discount_percent=discount_pct,
        )
        total_daily_revenue += bill["final_bill"]
        print_order_bill(order_count, bill)

    print_daily_summary(
        inventory=inventory,
        total_orders=order_count,
        total_revenue=total_daily_revenue,
    )


if __name__ == "__main__":
    main()
