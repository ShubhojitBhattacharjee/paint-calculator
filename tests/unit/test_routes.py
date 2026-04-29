import json
import math


class TestIndexRoute:
    def test_index_returns_200(self, client):
        response = client.get("/")
        assert response.status_code == 200

    def test_index_contains_number_input(self, client):
        html = client.get("/").data.decode()
        assert 'input type="number"' in html
        assert 'name="rooms"' in html

    def test_index_form_posts_to_dimensions(self, client):
        html = client.get("/").data.decode()
        assert 'action="dimensions"' in html



class TestDimensionsRoute:
    def test_dimensions_returns_200(self, client):
        response = client.get("/dimensions?rooms=3")
        assert response.status_code == 200

    def test_dimensions_renders_correct_row_count(self, client):
        html = client.get("/dimensions?rooms=3").data.decode()
        assert html.count('name="length-') == 3

    def test_dimensions_single_room(self, client):
        html = client.get("/dimensions?rooms=1").data.decode()
        assert html.count('name="length-') == 1

    def test_dimensions_negative_rooms_sanitized(self, client):
        # sanitize_input converts -2 → 2; should render 2 rows
        html = client.get("/dimensions?rooms=-2").data.decode()
        assert html.count('name="length-') == 2

    def test_dimensions_has_width_and_height_inputs(self, client):
        html = client.get("/dimensions?rooms=2").data.decode()
        assert html.count('name="width-') == 2
        assert html.count('name="height-') == 2



class TestResultsRoute:
    def _post_results(self, client, rooms):
        form = {}
        for i, (l, w, h) in enumerate(rooms):
            form[f"length-{i}"] = str(l)
            form[f"width-{i}"] = str(w)
            form[f"height-{i}"] = str(h)
        return client.post("/results", data=form)

    def test_results_returns_200(self, client):
        response = self._post_results(client, [(10, 10, 8)])
        assert response.status_code == 200

    def test_results_page_contains_modal(self, client):
        html = self._post_results(client, [(10, 10, 8)]).data.decode()
        assert "resultsModal" in html
        assert "View Results" in html

    def test_results_page_embeds_stored_data(self, client):
        html = self._post_results(client, [(12, 10, 9)]).data.decode()
        assert "room-1" in html
        assert '"length": "12"' in html or "12" in html

    def test_results_two_rooms(self, client):
        html = self._post_results(client, [(10, 10, 8), (15, 12, 9)]).data.decode()
        assert "room-1" in html
        assert "room-2" in html



class TestCalculateAPI:
    def _post(self, client, payload):
        return client.post(
            "/api/v1/calculate",
            data=json.dumps(payload),
            content_type="application/json",
        )

    def test_single_room_calculation(self, client):
        # 10x10x8 => wall area 320, ceil(320/400) = 1 gallon
        payload = {"room-1": {"length": "10", "width": "10", "height": "8"}}
        response = self._post(client, payload)
        assert response.status_code == 200
        data = response.get_json()
        assert data["room-1"]["ft"] == 320
        assert data["room-1"]["gallons"] == 1
        assert data["room-1"]["room"] == "1"
        assert data["total_gallons"] == 1

    def test_multiple_rooms_total_gallons(self, client):
        payload = {
            "room-1": {"length": "10", "width": "10", "height": "8"},
            "room-2": {"length": "20", "width": "15", "height": "10"},
        }
        data = self._post(client, payload).get_json()
        expected_total = data["room-1"]["gallons"] + data["room-2"]["gallons"]
        assert data["total_gallons"] == expected_total

    def test_large_room_requires_multiple_gallons(self, client):
        payload = {"room-1": {"length": "50", "width": "30", "height": "12"}}
        data = self._post(client, payload).get_json()
        assert data["room-1"]["ft"] == 1920
        assert data["room-1"]["gallons"] == 5

    def test_surface_area_exactly_400_gives_1_gallon(self, client):
        payload = {"room-1": {"length": "10", "width": "10", "height": "10"}}
        data = self._post(client, payload).get_json()
        assert data["room-1"]["ft"] == 400
        assert data["room-1"]["gallons"] == 1

    def test_surface_area_just_over_400_rounds_up(self, client):
        payload = {"room-1": {"length": "21", "width": "10", "height": "9"}}
        data = self._post(client, payload).get_json()
        assert data["room-1"]["gallons"] == math.ceil(data["room-1"]["ft"] / 400)

    def test_room_number_extracted_correctly_for_room_10(self, client):
        payload = {"room-10": {"length": "10", "width": "10", "height": "8"}}
        data = self._post(client, payload).get_json()
        assert data["room-10"]["room"] == "10"
