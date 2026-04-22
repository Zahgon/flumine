import logging
from typing import Optional
from .baseclient import BaseClient
from .clients import VenueType

from betdaq.exceptions import BetdaqError

logger = logging.getLogger(__name__)


class BetdaqClient(BaseClient):
    """
    BETDAQ betting client.
    """

    VENUE = VenueType.BETDAQ

    def login(self) -> None:
        pass  # NR

    def keep_alive(self) -> None:
        pass  # NR

    def logout(self) -> None:
        pass  # NR

    def update_account_details(self) -> None:
        pass

    def min_bet_size(self) -> Optional[float]:
        pass

    def min_bet_payout(self) -> Optional[float]:
        pass

    def min_bsp_liability(self) -> Optional[float]:
        pass
