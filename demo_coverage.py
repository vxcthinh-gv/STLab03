from parking_app import parking_fee


def test_runs_everything_but_checks_nothing():
    parking_fee("MOTORBIKE", 2)
    parking_fee("MOTORBIKE", 20)
    parking_fee("CAR", 2)
    parking_fee("CAR", 25)
    try:
        parking_fee("MOTORBIKE", 0)
    except ValueError:
        pass
    try:
        parking_fee("TRUCK", 2)
    except ValueError:
        pass
