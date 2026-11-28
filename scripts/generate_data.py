import csv
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

# ==========================================
# 1. CONFIGURATION
# ==========================================

rng = random.Random(42)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "source"

OUT.mkdir(parents=True, exist_ok=True)

START = datetime(2025, 1, 1, tzinfo=timezone.utc)



# ==========================================
# 2. CUSTOMER MASTER
# ==========================================

customers = [
    dict(
        customer_id=f"C{i:04d}",
        customer_name=f"Customer {i}",
        country="US",
        signup_date=(
            START - timedelta(days=i)
        ).date().isoformat()
    )
    for i in range(1, 201)
]



# ==========================================
# 3. PRODUCT MASTER
# ==========================================

products = [
    dict(
        product_id=f"P{i:03d}",
        product_name=name,
        category=category,
        price_cents=price,
        currency="USD"
    )
    for i, (name, category, price) in enumerate([
        ("Headphones", "Electronics", 4999),
        ("Keyboard", "Electronics", 3999),
        ("Mouse", "Electronics", 2499),
        ("T-shirt", "Clothing", 1999),
        ("Jeans", "Clothing", 4599),
        ("Jacket", "Clothing", 6999),
        ("Blender", "Home", 5999),
        ("Kettle", "Home", 3499),
        ("Lamp", "Home", 2999),
        ("Shampoo", "Beauty", 1299),
        ("Face cream", "Beauty", 1899),
        ("Perfume", "Beauty", 5499)
    ], 1)
]



# ==========================================
# 4. MARKETING CAMPAIGNS
# ==========================================

campaigns = [
    dict(
        campaign_id=f"M{i:02d}",
        platform=p,
        channel=c,
        campaign_name=n
    )
    for i, (p, c, n) in enumerate([
        ("Google Ads", "paid_search", "Search - Brand"),
        ("Meta Ads", "paid_social", "Social - Prospecting"),
        ("Email", "email", "Newsletter"),
        ("Google Ads", "paid_search", "Shopping")
    ], 1)
]



# ==========================================
# 5. INITIALIZE DATA COLLECTIONS
# ==========================================

sessions = []
events = []
orders = []
items = []
ads = []
refunds = []

steps = [
    "page_view",
    "view_item",
    "add_to_cart",
    "checkout",
    "purchase"
]



# ==========================================
# 6. GENERATE 90 DAYS OF TRANSACTIONS
# ==========================================

for day in range(90):

    date = START + timedelta(days=day)

    # Daily marketing performance

    for c in campaigns:

        impressions = rng.randint(1000, 8000)
        clicks = rng.randint(50, 300)

        ads.append(dict(
            ad_date=date.date().isoformat(),
            campaign_id=c["campaign_id"],
            impressions=impressions,
            clicks=clicks,
            spend_cents=clicks * rng.randint(20, 150),
            currency="USD"
        ))


    # Generate 30 sessions per day

    for slot in range(30):

        ts = date + timedelta(
            hours=9,
            minutes=20 * slot
        )

        customer = rng.choice(customers)["customer_id"]

        source = rng.choice(
            campaigns + [
                dict(campaign_id="", channel="organic"),
                dict(campaign_id="", channel="direct")
            ]
        )

        sid = f"S{len(sessions) + 1:06d}"

        sessions.append(dict(
            session_id=sid,
            customer_id=customer,
            session_start=ts.isoformat(),
            channel=source["channel"],
            campaign_id=source["campaign_id"]
        ))

        selected = rng.sample(products, 2)

        # Every third session converts

        converts = slot % 3 == 0

        oid = (
            f"O{len(orders) + 1:06d}"
            if converts else ""
        )

        n = (
            5 if converts
            else (
                2 + ((day + slot // 3) % 3)
                if slot % 3 == 1
                else 2
            )
        )

        # Generate clickstream events

        for k, step in enumerate(steps[:n]):

            events.append(dict(
                event_id=f"E{len(events) + 1:07d}",
                session_id=sid,
                event_ts=(
                    ts + timedelta(minutes=k)
                ).isoformat(),
                event_type=step,
                product_id=(
                    selected[0]["product_id"]
                    if step in steps[1:3]
                    else ""
                ),
                order_id=oid if step == "purchase" else ""
            ))

        if not converts:
            continue

        # Generate order items

        total = 0

        for p in selected:
            qty = rng.randint(1, 3)

            gross = qty * p["price_cents"]

            discount = (
                gross * rng.choice([0, 5, 10]) // 100
            )

            total += gross - discount

            items.append(dict(
                order_item_id=f"I{len(items) + 1:07d}",
                order_id=oid,
                product_id=p["product_id"],
                quantity=qty,
                unit_price_cents=p["price_cents"],
                discount_cents=discount
            ))


        # Generate order header

        orders.append(dict(
            order_id=oid,
            customer_id=customer,
            session_id=sid,
            order_ts=(
                ts + timedelta(minutes=4)
            ).isoformat(),
            status="paid",
            total_cents=total,
            currency="USD"
        ))



# ==========================================
# 7. GENERATE REFUNDS
# ==========================================

for order in rng.sample(orders[:830], 90):

    ts = (
        datetime.fromisoformat(order["order_ts"])
        + timedelta(days=rng.randint(1, 7))
    )

    refunds.append(dict(
        refund_id=f"R{len(refunds) + 1:04d}",
        order_id=order["order_id"],
        refund_ts=ts.isoformat(),
        refund_cents=order["total_cents"] // 2,
        currency="USD"
    ))



# ==========================================
# 8. WRITE DATASETS TO CSV
# ==========================================

datasets = [
    ("customers", customers),
    ("products", products),
    ("campaigns", campaigns),
    ("sessions", sessions),
    ("web_events", events),
    ("orders", orders),
    ("order_items", items),
    ("ad_daily", ads),
    ("refunds", refunds)
]

for name, rows in datasets:

    with (OUT / f"{name}.csv").open(
        "w",
        newline="",
        encoding="utf-8"
    ) as f:

        writer = csv.DictWriter(
            f,
            fieldnames=list(rows[0])
        )
        writer.writeheader()
        writer.writerows(rows)

    print(f"{name}.csv: {len(rows)} rows")

print("Data generation complete.")
