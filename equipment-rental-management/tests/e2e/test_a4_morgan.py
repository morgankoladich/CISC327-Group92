import re
from uuid import uuid4

from playwright.sync_api import Locator, Page, expect


BASE_URL = "http://127.0.0.1:5000"


def row_with_cell(page: Page, value: str) -> Locator:
    return page.get_by_role("row").filter(
        has=page.get_by_role("cell", name=value, exact=True)
    )


def add_equipment(page: Page, name: str) -> str:
    page.goto(f"{BASE_URL}/ui/equipment")
    page.get_by_label("Name", exact=True).fill(name)
    page.get_by_label("Category", exact=True).fill("Camping")
    page.get_by_label("Total Units", exact=True).fill("1")
    page.get_by_role("button", name="Add Equipment", exact=True).click()

    row = row_with_cell(page, name)
    expect(row).to_be_visible()
    return row.get_by_role("cell").nth(0).inner_text()


def add_renter(page: Page, tag: str) -> str:
    name = f"Test Renter {tag}"
    page.goto(f"{BASE_URL}/ui/renters")
    page.get_by_label("Name", exact=True).fill(name)
    page.get_by_label("Email", exact=True).fill(f"renter-{tag}@example.com")
    page.get_by_role("button", name="Add Renter", exact=True).click()

    row = row_with_cell(page, name)
    expect(row).to_be_visible()
    return row.get_by_role("cell").nth(0).inner_text()


def check_out(page: Page, equipment_id: str, renter_id: str) -> None:
    page.get_by_label("Equipment ID", exact=True).fill(equipment_id)
    renter_input = page.get_by_label("Renter ID", exact=True)
    renter_input.fill(renter_id)
    page.get_by_role("button", name="Check Out", exact=True).click()

    # The checkout form is cleared when the redirect completes.
    expect(renter_input).to_have_value("")


def rental_rows_for_equipment(page: Page, equipment_id: str) -> Locator:
    equipment_cell = page.get_by_role("cell", name=equipment_id, exact=True)
    return page.get_by_role("row").filter(
        has=equipment_cell.and_(page.locator("td:nth-child(2)"))
    )


def expect_available_units(page: Page, name: str, units: str) -> None:
    page.goto(f"{BASE_URL}/ui/equipment")
    available_cell = row_with_cell(page, name).get_by_role("cell").nth(4)
    expect(available_cell).to_have_text(units)


def test_return_records_date_and_restores_available_stock(page: Page) -> None:
    tag = uuid4().hex[:8]
    name = f"Return Test Tent {tag}"
    equipment_id = add_equipment(page, name)
    renter_id = add_renter(page, tag)

    page.goto(f"{BASE_URL}/ui/rentals")
    check_out(page, equipment_id, renter_id)
    row = rental_rows_for_equipment(page, equipment_id)
    expect(row).to_have_count(1)
    return_date = row.get_by_role("cell").nth(5)
    expect(return_date).to_have_text("-")
    expect_available_units(page, name, "0")

    page.goto(f"{BASE_URL}/ui/rentals")
    return_button = row.get_by_role("button", name="Return", exact=True)
    return_button.click()

    expect(return_date).to_have_text(re.compile(r"^\d{4}-\d{2}-\d{2}$"))
    expect(return_button).to_have_count(0)
    expect_available_units(page, name, "1")


def test_checkout_is_rejected_when_all_units_are_rented(page: Page) -> None:
    tag = uuid4().hex[:8]
    name = f"Out of Stock Test Tent {tag}"
    equipment_id = add_equipment(page, name)
    first_renter_id = add_renter(page, f"{tag}-first")
    second_renter_id = add_renter(page, f"{tag}-second")

    page.goto(f"{BASE_URL}/ui/rentals")
    check_out(page, equipment_id, first_renter_id)
    rows = rental_rows_for_equipment(page, equipment_id)
    expect(rows).to_have_count(1)
    expect(rows.get_by_role("cell").nth(2)).to_have_text(first_renter_id)
    expect_available_units(page, name, "0")

    page.goto(f"{BASE_URL}/ui/rentals")
    check_out(page, equipment_id, second_renter_id)

    expect(rows).to_have_count(1)
    expect(rows.get_by_role("cell").nth(2)).to_have_text(first_renter_id)
    expect_available_units(page, name, "0")