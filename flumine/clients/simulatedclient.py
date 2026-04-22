from typing import Optional
from betfairlightweight.metadata import currency_parameters
from betfairlightweight.resources.accountresources import AccountDetails

from .baseclient import BaseClient
from .clients import VenueType


class SimulatedClient(BaseClient):
    """
    Simulated betting client.
    """

    VENUE = VenueType.SIMULATED
    DISCOUNT_RATE = 0
    CURRENCY_CODE = "GBP"

    def login(self) -> None:
        pass

    def keep_alive(self) -> None:
        pass

    def logout(self) -> None:
        pass

    def update_account_details(self) -> None:
        pass

    @property
    def min_bet_size(self) -> Optional[float]:
        pass

    @property
    def min_bsp_liability(self) -> Optional[float]:
        pass

    @property
    def min_bet_payout(self) -> Optional[float]:
        pass
