from parking_app import parking_fee

def test_three_hour_for_CAR_30000():
    vehicle, hours = 'CAR', 3 #Arrange
    fee = parking_fee(vehicle, hours) # Act
    assert fee == 30000 #Assert
