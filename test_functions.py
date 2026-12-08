from datetime import datetime
import pytest
from parking_app import is_valid_plate, parked_hours, parking_fee, occupancy_rate


class TestReq01ValidPlate:
    @pytest.mark.parametrize("plate", ["59A-12345", "30F-99999"])
    def test_positive_valid_plate(self, plate):
        # Arrange: biển số truyền qua tham số plate
        # Act
        result = is_valid_plate(plate)

        # Assert
        assert result is True

    @pytest.mark.parametrize("plate", ["00A-00000", "99Z-99999"])
    def test_edge_boundary_plate(self, plate):
        # Arrange: biển số biên truyền qua tham số plate
        # Act
        result = is_valid_plate(plate)

        # Assert
        assert result is True

    @pytest.mark.parametrize("plate", ["59a-12345", " 59A-12345", "59A12345", ""])
    def test_negative_invalid_plate(self, plate):
        # Arrange: biển số sai định dạng truyền qua tham số plate
        # Act
        result = is_valid_plate(plate)

        # Assert
        assert result is False


class TestReq02ParkedHours:
    def test_positive_round_up_hours(self):
        # Arrange
        time_in = datetime(2026, 3, 1, 8, 0)
        time_out = datetime(2026, 3, 1, 10, 30)

        # Act
        hours = parked_hours(time_in, time_out)

        # Assert
        assert hours == 3

    @pytest.mark.parametrize(
        "time_in, time_out, expected",
        [
            (datetime(2026, 3, 1, 8, 0), datetime(2026, 3, 1, 8, 0), 1),
            (datetime(2026, 3, 1, 8, 0), datetime(2026, 3, 1, 8, 1), 1),
            (datetime(2026, 3, 1, 8, 0), datetime(2026, 3, 1, 9, 0), 1),
            (datetime(2026, 3, 1, 8, 0), datetime(2026, 3, 1, 9, 1), 2),
            (datetime(2026, 3, 1, 23, 30), datetime(2026, 3, 2, 0, 30), 1),
        ],
    )
    def test_edge_time_boundaries(self, time_in, time_out, expected):
        # Arrange: mốc thời gian biên truyền qua parametrize
        # Act
        hours = parked_hours(time_in, time_out)

        # Assert
        assert hours == expected

    def test_negative_time_out_before_time_in(self):
        # Arrange
        time_in = datetime(2026, 3, 1, 9, 0)
        time_out = datetime(2026, 3, 1, 8, 59)

        # Act & Assert
        with pytest.raises(ValueError, match="INVALID_TIME"):
            parked_hours(time_in, time_out)


class TestReq03MotorbikeFee:
    def test_positive_motorbike_extra_hours(self):
        # Arrange
        vehicle, hours = "MOTORBIKE", 6

        # Act
        fee = parking_fee(vehicle, hours)

        # Assert
        assert fee == 9_000

    @pytest.mark.parametrize(
        "hours, expected",
        [
            (1, 5_000),
            (4, 5_000),
            (5, 7_000),
            (16, 29_000),
            (17, 30_000),
            (18, 30_000),
        ],
    )
    def test_edge_motorbike_fee_boundaries(self, hours, expected):
        # Arrange
        vehicle = "MOTORBIKE"

        # Act
        fee = parking_fee(vehicle, hours)

        # Assert
        assert fee == expected

    @pytest.mark.parametrize("hours", [0, -1])
    def test_negative_motorbike_invalid_hours(self, hours):
        # Arrange
        vehicle = "MOTORBIKE"

        # Act & Assert
        with pytest.raises(ValueError, match="INVALID_HOURS"):
            parking_fee(vehicle, hours)


class TestReq04CarFeeAndVehicle:
    def test_positive_car_extra_hours(self):
        # Arrange
        vehicle, hours = "CAR", 5

        # Act
        fee = parking_fee(vehicle, hours)

        # Assert
        assert fee == 50_000

    @pytest.mark.parametrize(
        "hours, expected",
        [
            (1, 20_000),
            (2, 20_000),
            (3, 30_000),
            (19, 190_000),
            (20, 200_000),
            (21, 200_000),
        ],
    )
    def test_edge_car_fee_boundaries(self, hours, expected):
        # Arrange
        vehicle = "CAR"

        # Act
        fee = parking_fee(vehicle, hours)

        # Assert
        assert fee == expected

    def test_negative_car_invalid_hours(self):
        # Arrange
        vehicle, hours = "CAR", 0

        # Act & Assert
        with pytest.raises(ValueError, match="INVALID_HOURS"):
            parking_fee(vehicle, hours)

    @pytest.mark.parametrize("vehicle", ["TRUCK", "car"])
    def test_negative_invalid_vehicle(self, vehicle):
        # Arrange
        hours = 2

        # Act & Assert
        with pytest.raises(ValueError, match="INVALID_VEHICLE"):
            parking_fee(vehicle, hours)


class TestReq05OccupancyRate:
    def test_positive_occupancy_rate_repeating_decimal(self):
        # Arrange
        occupied, capacity = 1, 3

        # Act
        rate = occupancy_rate(occupied, capacity)

        # Assert
        assert rate == pytest.approx(33.3333, rel=1e-4)

    @pytest.mark.parametrize("occupied, capacity, expected", [(0, 10, 0.0), (10, 10, 100.0)])
    def test_edge_occupancy_rate_boundaries(self, occupied, capacity, expected):
        # Arrange: dữ liệu biên truyền qua parametrize
        # Act
        rate = occupancy_rate(occupied, capacity)

        # Assert
        assert rate == expected

    @pytest.mark.parametrize("capacity", [0, -5])
    def test_negative_invalid_capacity(self, capacity):
        # Arrange
        occupied = 1

        # Act & Assert
        with pytest.raises(ValueError, match="INVALID_CAPACITY"):
            occupancy_rate(occupied, capacity)
