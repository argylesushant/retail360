import csv
from pathlib import Path
from collections import Counter, defaultdict

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "source"



# ==========================================
# 1. EXPECTED RECORD COUNTS AND KEYS
# ==========================================

expected = {
    "customers": (200, ("customer_id",)),
    "products": (12, ("product_id",)),
    "campaigns": (4, ("campaign_id",)),
    "sessions": (2700, ("session_id",)),
    "web_events": (9000, ("event_id",)),
    "orders": (900, ("order_id",)),
    "order_items": (1800, ("order_item_id",)),
    "ad_daily": (360, ("ad_date", "campaign_id")),
    "refunds": (90, ("refund_id",))
}

tables = {}



# ==========================================
# 2. RECORD COUNT AND PRIMARY KEY CHECK
# ==========================================
for name, (count, columns) in expected.items():

    with (SOURCE / f"{name}.csv").open(
        encoding="utf-8",
        newline=""
    ) as f:

        rows = list(csv.DictReader(f))

    keys = [
        tuple(row[c] for c in columns)
        for row in rows
    ]

    assert len(rows) == count, (
        f"{name}: incorrect count"
    )

    assert all(all(k) for k in keys), (
        f"{name}: empty key"
    )

    assert len(set(keys)) == count, (
        f"{name}: duplicate key"
    )

    tables[name] = rows

    print(f"PASS {name}: {count} rows")



# ==========================================
# 3. FOREIGN KEY VALIDATION FUNCTION
# ==========================================

def check_fk(child, col, parent, key, optional=False):

    valid = {
        r[key]
        for r in tables[parent]
    }
    assert all(
        r[col] in valid
        or (optional and r[col] == "")
        for r in tables[child]
    ), f"{child}.{col}: invalid reference"



# ==========================================
# 4. VALIDATE FOREIGN KEY RELATIONSHIPS
# ==========================================

for child, col, parent, key, optional in [

    ("sessions", "customer_id",
     "customers", "customer_id", False),

    ("sessions", "campaign_id",
     "campaigns", "campaign_id", True),

    ("orders", "customer_id",
     "customers", "customer_id", False),

    ("orders", "session_id",
     "sessions", "session_id", False),

    ("order_items", "order_id",
     "orders", "order_id", False),

    ("order_items", "product_id",
     "products", "product_id", False),

    ("web_events", "session_id",
     "sessions", "session_id", False),

    ("web_events", "product_id",
     "products", "product_id", True),

    ("web_events", "order_id",
     "orders", "order_id", True),
     ("ad_daily", "campaign_id",
      "campaigns", "campaign_id", False),

     ("refunds", "order_id",
      "orders", "order_id", False)

]:

    check_fk(child, col, parent, key, optional)

print("PASS foreign keys")



# ==========================================
# 5. FINANCIAL RECONCILIATION
# ==========================================

orders = {
    r["order_id"]: r
    for r in tables["orders"]
}

line_totals = defaultdict(int)

gross = 0
discounts = 0

for r in tables["order_items"]:

    amount = (
        int(r["quantity"])
        * int(r["unit_price_cents"])
    )

    discount = int(r["discount_cents"])

    assert 0 <= discount <= amount

    gross += amount
    discounts += discount
    line_totals[r["order_id"]] += amount - discount

assert all(
    line_totals[k] == int(v["total_cents"])
    for k, v in orders.items()
)



# ==========================================
# 6. REFUND VALIDATION
# ==========================================

refund_totals = defaultdict(int)

for r in tables["refunds"]:

    amount = int(r["refund_cents"])

    assert amount >= 0

    refund_totals[r["order_id"]] += amount

assert all(
    v <= int(orders[k]["total_cents"])
    for k, v in refund_totals.items()
)



# ==========================================
# 7. PURCHASE EVENT VALIDATION
# ==========================================

purchases = [
    r for r in tables["web_events"]
    if r["event_type"] == "purchase"
]

assert Counter(
    r["order_id"] for r in purchases
) == Counter(orders.keys())
assert all(
    r["session_id"]
    == orders[r["order_id"]]["session_id"]
    for r in purchases
)

refunds = sum(refund_totals.values())

print("PASS financial and purchase validation")



# ==========================================
# 8. BUSINESS METRICS
# ==========================================

print(
    f"Total source records: "
    f"{sum(map(len, tables.values())):,}"
)

print(f"Gross sales: ${gross / 100:,.2f}")

print(f"Discounts: ${discounts / 100:,.2f}")

print(f"Refunds: ${refunds / 100:,.2f}")

print(f"Net sales: ${(gross - discounts - refunds) / 100:,.2f}")
conversion_rate = 100 * len({r['session_id'] for r in purchases}) / len(tables['sessions'])
print(f"Conversion rate: {conversion_rate:.2f}%")
print("ALL VALIDATIONS PASSED")
