import subprocess
import sys
import time
import pytest
from playwright.sync_api import Page, expect


BASE_URL = "http://localhost:9200"


@pytest.fixture(scope="session", autouse=True)
def flask_server():
    proc = subprocess.Popen(
        [sys.executable, "paint_calculator/run.py"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    time.sleep(1.5)
    yield proc
    proc.terminate()
    proc.wait()



def fill_dimensions(page, rooms):
    for i, (length, width, height) in enumerate(rooms):
        page.fill(f'input[name="length-{i}"]', str(length))
        page.fill(f'input[name="width-{i}"]', str(width))
        page.fill(f'input[name="height-{i}"]', str(height))



class TestHomePage:
    def test_home_page_loads(self, page: Page):
        page.goto(BASE_URL)
        expect(page).to_have_title("Home")

    def test_home_page_heading(self, page: Page):
        page.goto(BASE_URL)
        expect(page.locator("h1")).to_contain_text("Calculating Paint Required")

    def test_home_page_has_rooms_input(self, page: Page):
        page.goto(BASE_URL)
        expect(page.locator('input[name="rooms"]')).to_be_visible()

    def test_home_page_footer_coverage_note(self, page: Page):
        page.goto(BASE_URL)
        expect(page.locator("footer")).to_contain_text("400ft")

    def test_home_page_footer_formula(self, page: Page):
        page.goto(BASE_URL)
        expect(page.locator("footer")).to_contain_text("((Length * 2) + (Width * 2)) * Height")



class TestDimensionsNavigation:
    def test_entering_one_room_navigates_to_dimensions(self, page: Page):
        page.goto(BASE_URL)
        page.fill('input[name="rooms"]', "1")
        page.click('input[type="submit"]')
        expect(page).to_have_url(f"{BASE_URL}/dimensions?rooms=1")
        expect(page).to_have_title("Dimension Calculation")

    def test_entering_three_rooms_shows_three_rows(self, page: Page):
        page.goto(BASE_URL)
        page.fill('input[name="rooms"]', "3")
        page.click('input[type="submit"]')
        assert len(page.locator('input[name^="length-"]').all()) == 3
        assert len(page.locator('input[name^="width-"]').all()) == 3
        assert len(page.locator('input[name^="height-"]').all()) == 3

    def test_dimensions_table_has_correct_headers(self, page: Page):
        page.goto(f"{BASE_URL}/dimensions?rooms=1")
        headers = page.locator("table th").all_text_contents()
        assert "Room Number" in headers
        assert "Length" in headers
        assert "Width" in headers
        assert "Height" in headers



class TestResultsPage:
    def test_results_page_loads_after_submit(self, page: Page):
        page.goto(f"{BASE_URL}/dimensions?rooms=1")
        fill_dimensions(page, [(10, 10, 8)])
        page.click('input[type="submit"]')
        expect(page).to_have_url(f"{BASE_URL}/results")
        expect(page).to_have_title("Results!")

    def test_results_page_has_view_results_button(self, page: Page):
        page.goto(f"{BASE_URL}/dimensions?rooms=1")
        fill_dimensions(page, [(10, 10, 8)])
        page.click('input[type="submit"]')
        expect(page.locator("button", has_text="View Results")).to_be_visible()

    def test_results_page_embeds_dimension_data(self, page: Page):
        page.goto(f"{BASE_URL}/dimensions?rooms=1")
        fill_dimensions(page, [(12, 10, 9)])
        page.click('input[type="submit"]')
        hidden_var = page.locator("#dimensions")
        expect(hidden_var).to_be_attached()
        stored = hidden_var.text_content()
        assert "room-1" in stored
        assert "12" in stored



class TestResultsModal:
    def _navigate_to_results(self, page, rooms):
        page.goto(f"{BASE_URL}/dimensions?rooms={len(rooms)}")
        fill_dimensions(page, rooms)
        page.click('input[type="submit"]')

    def test_modal_opens_on_button_click(self, page: Page):
        self._navigate_to_results(page, [(10, 10, 8)])
        page.click("button:has-text('View Results')")
        expect(page.locator("#resultsModal")).to_be_visible()

    def test_modal_shows_correct_values_single_room(self, page: Page):
        # 10x10x8 => wall area 320, ceil(320/400) = 1 gallon
        self._navigate_to_results(page, [(10, 10, 8)])
        page.click("button:has-text('View Results')")
        page.wait_for_selector("#room-1 td.room-feet:not(:empty)", timeout=10000)
        assert page.locator("#room-1 td.room-number").text_content() == "1"
        assert page.locator("#room-1 td.room-feet").text_content() == "320"
        assert page.locator("#room-1 td.room-total-gallons").text_content() == "1"
        assert "Total Gallons Required: 1" in page.locator("#sumGallons").text_content()

    def test_modal_two_rooms_correct_totals(self, page: Page):
        # room 1: 10x10x8 = 320ft = 1 gal, room 2: 20x15x10 = 700ft = 2 gal => 3 total
        self._navigate_to_results(page, [(10, 10, 8), (20, 15, 10)])
        page.click("button:has-text('View Results')")
        page.wait_for_selector("#sumGallons:not(:empty)", timeout=10000)
        assert "Total Gallons Required: 3" in page.locator("#sumGallons").text_content()

    def test_modal_large_room_multiple_gallons(self, page: Page):
        self._navigate_to_results(page, [(50, 30, 12)])
        page.click("button:has-text('View Results')")
        page.wait_for_selector("#room-1 td.room-feet:not(:empty)", timeout=10000)
        assert page.locator("#room-1 td.room-feet").text_content() == "1920"
        assert page.locator("#room-1 td.room-total-gallons").text_content() == "5"

    def test_modal_close_button_works(self, page: Page):
        self._navigate_to_results(page, [(10, 10, 8)])
        page.click("button:has-text('View Results')")
        expect(page.locator("#resultsModal")).to_be_visible()
        page.click(".modal-footer button:has-text('Close')")
        expect(page.locator("#resultsModal")).not_to_be_visible()
