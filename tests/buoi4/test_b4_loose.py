"""Buoi 4 - B4.4 reference solution: the 7 assertions after tightening.

Before (main branch): every test was green on PROD *and* on BUGGY, so the suite missed real defects.
After: green on PROD; red on BUGGY for 6 of them, one real defect each (toast text, cart line price,
empty-search message, login field errors, header label, search API). Test f stays green on BUGGY:
BUGGY's pagination works (only its data-test differs), so there is no defect to catch there.

Run on BUGGY:
  BASE_URL=https://with-bugs.practicesoftwaretesting.com API_URL=https://api-with-bugs.practicesoftwaretesting.com ROUTE_PREFIX=/# pytest tests/buoi4 -v
"""
import re

import pytest
from playwright.sync_api import expect

from pages.home_page import HomePage
from pages.login_page import LoginPage


@pytest.mark.regression
@pytest.mark.ui
def test_b4_a_add_to_cart_shows_a_toast(page):
    """Goal: user gets feedback after add-to-cart. Precondition: none. Expected: a toast appears."""
    product = HomePage(page).open().open_product("Combination Pliers").add_to_cart()
    expect(product.toast.first).to_have_text("Product added to shopping cart.")


@pytest.mark.regression
@pytest.mark.ui
def test_b4_b_cart_has_a_total(page):
    """Goal: cart shows prices. Precondition: one product, quantity 2. Expected: a positive total."""
    product = HomePage(page).open().open_product("Combination Pliers")
    unit = product.price()
    cart = product.add_to_cart(quantity=2).go_to_cart()
    expect(cart.product_titles.first).to_have_text("Combination Pliers")
    assert cart.line_totals() == [pytest.approx(unit * 2)], f"unit {unit}, lines {cart.line_totals()}"


@pytest.mark.regression
@pytest.mark.ui
def test_b4_c_search_without_results_counts_zero(page):
    """Goal: empty search state. Precondition: none. Expected: result counter says 0."""
    home = HomePage(page).open().search("zzz-no-such-tool")
    expect(home.no_results).to_have_text("There are no products found.")


@pytest.mark.regression
@pytest.mark.ui
def test_b4_d_login_empty_form_stays_on_login(page):
    """Goal: validation of the login form. Precondition: none. Expected: user stays on the login page."""
    login = LoginPage(page).open()
    login.submit_button.click()
    expect(page).to_have_url(re.compile(r"/auth/login$"))
    expect(login.email_error).to_have_text("Email is required")
    expect(login.password_error).to_have_text("Password is required")


@pytest.mark.regression
@pytest.mark.ui
def test_b4_e_header_has_contact_and_search(page):
    """Goal: header controls exist. Precondition: none. Expected: Contact link and Search button visible."""
    home = HomePage(page).open()
    expect(home.nav_contact).to_have_text("Contact")
    expect(home.search_button).to_have_text("Search")


@pytest.mark.regression
@pytest.mark.ui
def test_b4_f_home_lists_products(page, api):
    """Goal: the whole catalogue is browsable. Precondition: the API reports more than one page.
    Expected: the next-page control opens a page with other products.
    Trap on purpose: this test stays GREEN on BUGGY. BUGGY's pagination works; its button only lacks
    data-test, which the page object handles. Red on BUGGY counts only when the system is wrong."""
    meta = api.get("/products", params={"page": 1}).json()
    assert meta["total"] > meta["per_page"], "precondition: catalogue fits on one page"
    home = HomePage(page).open()
    expect(home.product_names.first).to_be_visible()
    first_page = home.product_names.all_inner_texts()
    home.go_to_next_page()
    expect(home.product_names.first).not_to_have_text(first_page[0])


@pytest.mark.regression
@pytest.mark.api
def test_b4_g_search_api_finds_wrench(api):
    """Goal: search endpoint answers. Precondition: none. Expected: results for 'wrench'."""
    names = [p["name"] for p in api.get("/products/search", params={"q": "wrench"}).json()["data"]]
    assert names and all("wrench" in n.lower() for n in names), names
