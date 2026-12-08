from uuid import uuid4

from playwright.sync_api import Page, expect


BASE_URL = "http://127.0.0.1:5000"


def test_create_renter_success(page: Page):
    """Verify that a valid renter can be added through the web interface."""

    unique_id = uuid4().hex[:8]
    name = f"Test Renter {unique_id}"
    email = f"renter_{unique_id}@example.com"

    # Open the renters page.
    page.goto(f"{BASE_URL}/ui/renters")
    expect(page.get_by_role("heading", name="Renters", exact=True)).to_be_visible()

    # Enter valid renter information.
    page.get_by_label("Name", exact=True).fill(name)
    page.get_by_label("Email", exact=True).fill(email)

    # Submit the form.
    page.get_by_role("button", name="Add Renter", exact=True).click()

    # Verify that the new renter appears in the table.
    renter_row = page.get_by_role("row").filter(has_text=email)

    expect(renter_row).to_have_count(1)
    expect(renter_row.get_by_text(name, exact=True)).to_be_visible()
    expect(renter_row.get_by_text(email, exact=True)).to_be_visible()


def test_create_renter_invalid_email(page: Page):
    """Verify that an invalid email prevents renter registration."""

    unique_id = uuid4().hex[:8]
    name = f"Invalid Renter {unique_id}"
    invalid_email = f"invalid-email-{unique_id}"

    # Open the renters page.
    page.goto(f"{BASE_URL}/ui/renters")

    # Record the number of existing table rows.
    rows = page.get_by_role("row")
    initial_row_count = rows.count()

    # Enter a name and an invalid email address.
    page.get_by_label("Name", exact=True).fill(name)
    email_input = page.get_by_label("Email", exact=True)
    email_input.fill(invalid_email)

    # Attempt to submit the form.
    page.get_by_role("button", name="Add Renter", exact=True).click()

    # Verify that browser validation rejects the email.
    assert email_input.evaluate(
        "(element) => element.validity.typeMismatch"
    )

    assert email_input.evaluate(
        "(element) => element.validationMessage"
    ) != ""

    # Verify that the form was not successfully submitted.
    expect(email_input).to_have_value(invalid_email)
    expect(rows).to_have_count(initial_row_count)

    # Reload and confirm that no invalid renter was stored.
    page.reload()

    expect(
        page.get_by_role("row").filter(has_text=name)
    ).to_have_count(0)

    expect(rows).to_have_count(initial_row_count)
