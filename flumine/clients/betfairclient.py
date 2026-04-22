import logging
from typing import Optional, Union
from betfairlightweight import BetfairError, resources
from betfairlightweight.metadata import currency_parameters

from .baseclient import BaseClient
from .clients import VenueType

logger = logging.getLogger(__name__)

# default to GBP on error
MIN_BET_SIZE = currency_parameters["GBP"]["min_bet_size"]
MIN_BSP_LIABILITY = currency_parameters["GBP"]["min_bsp_liability"]
MIN_BET_PAYOUT = currency_parameters["GBP"]["min_bet_payout"]


class BetfairClient(BaseClient):
    """
    Betfair betting client.
    """

    VENUE = VenueType.BETFAIR

    def login(self) -> Optional[resources.LoginResource]:
        pass

    def keep_alive(self) -> Optional[Union[resources.KeepAliveResource, bool]]:
        pass

    def logout(self) -> Optional[resources.LogoutResource]:
        pass

    def update_account_details(self) -> None:
        # get details
        pass

    def _get_account_details(self) -> Optional[resources.AccountDetails]:
        pass

    def _get_account_funds(self) -> Optional[resources.AccountFunds]:
        pass

    @property
    def min_bet_size(self) -> Optional[float]:
        pass

    @property
    def min_bet_payout(self) -> Optional[float]:
        pass

    @property
    def min_bsp_liability(self) -> Optional[float]:
        pass
