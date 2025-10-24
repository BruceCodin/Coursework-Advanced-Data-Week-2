# pylint: skip-file
# pylint: disable= all
import pytest
from datetime import datetime
from pipeline import is_valid_time, validate_message


class TestIsValidTime:
    """Test the time validation function."""

    def test_valid_times_within_operating_hours(self):
        """Test timestamps within operating hours (8:45am - 6:15pm)."""
        assert is_valid_time("2025-10-21T09:00:00.123+01:00") == True
        assert is_valid_time("2025-10-21T12:30:00.456+01:00") == True
        assert is_valid_time("2025-10-21T18:15:00.789+01:00") == True
        assert is_valid_time("2025-10-21T08:45:00.000+01:00") == True

    def test_invalid_times_before_opening(self):
        """Test timestamps before museum opens."""
        assert is_valid_time("2025-10-21T08:44:59.999+01:00") == False
        assert is_valid_time("2025-10-21T07:00:00.000+01:00") == False
        assert is_valid_time("2025-10-21T08:30:00.000+01:00") == False

    def test_invalid_times_after_closing(self):
        """Test timestamps after museum closes."""
        assert is_valid_time("2025-10-21T18:16:00.001+01:00") == False
        assert is_valid_time("2025-10-21T19:00:00.000+01:00") == False
        assert is_valid_time("2025-10-21T23:59:59.999+01:00") == False

    def test_boundary_times(self):
        """Test exact boundary conditions."""
        # Exactly at opening time
        assert is_valid_time("2025-10-21T08:45:00.000+01:00") == True
        # One minute before opening
        assert is_valid_time("2025-10-21T08:44:00.000+01:00") == False
        # Exactly at closing time
        assert is_valid_time("2025-10-21T18:15:00.000+01:00") == True
        # One minute after closing
        assert is_valid_time("2025-10-21T18:16:00.000+01:00") == False

    def test_invalid_timestamp_format(self):
        """Test malformed timestamp strings."""
        assert is_valid_time("invalid-timestamp") == False
        assert is_valid_time("2025-10-21") == False
        assert is_valid_time("10:30:00") == False
        assert is_valid_time("") == False


class TestValidateMessage:
    """Test the message validation function."""

    def test_valid_rating_message(self):
        """Test a valid rating message."""
        valid_message = {
            'at': '2025-10-21T12:00:00.000+01:00',
            'site': '2',
            'val': 3
        }
        assert validate_message(valid_message) == True

    def test_valid_assistance_message(self):
        """Test a valid assistance request message."""
        valid_assistance = {
            'at': '2025-10-21T14:00:00.000+01:00',
            'site': '1',
            'val': -1,
            'type': 0
        }
        assert validate_message(valid_assistance) == True

    def test_missing_required_keys(self):
        """Test messages missing required keys."""
        # Missing 'at' key
        assert validate_message({'site': '2', 'val': 3}) == False
        # Missing 'site' key
        assert validate_message(
            {'at': '2025-10-21T12:00:00+01:00', 'val': 3}) == False
        # Missing 'val' key
        assert validate_message(
            {'at': '2025-10-21T12:00:00+01:00', 'site': '2'}) == False

    def test_invalid_times(self):
        """Test messages with timestamps outside operating hours."""
        early_message = {
            'at': '2025-10-21T07:00:00.000+01:00',
            'site': '2',
            'val': 3
        }
        assert validate_message(early_message) == False

        late_message = {
            'at': '2025-10-21T20:00:00.000+01:00',
            'site': '2',
            'val': 3
        }
        assert validate_message(late_message) == False

    def test_null_values(self):
        """Test messages with null val field."""
        null_message = {
            'at': '2025-10-21T12:00:00.000+01:00',
            'site': '2',
            'val': None
        }
        assert validate_message(null_message) == False

    def test_invalid_rating_values(self):
        """Test rating values outside valid range."""
        # Rating too low
        low_rating = {
            'at': '2025-10-21T12:00:00.000+01:00',
            'site': '2',
            'val': -2
        }
        assert validate_message(low_rating) == False

        # Rating too high
        high_rating = {
            'at': '2025-10-21T12:00:00.000+01:00',
            'site': '2',
            'val': 5
        }
        assert validate_message(high_rating) == False

    def test_invalid_rating_types(self):
        """Test non-numeric rating values."""
        string_rating = {
            'at': '2025-10-21T12:00:00.000+01:00',
            'site': '2',
            'val': 'ERR'
        }
        assert validate_message(string_rating) == False

        float_rating = {
            'at': '2025-10-21T12:00:00.000+01:00',
            'site': '2',
            'val': 2.5
        }
        # This should actually pass since int(2.5) = 2, but testing edge case
        assert validate_message(float_rating) == True

    def test_assistance_request_validation(self):
        """Test validation of assistance requests."""
        # Assistance request missing type field
        missing_type = {
            'at': '2025-10-21T12:00:00.000+01:00',
            'site': '2',
            'val': -1
        }
        assert validate_message(missing_type) == False

        # Assistance request with invalid type
        invalid_type = {
            'at': '2025-10-21T12:00:00.000+01:00',
            'site': '2',
            'val': -1,
            'type': 5
        }
        assert validate_message(invalid_type) == False

        # Valid assistance types
        assistance_0 = {
            'at': '2025-10-21T12:00:00.000+01:00',
            'site': '2',
            'val': -1,
            'type': 0
        }
        assert validate_message(assistance_0) == True

        assistance_1 = {
            'at': '2025-10-21T12:00:00.000+01:00',
            'site': '2',
            'val': -1,
            'type': 1
        }
        assert validate_message(assistance_1) == True

    def test_invalid_site_values(self):
        """Test site values outside valid range."""
        # Site too low
        invalid_site_low = {
            'at': '2025-10-21T12:00:00.000+01:00',
            'site': '-1',
            'val': 3
        }
        assert validate_message(invalid_site_low) == False

        # Site too high
        invalid_site_high = {
            'at': '2025-10-21T12:00:00.000+01:00',
            'site': '6',
            'val': 3
        }
        assert validate_message(invalid_site_high) == False

        # Valid site values
        for site in ['0', '1', '2', '3', '4', '5']:
            valid_site = {
                'at': '2025-10-21T12:00:00.000+01:00',
                'site': site,
                'val': 3
            }
            assert validate_message(valid_site) == True

    def test_edge_case_string_conversions(self):
        """Test edge cases with string to int conversions."""
        # Integer values as strings should work
        string_val = {
            'at': '2025-10-21T12:00:00.000+01:00',
            'site': '2',
            'val': '3'
        }
        assert validate_message(string_val) == True

        # Assistance request with string type
        string_assistance = {
            'at': '2025-10-21T12:00:00.000+01:00',
            'site': '2',
            'val': '-1',
            'type': '0'
        }
        assert validate_message(string_assistance) == True
