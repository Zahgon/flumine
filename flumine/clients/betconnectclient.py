import logging
from typing import Optional
from betconnect.exceptions import BetConnectException
from betconnect import resources

from .baseclient import BaseClient
from .clients import VenueType

logger = logging.getLogger(__name__)


class BetConnectClient(BaseClient):
    """
    BetConnect betting client.
    """

    VENUE = VenueType.BETCONNECT

    def login(self) -> Optional[resources.Login]:
        pass

    def keep_alive(self) -> Optional[resources.Login]:
        pass

    def logout(self) -> None:
        pass

    def update_account_details(self) -> None:
        # get details
        pass

    def _get_account_details(self) -> Optional[resources.AccountPreferences]:
        pass

    def _get_account_funds(self) -> Optional[resources.Balance]:
        pass
