import uuid
import time
import datetime
from enum import Enum
from typing import Iterator, Optional
from betfairlightweight.metadata import order_limits

from ..events.events import BaseEvent, EventType, QueueType
from ..clients.clients import VenueType
from .. import config
from .order import BaseOrder, OrderStatus


class OrderPackageType(Enum):
    PLACE = "Place"
    CANCEL = "Cancel"
    REPLACE = "Replace"
    UPDATE = "Update"


class BaseOrderPackage(BaseEvent):
    """
    Data structure for multiple orders,
    temporary to allow execution
    """

    EVENT_TYPE = EventType.ORDER_PACKAGE
    QUEUE_TYPE = QueueType.HANDLER
    VENUE = None

    def __init__(
        self,
        client,
        market_id: str,
        orders: list,
        package_type: OrderPackageType,
        bet_delay: int,
        async_: bool = False,
        market_version: int = None,
        customer_strategy_ref: Optional[str] = None,
    ):
        super(BaseOrderPackage, self).__init__(None)
        self.id = uuid.uuid4()
        self.client = client
        self.market_id = market_id
        self._orders = orders
        self.package_type = package_type
        self.async_ = async_
        self._market_version = market_version
        self.customer_strategy_ref = customer_strategy_ref
        self._retry = True
        self._max_retries = 3  # will retry 3 times
        self._retry_count = 0
        # following used for simulated execution
        self.processed = False
        self.bet_delay = bet_delay
        self.simulated_delay = self.calc_simulated_delay()

    def retry(self):
        if self._retry and self._retry_count < self._max_retries:
            time.sleep(self._retry_count)  # back-off
            self._retry_count += 1
            return True
        return False

    def reset_orders(self, complete: bool = False) -> None:
        pass

    def calc_simulated_delay(self) -> float:
        pass

    @property
    def place_instructions(self) -> list:
        raise NotImplementedError

    @property
    def cancel_instructions(self) -> list:
        raise NotImplementedError

    @property
    def update_instructions(self) -> list:
        raise NotImplementedError

    @property
    def replace_instructions(self) -> list:
        raise NotImplementedError

    @classmethod
    def order_limit(cls, package_type: OrderPackageType) -> int:
        raise NotImplementedError

    @property
    def orders(self) -> list:
        pass

    @property
    def retry_count(self) -> int:
        pass

    @property
    def info(self) -> dict:
        return {
            "id": self.id,
            "client": self.client,
            "market_id": self.market_id,
            "orders": [o.id for o in self._orders],
            "order_count": len(self),
            "package_type": self.package_type.value,
            "customer_strategy_ref": self.customer_strategy_ref,
            "bet_delay": self.bet_delay,
            "market_version": self._market_version,
            "retry": self._retry,
            "retry_count": self._retry_count,
            "async": self.async_,
            "elapsed_seconds": self.elapsed_seconds,
        }

    @property
    def market_version(self) -> Optional[dict]:
        pass

    @property
    def date_time_created(self) -> datetime.datetime:
        pass

    def __iter__(self) -> Iterator[BaseOrder]:
        return iter(self.orders)

    def __len__(self) -> int:
        return len(self.orders)


class BetfairOrderPackage(BaseOrderPackage):
    VENUE = VenueType.BETFAIR

    @property
    def place_instructions(self) -> list:
        pass

    @property
    def cancel_instructions(self) -> list:
        pass

    @property
    def update_instructions(self) -> list:
        pass

    @property
    def replace_instructions(self) -> list:
        pass

    @classmethod
    def order_limit(cls, package_type: OrderPackageType) -> int:
        pass


class BetdaqOrderPackage(BaseOrderPackage):
    VENUE = VenueType.BETDAQ

    @property
    def place_instructions(self) -> list:
        pass

    @property
    def cancel_instructions(self) -> list:
        pass

    @property
    def update_instructions(self) -> list:
        pass

    @classmethod
    def order_limit(cls, package_type: OrderPackageType) -> int:
        # todo confirm all values
        pass
