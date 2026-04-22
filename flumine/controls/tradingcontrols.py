import logging

from ..clients.clients import VenueType
from ..order.ordertype import OrderTypes
from ..order.orderpackage import OrderPackageType, BaseOrder
from . import BaseControl
from .. import utils, config
from ..streams.orderstream import OrderStream

logger = logging.getLogger(__name__)


class OrderValidation(BaseControl):
    """
    Validates order price and size is valid for
    venue.
    """

    NAME = "ORDER_VALIDATION"

    def _validate(self, order: BaseOrder, package_type: OrderPackageType) -> None:
        pass

    def _validate_betfair_order(self, order):
        pass

    def _validate_betdaq_order(self, order):
        pass

    def _validate_size(self, order):
        pass

    def _validate_betfair_price(self, order):
        pass

    def _validate_betfair_liability(self, order):
        pass

    def _validate_betfair_min_size(self, order, order_type):
        pass

    def _validate_betdaq_price(self, order):
        pass

    def _validate_betdaq_min_size(self, order, order_type):
        pass


class MarketValidation(BaseControl):
    """
    Validates market is available and open for orders
    """

    NAME = "MARKET_VALIDATION"

    def _validate(self, order: BaseOrder, package_type: OrderPackageType) -> None:
        pass
        # todo BETDAQ

    def _validate_betfair_market_status(self, order):
        pass


class ExecutionValidation(BaseControl):
    """
    Validates the OrderStream is connected when executing bets
    """

    NAME = "EXECUTION_VALIDATION"

    @property
    def order_stream_connected(self):
        pass

    @staticmethod
    def failed_execution_attempts(responses):
        pass

    def validate_order(self, order, package_type):
        pass

    def _validate(self, order: BaseOrder, package_type: OrderPackageType) -> None:
        pass


class StrategyExposure(BaseControl):
    """
    Validates:
        - `strategy.validate_order` function
        - `strategy.max_order_exposure` is not violated if order is executed
        - `strategy.max_selection_exposure` is not violated if order is executed
        - `strategy.max_market_exposure` is not violated if order is executed

    Exposure calculation includes pending,
    executable and execution complete orders.
    """

    NAME = "STRATEGY_EXPOSURE"

    def _validate(self, order: BaseOrder, package_type: OrderPackageType) -> None:
        pass
