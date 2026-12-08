from datetime import datetime
import pytest
from parking_app import ParkingLot


class TestReq06CanEnterAndCheckInValidation:
    def setup_method(self):
        self.lot = ParkingLot(capacity=3)
        self.time_in = datetime(2026, 3, 1, 8, 0)

    def teardown_method(self):
        self.lot.inside.clear()
        self.lot.blacklist.clear()
        self.lot.debts.clear()
        self.lot = None

    def test_positive_can_enter_valid_vehicle(self):
        plate = "59A-12345"
        self.lot.debts[plate] = 0

        allowed = self.lot.can_enter(plate)

        assert allowed is True

    def test_edge_can_enter_debt_just_below_limit(self):
        plate = "59A-12345"
        self.lot.debts[plate] = 99_999

        allowed = self.lot.can_enter(plate)

        assert allowed is True

    def test_negative_check_in_debt_at_limit_not_allowed(self):
        plate = "59A-12345"
        self.lot.debts[plate] = 100_000

        with pytest.raises(ValueError, match="NOT_ALLOWED"):
            self.lot.check_in(plate, "CAR", self.time_in)
        assert self.lot.occupied == 0
        assert plate not in self.lot.inside

    @pytest.mark.parametrize("plate", ["59A-99999", "59a-12345"])
    def test_negative_check_in_blacklist_or_bad_plate(self, plate):
        self.lot.blacklist.add("59A-99999")

        with pytest.raises(ValueError, match="NOT_ALLOWED"):
            self.lot.check_in(plate, "CAR", self.time_in)
        assert self.lot.occupied == 0

    def test_negative_check_in_invalid_vehicle(self):
        plate = "59A-12345"

        with pytest.raises(ValueError, match="INVALID_VEHICLE"):
            self.lot.check_in(plate, "TRUCK", self.time_in)
        assert self.lot.occupied == 0
        assert plate not in self.lot.inside


class TestReq07CheckInSuccess:
    def setup_method(self):
        self.lot = ParkingLot(capacity=2)
        self.time_in = datetime(2026, 3, 1, 8, 0)

    def teardown_method(self):
        self.lot.inside.clear()
        self.lot = None

    def test_positive_check_in_updates_state(self):
        plate = "59A-12345"

        self.lot.check_in(plate, "CAR", self.time_in)

        assert self.lot.occupied == 1
        assert plate in self.lot.inside
        assert self.lot.inside[plate] == ("CAR", self.time_in)
        assert self.lot.revenue == 0

    def test_positive_check_in_multiple_vehicles_no_overwrite(self):
        self.lot.check_in("59A-11111", "MOTORBIKE", self.time_in)

        self.lot.check_in("59A-22222", "CAR", datetime(2026, 3, 1, 8, 15))

        assert self.lot.occupied == 2
        assert "59A-11111" in self.lot.inside
        assert "59A-22222" in self.lot.inside

    def test_edge_check_in_fills_last_slot(self):
        self.lot.check_in("59A-11111", "MOTORBIKE", self.time_in)

        self.lot.check_in("59A-22222", "CAR", self.time_in)

        assert self.lot.occupied == 2
        assert len(self.lot.inside) == 2
        assert self.lot.revenue == 0


class TestReq08LotFull:
    def setup_method(self):
        self.lot = ParkingLot(capacity=2)
        self.time_in = datetime(2026, 3, 1, 8, 0)
        self.lot.check_in("59A-11111", "MOTORBIKE", self.time_in)
        self.lot.check_in("59A-22222", "CAR", self.time_in)

    def teardown_method(self):
        self.lot.inside.clear()
        self.lot = None

    def test_edge_check_in_when_lot_full_keeps_state(self):
        new_plate = "59A-33333"

        with pytest.raises(ValueError, match="LOT_FULL"):
            self.lot.check_in(new_plate, "CAR", self.time_in)
        assert self.lot.occupied == 2
        assert new_plate not in self.lot.inside

    def test_positive_check_in_after_check_out_frees_slot(self):
        self.lot.check_out("59A-11111", datetime(2026, 3, 1, 9, 30))

        self.lot.check_in("59A-33333", "CAR", datetime(2026, 3, 1, 10, 0))

        assert self.lot.occupied == 2
        assert "59A-33333" in self.lot.inside


class TestReq09AlreadyInside:
    def setup_method(self):
        self.lot = ParkingLot(capacity=3)
        self.first_time = datetime(2026, 3, 1, 8, 0)
        self.lot.check_in("59A-12345", "CAR", self.first_time)

    def teardown_method(self):
        self.lot.inside.clear()
        self.lot = None

    def test_negative_check_in_duplicate_plate_raises(self):
        second_time = datetime(2026, 3, 1, 9, 0)

        with pytest.raises(ValueError, match="ALREADY_INSIDE"):
            self.lot.check_in("59A-12345", "CAR", second_time)

    def test_edge_check_in_duplicate_plate_preserves_occupied_and_time(self):
        second_time = datetime(2026, 3, 1, 9, 0)

        with pytest.raises(ValueError, match="ALREADY_INSIDE"):
            self.lot.check_in("59A-12345", "CAR", second_time)

        assert self.lot.occupied == 1
        assert self.lot.inside["59A-12345"] == ("CAR", self.first_time)

    def test_positive_recheck_in_after_check_out(self):
        self.lot.check_out("59A-12345", datetime(2026, 3, 1, 9, 30))
        re_entry_time = datetime(2026, 3, 1, 11, 0)

        self.lot.check_in("59A-12345", "CAR", re_entry_time)

        assert self.lot.occupied == 1
        assert self.lot.inside["59A-12345"] == ("CAR", re_entry_time)


class TestReq10CheckOut:
    def setup_method(self):
        self.lot = ParkingLot(capacity=3)
        self.time_in = datetime(2026, 3, 1, 8, 0)

    def teardown_method(self):
        self.lot.inside.clear()
        self.lot = None

    def test_positive_check_out_accumulates_revenue_and_clears_slot(self):
        self.lot.check_in("59A-11111", "MOTORBIKE", self.time_in)
        self.lot.check_in("59A-22222", "CAR", self.time_in)
        fee_bike = self.lot.check_out("59A-11111", datetime(2026, 3, 1, 10, 30))

        fee_car = self.lot.check_out("59A-22222", datetime(2026, 3, 1, 14, 30))

        assert fee_bike == 5_000
        assert fee_car == 70_000
        assert self.lot.revenue == 75_000
        assert self.lot.occupied == 0
        assert "59A-22222" not in self.lot.inside

    def test_edge_check_out_exact_60_minutes_empties_lot(self):
        self.lot.check_in("59A-12345", "MOTORBIKE", self.time_in)

        fee = self.lot.check_out("59A-12345", datetime(2026, 3, 1, 9, 0))

        assert fee == 5_000
        assert self.lot.occupied == 0
        assert self.lot.inside == {}
        assert self.lot.revenue == 5_000

    def test_negative_check_out_invalid_time_keeps_state(self):
        self.lot.check_in("59A-12345", "CAR", self.time_in)

        with pytest.raises(ValueError, match="INVALID_TIME"):
            self.lot.check_out("59A-12345", datetime(2026, 3, 1, 7, 59))
        assert self.lot.occupied == 1
        assert "59A-12345" in self.lot.inside
        assert self.lot.revenue == 0


class TestReq11NotInside:
    def setup_method(self):
        self.lot = ParkingLot(capacity=2)

    def teardown_method(self):
        self.lot.inside.clear()
        self.lot = None

    def test_negative_check_out_unknown_plate(self):
        time_out = datetime(2026, 3, 1, 10, 0)

        with pytest.raises(ValueError, match="NOT_INSIDE"):
            self.lot.check_out("59A-88888", time_out)
        assert self.lot.occupied == 0
        assert self.lot.revenue == 0

    def test_negative_check_out_twice_in_a_row(self):
        self.lot.check_in("59A-12345", "CAR", datetime(2026, 3, 1, 8, 0))
        self.lot.check_out("59A-12345", datetime(2026, 3, 1, 9, 30))

        with pytest.raises(ValueError, match="NOT_INSIDE"):
            self.lot.check_out("59A-12345", datetime(2026, 3, 1, 10, 0))
        assert self.lot.occupied == 0

    def test_edge_check_out_on_empty_lot_keeps_zero_occupied(self):
        time_out = datetime(2026, 3, 1, 10, 0)

        with pytest.raises(ValueError, match="NOT_INSIDE"):
            self.lot.check_out("59A-88888", time_out)
        assert self.lot.occupied == 0


class TestReq12LostTicket:
    def setup_method(self):
        self.lot = ParkingLot(capacity=2)
        self.time_in = datetime(2026, 3, 1, 8, 0)

    def teardown_method(self):
        self.lot.inside.clear()
        self.lot = None

    def test_positive_lost_ticket_adds_surcharge_to_fee_and_revenue(self):
        self.lot.check_in("59A-12345", "MOTORBIKE", self.time_in)

        fee = self.lot.check_out("59A-12345", datetime(2026, 3, 1, 10, 30), lost_ticket=True)

        assert fee == 55_000
        assert self.lot.revenue == 55_000

    def test_edge_lost_ticket_above_fee_cap(self):
        self.lot.check_in("59A-12345", "MOTORBIKE", self.time_in)

        fee = self.lot.check_out("59A-12345", datetime(2026, 3, 2, 1, 30), lost_ticket=True)

        assert fee == 80_000
        assert self.lot.revenue == 80_000

    def test_negative_lost_ticket_when_not_inside_no_revenue_change(self):
        time_out = datetime(2026, 3, 1, 10, 0)

        with pytest.raises(ValueError, match="NOT_INSIDE"):
            self.lot.check_out("59A-88888", time_out, lost_ticket=True)
        assert self.lot.revenue == 0
