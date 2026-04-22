import datetime
from typing import Optional


class Responses:
    """Order responses"""

    def __init__(self):
        self.date_time_created = datetime.datetime.now(datetime.timezone.utc)
        self.current_order = None  # resources.CurrentOrder
        self.place_response = None  # resources.PlaceOrderInstructionReports
        self.cancel_responses = []
        self.replace_responses = []
        self.update_responses = []
        self._date_time_placed = None

    def placed(self, response=None, dt: bool = True) -> None:
        if response:
            self.place_response = response
        if dt:
            self._date_time_placed = datetime.datetime.now(datetime.timezone.utc)

    def cancelled(self, response) -> None:
        pass

    def replaced(self, response) -> None:
        pass

    def updated(self, response) -> None:
        pass

    @property
    def date_time_placed(self) -> Optional[datetime.datetime]:
        pass
