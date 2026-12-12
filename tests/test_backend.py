"""Tests for backend modules."""
import pytest
from src.backend.data import (
    generate_events, generate_customers, generate_ticket_sales,
    generate_season_tickets, generate_promotions, generate_resales,
    generate_all,
)


class TestDataGenerators:
    def test_generate_events(self):
        events = generate_events(10)
        assert len(events) == 10
        assert all("event_name" in e for e in events)
        assert all("status" in e for e in events)

    def test_generate_customers(self):
        customers = generate_customers(20)
        assert len(customers) == 20
        assert all("email" in c for c in customers)
        assert all("lifetime_value" in c for c in customers)

    def test_generate_ticket_sales(self):
        events = generate_events(5)
        customers = generate_customers(10)
        sales = generate_ticket_sales(events, customers, 25)
        assert len(sales) == 25
        assert all("channel" in s for s in sales)

    def test_generate_season_tickets(self):
        events = generate_events(5)
        customers = generate_customers(10)
        st = generate_season_tickets(customers, events, 15)
        assert len(st) == 15
        assert all("renewal_status" in s for s in st)

    def test_generate_promotions(self):
        promos = generate_promotions()
        assert len(promos) == 10
        assert all("promo_type" in p for p in promos)

    def test_generate_resales(self):
        events = generate_events(5)
        customers = generate_customers(10)
        sales = generate_ticket_sales(events, customers, 20)
        resales = generate_resales(sales, 15)
        assert len(resales) == 15
        assert all("resale_platform" in r for r in resales)

    def test_generate_all(self):
        data = generate_all()
        for key in ["events", "venues", "customers", "ticket_sales",
                    "season_tickets", "promotions", "resales"]:
            assert key in data
            assert len(data[key]) > 0
