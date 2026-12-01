"""
test_admin_modules.py
Test cases for the admin back-office modules (FR-009, FR-038 to FR-054).

Each page is checked twice: it must redirect to login when nobody is
logged in, and it must open for a logged-in admin.
"""

import time
from urllib.parse import urlparse

import pytest

ADMIN_PAGES = [
    ("TC-AM-01", "inventory.php", "inventory"),
    ("TC-AM-02", "suppliers.php", "supplier"),
    ("TC-AM-03", "purchase_orders.php", "purchase"),
    ("TC-AM-04", "employees.php", "employee"),
    ("TC-AM-05", "financials.php", "financ"),
    ("TC-AM-06", "staff_management.php", "staff"),
    ("TC-AM-07", "customer_management.php", "customer"),
    ("TC-AM-08", "system_logs.php", "log"),
    ("TC-AM-09", "admin_payments.php", "payment"),
]

IDS = [p[0] for p in ADMIN_PAGES]


def page_name(driver):
    return urlparse(driver.current_url).path.rsplit("/", 1)[-1]


class TestAdminModulesProtected:
    """Without login every admin module redirects to login."""

    @pytest.mark.parametrize("tc_id,page,keyword", ADMIN_PAGES, ids=IDS)
    def test_requires_login(self, driver, navigate, tc_id, page, keyword):
        navigate(page)
        time.sleep(2)

        assert page_name(driver) != page and "login" in driver.current_url.lower(), \
            f"{tc_id}: {page} should redirect to login, got {driver.current_url}"


class TestAdminModulesLoad:
    """A logged-in admin can open every admin module."""

    @pytest.mark.parametrize("tc_id,page,keyword", ADMIN_PAGES, ids=IDS)
    def test_loads_for_admin(self, admin_login, navigate, tc_id, page, keyword):
        navigate(page)
        time.sleep(2)

        assert page_name(admin_login) == page, \
            f"{tc_id}: admin should stay on {page}, got {admin_login.current_url}"
        source = admin_login.page_source.lower()
        assert keyword in source, f"{tc_id}: {page} should show '{keyword}' content"
        assert "fatal error" not in source, f"{tc_id}: {page} shows a PHP error"
