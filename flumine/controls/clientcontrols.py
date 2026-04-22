import datetime
import logging
import threading
from typing import Optional

from ..order.orderpackage import BaseOrder, OrderPackageType
from . import BaseControl
from ..clients import BaseClient

logger = logging.getLogger(__name__)


class MaxTransactionCount(BaseControl):
    """
    Counts and limits orders based on max
    transaction count as per:
        - https://www.betfair.com/aboutUs/Betfair.Charges/#TranCharges2
        - 5000 transactions per hour
        - `A ‘transaction’ shall include all bets placed and all failed transactions`
    Counts are updated after an execution,
    thread safe due to the execution pool.
    """

    NAME = "MAX_TRANSACTION_COUNT"

    def __init__(self, flumine, client: BaseClient):
        super(MaxTransactionCount, self).__init__(flumine)
        self.client = client
        self._next_hour = None
        # this hour
        self.current_transaction_count = 0
        self.current_failed_transaction_count = 0
        # total since start
        self.transaction_count = 0
        self.failed_transaction_count = 0
        # thread lock
        self._lock = threading.Lock()

    def add_transaction(self, count: int, failed: bool = False) -> None:
        pass

    def _validate(self, order: BaseOrder, package_type: OrderPackageType) -> None:
        pass

    def _check_hour(self) -> None:
        pass

    def _set_next_hour(self) -> None:
        pass

    @property
    def safe(self) -> bool:
        pass

    @property
    def current_transaction_count_total(self) -> int:
        pass

    @property
    def transaction_count_total(self) -> int:
        pass

    @property
    def transaction_limit(self) -> Optional[int]:
        pass
