from config import HOUR_PRICE


class Car:
    def __init__(self, plate, owner, hours):
        self._plate = plate
        self._owner = owner
        self._hours = hours

    def fee(self):
        return self._hours * HOUR_PRICE

    def __str__(self):
        return f"Номер: {self._plate}, Владелец: {self._owner}, Часы: {self._hours}"
