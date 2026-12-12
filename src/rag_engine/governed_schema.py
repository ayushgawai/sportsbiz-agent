"""Governed ticketing/CRM schema definitions with PII tagging."""
from dataclasses import dataclass, field
from typing import Literal

PiiLevel = Literal["NONE", "INTERNAL", "PII"]


@dataclass(frozen=True)
class ColumnDef:
    """A column in a governed table."""
    name: str
    type: str
    pii: PiiLevel = "NONE"
    description: str = ""


@dataclass(frozen=True)
class TableDef:
    """A governed table definition."""
    name: str
    description: str
    columns: tuple[ColumnDef, ...]
    access_level: str = "standard"  # standard | restricted | admin


GOVERNED_SCHEMA: list[TableDef] = [
    TableDef(
        name="events",
        description="Upcoming and past sporting events. Reference dimension.",
        access_level="standard",
        columns=(
            ColumnDef("event_id", "INTEGER", "NONE", "Primary key"),
            ColumnDef("event_name", "VARCHAR(255)", "NONE", "Display name"),
            ColumnDef("sport_type", "VARCHAR(50)", "NONE", "Sport category"),
            ColumnDef("home_team", "VARCHAR(100)", "NONE", "Home team name"),
            ColumnDef("away_team", "VARCHAR(100)", "NONE", "Away team name"),
            ColumnDef("venue_id", "INTEGER", "NONE", "FK to venues"),
            ColumnDef("event_date", "DATE", "NONE", "Event date"),
            ColumnDef("event_time", "TIME", "NONE", "Scheduled start"),
            ColumnDef("status", "VARCHAR(20)", "NONE", "scheduled/completed/cancelled"),
            ColumnDef("avg_price", "DECIMAL(8,2)", "NONE", "Avg ticket price"),
            ColumnDef("total_seats", "INTEGER", "NONE", "Venue capacity"),
        ),
    ),
    TableDef(
        name="venues",
        description="Stadium and arena master data.",
        access_level="standard",
        columns=(
            ColumnDef("venue_id", "INTEGER", "NONE", "Primary key"),
            ColumnDef("venue_name", "VARCHAR(255)", "NONE", "Venue name"),
            ColumnDef("city", "VARCHAR(100)", "NONE", "City"),
            ColumnDef("state", "VARCHAR(50)", "NONE", "State"),
            ColumnDef("capacity", "INTEGER", "NONE", "Total capacity"),
            ColumnDef("section_count", "INTEGER", "NONE", "Number of sections"),
        ),
    ),
    TableDef(
        name="ticket_sales",
        description="Individual ticket transactions. Contains PII.",
        access_level="standard",
        columns=(
            ColumnDef("sale_id", "INTEGER", "NONE", "Primary key"),
            ColumnDef("event_id", "INTEGER", "NONE", "FK to events"),
            ColumnDef("customer_id", "INTEGER", "PII", "FK to customers"),
            ColumnDef("seat_section", "VARCHAR(20)", "NONE", "Section label"),
            ColumnDef("seat_row", "VARCHAR(5)", "NONE", "Row label"),
            ColumnDef("seat_number", "INTEGER", "NONE", "Seat number"),
            ColumnDef("ticket_price", "DECIMAL(8,2)", "NONE", "Price paid"),
            ColumnDef("fee", "DECIMAL(6,2)", "NONE", "Service fee"),
            ColumnDef("purchase_date", "DATE", "NONE", "Transaction date"),
            ColumnDef("channel", "VARCHAR(50)", "NONE", "web/mobile/box_office"),
            ColumnDef("payment_method", "VARCHAR(30)", "INTERNAL", "card/pp/cash"),
        ),
    ),
    TableDef(
        name="season_tickets",
        description="Season ticket holders. Contains PII.",
        access_level="restricted",
        columns=(
            ColumnDef("season_ticket_id", "INTEGER", "NONE", "Primary key"),
            ColumnDef("customer_id", "INTEGER", "PII", "FK to customers"),
            ColumnDef("event_id", "INTEGER", "NONE", "FK to events"),
            ColumnDef("package_type", "VARCHAR(30)", "NONE", "full/partial/premium"),
            ColumnDef("renewal_status", "VARCHAR(20)", "NONE", "active/expired/pending"),
            ColumnDef("renewal_date", "DATE", "INTERNAL", "Renewal target"),
            ColumnDef("total_value", "DECIMAL(10,2)", "NONE", "Package value"),
        ),
    ),
    TableDef(
        name="customers",
        description="CRM customer profiles. PII-protected.",
        access_level="restricted",
        columns=(
            ColumnDef("customer_id", "INTEGER", "NONE", "Primary key"),
            ColumnDef("email", "VARCHAR(255)", "PII", "Email address"),
            ColumnDef("phone", "VARCHAR(20)", "PII", "Phone number"),
            ColumnDef("first_name", "VARCHAR(100)", "PII", "First name"),
            ColumnDef("last_name", "VARCHAR(100)", "PII", "Last name"),
            ColumnDef("zip_code", "VARCHAR(10)", "PII", "Postal code"),
            ColumnDef("fan_since", "YEAR", "NONE", "Fan since year"),
            ColumnDef("lifetime_value", "DECIMAL(10,2)", "NONE", "Total spend"),
            ColumnDef("engagement_score", "INTEGER", "NONE", "1-100 engagement"),
        ),
    ),
    TableDef(
        name="promotions",
        description="Marketing campaigns and discounts.",
        access_level="standard",
        columns=(
            ColumnDef("promo_id", "INTEGER", "NONE", "Primary key"),
            ColumnDef("promo_name", "VARCHAR(255)", "NONE", "Campaign name"),
            ColumnDef("promo_type", "VARCHAR(30)", "NONE", "discount/bundle/early_access"),
            ColumnDef("discount_pct", "DECIMAL(5,2)", "NONE", "Discount percentage"),
            ColumnDef("start_date", "DATE", "NONE", "Campaign start"),
            ColumnDef("end_date", "DATE", "NONE", "Campaign end"),
            ColumnDef("redemption_count", "INTEGER", "NONE", "Times redeemed"),
            ColumnDef("budget", "DECIMAL(10,2)", "NONE", "Campaign budget"),
        ),
    ),
    TableDef(
        name="resales",
        description="Secondary market ticket listings and sales.",
        access_level="standard",
        columns=(
            ColumnDef("resale_id", "INTEGER", "NONE", "Primary key"),
            ColumnDef("sale_id", "INTEGER", "NONE", "FK to ticket_sales"),
            ColumnDef("original_price", "DECIMAL(8,2)", "NONE", "Original price"),
            ColumnDef("resale_price", "DECIMAL(8,2)", "NONE", "Resale price"),
            ColumnDef("resale_platform", "VARCHAR(50)", "NONE", "Platform name"),
            ColumnDef("days_before_event", "INTEGER", "NONE", "Days until event"),
            ColumnDef("status", "VARCHAR(20)", "NONE", "listed/sold/withdrawn"),
        ),
    ),
]


def get_schema_context(redact_pii: bool = True) -> str:
    """Build a human-readable schema description for injection into prompts."""
    lines = ["# Governed Ticketing Schema\n"]
    for table in GOVERNED_SCHEMA:
        lines.append(f"## {table.name}")
        lines.append(f"{table.description}")
        lines.append(f"Access: {table.access_level}\n")
        lines.append("| Column | Type | PII | Description |")
        lines.append("|--------|------|-----|-------------|")
        for col in table.columns:
            if redact_pii and col.pii in ("PII", "INTERNAL"):
                lines.append(f"| {col.name} | {col.type} | {col.pii} | {col.description} |")
            else:
                lines.append(f"| {col.name} | {col.type} | {col.pii} | {col.description} |")
        lines.append("")
    return "\n".join(lines)


def get_relationships() -> str:
    """Describe foreign-key relationships."""
    return """
Relationships:
- events.venue_id → venues.venue_id
- ticket_sales.event_id → events.event_id
- ticket_sales.customer_id → customers.customer_id
- season_tickets.customer_id → customers.customer_id
- season_tickets.event_id → events.event_id
- resales.sale_id → ticket_sales.sale_id
"""
