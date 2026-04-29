import math
import pytest

from paint_calculator.api import calculate_feet, calculate_gallons_required, sanitize_input


class TestCalculateFeet:

    def test_basic_square_room(self):
        result = calculate_feet({"length": "10", "width": "10", "height": "8"})
        assert result == 320

    def test_rectangular_room(self):
        result = calculate_feet({"length": "12", "width": "10", "height": "9"})
        assert result == 396

    def test_integer_inputs(self):
        result = calculate_feet({"length": 5, "width": 5, "height": 5})
        assert result == ((5 * 2) + (5 * 2)) * 5

    def test_minimum_dimensions(self):
        result = calculate_feet({"length": "1", "width": "1", "height": "1"})
        assert result == 4

    def test_large_room(self):
        result = calculate_feet({"length": "50", "width": "30", "height": "12"})
        assert result == 1920


class TestCalculateGallonsRequired:

    def test_exactly_one_gallon(self):
        assert calculate_gallons_required({"ft": 400}) == 1

    def test_rounds_up(self):
        assert calculate_gallons_required({"ft": 401}) == 2

    def test_less_than_one_coverage(self):
        assert calculate_gallons_required({"ft": 350}) == 1

    def test_exactly_zero_feet(self):
        assert calculate_gallons_required({"ft": 0}) == 0

    def test_multiple_gallons(self):
        assert calculate_gallons_required({"ft": 1200}) == 3

    def test_multiple_gallons_with_remainder(self):
        assert calculate_gallons_required({"ft": 1201}) == 4

    def test_partial_gallon_rounds_up(self):
        assert calculate_gallons_required({"ft": 799}) == 2



class TestSanitizeInput:

    @pytest.mark.parametrize("value,expected", [
        ("5", 5),
        ("-3", 3),
        ("0", 0),
        (10, 10),
        (-7, 7),
        (-3.7, 3),
    ])
    def test_always_returns_non_negative_int(self, value, expected):
        assert sanitize_input(value) == expected
