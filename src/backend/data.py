"""Synthetic data generators for benchmarking and demo."""
from __future__ import annotations

import random
from datetime import date, timedelta
from typing import Any

random.seed(42)


def generate_events(n: int = 50) -> list[dict[str, Any]]:
    sports = ["Football", "Basketball", "Baseball", "Hockey", "Soccer"]
    teams = [
        ("Eagles", "Hawks"), ("Lions", "Bears"), ("Wolves", "Foxes"),
        ("Tigers", "Panthers"), ("Sharks", "Eels"), ("Bulls", "Bears"),
        ("Giants", "Warriors"), ("Knights", "Dragons"),
    ]
    venues = [
        (1, "Metro Stadium", "New York", "NY", 80000),
        (2, "Arena Central", "Chicago", "IL", 25000),
        (3, "Sports Park", "Los Angeles", "CA", 60000),
        (4, "Field House", "Dallas", "TX", 40000),
        (5, "Ice Dome", "Denver", "CO", 18000),
    ]
    events = []
    base = date(2025, 4, 1)
    for i in range(n):
        sport = random.choice(sports)
        home, away = random.choice(teams)
        vid = random.randint(1, len(venues))
        ev_date = base + timedelta(days=random.randint(0, 365))
        status = "cancelled" if random.random() < 0.05 else (
            "completed" if ev_date < date.today() else "scheduled"
        )
        events.append({
            "event_id": i + 1,
            "event_name": f"{home} vs {away}",
            "sport_type": sport,
            "home_team": home,
            "away_team": away,
            "venue_id": vid,
            "event_date": ev_date.isoformat(),
            "event_time": f"{random.randint(12,21)}:00",
            "status": status,
            "avg_price": round(random.uniform(25, 300), 2),
            "total_seats": next(v[3] for v in venues if v[0] == vid),
        })
    return events


def generate_customers(n: int = 200) -> list[dict[str, Any]]:
    fnames = ["Alex", "Jordan", "Taylor", "Morgan", "Casey", "Riley", "Quinn", "Avery",
              "Cameron", "Dakota", "Reese", "Skyler", "Drew", "Finley", "Harper",
              "Hayden", "Jamie", "Kendall", "Logan", "Parker", "Sage", "River"]
    lnames = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
              "Rodriguez", "Martinez", "Anderson", "Taylor", "Thomas", "Moore", "Jackson"]
    domains = ["mail.com", "email.net", "inbox.org", "webmail.com"]
    customers = []
    for i in range(n):
        fn = random.choice(fnames)
        ln = random.choice(lnames)
        customers.append({
            "customer_id": i + 1,
            "email": f"{fn.lower()}.{ln.lower()}@{random.choice(domains)}",
            "phone": f"({random.randint(200,999)}) {random.randint(200,999)}-{random.randint(1000,9999)}",
            "first_name": fn,
            "last_name": ln,
            "zip_code": f"{random.randint(10000,99950)}",
            "fan_since": random.randint(2015, 2025),
            "lifetime_value": round(random.uniform(50, 15000), 2),
            "engagement_score": random.randint(1, 100),
        })
    return customers


def generate_ticket_sales(events: list[dict], customers: list[dict], n: int = 1000) -> list[dict[str, Any]]:
    channels = ["web", "mobile", "box_office"]
    sections = ["A", "B", "C", "D", "E", "F", "101", "102", "VIP", "GA"]
    rows = ["A", "B", "C", "D", "1", "2", "3", "4", "5"]
    sales = []
    evt_ids = [e["event_id"] for e in events if e["status"] != "cancelled"]
    for i in range(n):
        ev = random.choice(events)
        sales.append({
            "sale_id": i + 1,
            "event_id": random.choice(evt_ids),
            "customer_id": random.randint(1, len(customers)),
            "seat_section": random.choice(sections),
            "seat_row": random.choice(rows),
            "seat_number": random.randint(1, 30),
            "ticket_price": round(random.uniform(20, 400), 2),
            "fee": round(random.uniform(3, 25), 2),
            "purchase_date": (
                date.fromisoformat(ev["event_date"]) - timedelta(days=random.randint(1, 90))
            ).isoformat(),
            "channel": random.choice(channels),
            "payment_method": random.choice(["credit_card", "debit_card", "paypal", "cash", "apple_pay"]),
        })
    return sales


def generate_season_tickets(customers: list[dict], events: list[dict], n: int = 150) -> list[dict[str, Any]]:
    packages = ["full", "partial", "premium"]
    statuses = ["active", "active", "active", "expired", "pending"]
    st = []
    evt_ids = [e["event_id"] for e in events if e["status"] != "cancelled"]
    for i in range(n):
        ev = random.choice(events)
        st.append({
            "season_ticket_id": i + 1,
            "customer_id": random.randint(1, len(customers)),
            "event_id": random.choice(evt_ids),
            "package_type": random.choice(packages),
            "renewal_status": random.choice(statuses),
            "renewal_date": (date.today() + timedelta(days=random.randint(-30, 180))).isoformat(),
            "total_value": round(random.uniform(200, 5000), 2),
        })
    return st


def generate_promotions(n: int = 20) -> list[dict[str, Any]]:
    promos = [
        ("Early Bird", "discount", 20), ("Group Pack", "bundle", 15),
        ("Weekend Pass", "bundle", 10), ("Student Deal", "discount", 25),
        ("Military Appreciation", "discount", 30), ("Family 4-Pack", "bundle", 12),
        ("Last Minute", "discount", 15), ("Loyalty Reward", "discount", 10),
        ("Multi-Game", "bundle", 18), ("Holiday Special", "discount", 22),
    ]
    base = date(2025, 1, 1)
    data = []
    for i, (name, ptype, pct) in enumerate(promos):
        sd = base + timedelta(days=random.randint(0, 120))
        data.append({
            "promo_id": i + 1,
            "promo_name": name,
            "promo_type": ptype,
            "discount_pct": float(pct),
            "start_date": sd.isoformat(),
            "end_date": (sd + timedelta(days=random.randint(7, 60))).isoformat(),
            "redemption_count": random.randint(10, 2000),
            "budget": round(random.uniform(5000, 100000), 2),
        })
    return data


def generate_resales(sales: list[dict], n: int = 200) -> list[dict[str, Any]]:
    platforms = ["TicketSwap", "StubHub", "SeatGeek", "VividSeats"]
    data = []
    for i in range(n):
        s = random.choice(sales)
        orig = s["ticket_price"]
        markup = random.uniform(0.7, 1.8)
        data.append({
            "resale_id": i + 1,
            "sale_id": s["sale_id"],
            "original_price": orig,
            "resale_price": round(orig * markup, 2),
            "resale_platform": random.choice(platforms),
            "days_before_event": random.randint(1, 60),
            "status": random.choice(["listed", "sold", "withdrawn"]),
        })
    return data


def generate_all() -> dict[str, list[dict]]:
    events = generate_events()
    customers = generate_customers()
    sales = generate_ticket_sales(events, customers)
    return {
        "events": events,
        "venues": [
            (1, "Metro Stadium", "New York", "NY", 80000),
            (2, "Arena Central", "Chicago", "IL", 25000),
            (3, "Sports Park", "Los Angeles", "CA", 60000),
            (4, "Field House", "Dallas", "TX", 40000),
            (5, "Ice Dome", "Denver", "CO", 18000),
        ],
        "customers": customers,
        "ticket_sales": sales,
        "season_tickets": generate_season_tickets(customers, events),
        "promotions": generate_promotions(),
        "resales": generate_resales(sales),
    }
