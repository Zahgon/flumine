import logging
from collections import defaultdict

from .. import config
from ..clients import VenueType
from ..order.orderpackage import (
    OrderPackageType,
    BetfairOrderPackage,
    BetdaqOrderPackage,
)
from ..events import events
from ..exceptions import ControlError, OrderError
from ..utils import chunks, get_market_notes

logger = logging.getLogger(__name__)


class Transaction:
    """
    Process place, cancel, update and replace requests.

    Transaction per single client/venue only.

    Default behaviour is to execute immediately however
    when it is used as a context manager requests can
    be batched, for example:

        with market.transaction() as t:
            market.place_order(order)  # executed immediately in separate transaction
            t.place_order(order)  # executed on transaction __exit__

        with market.transaction() as t:
            t.place_order(order)
            ..
            t.execute()  # above order executed
            ..
            t.cancel_order(order)
            t.place_order(order)  # both executed on transaction __exit__
    """

    def __init__(
        self,
        market,
        id_: int,
        async_place_orders: bool,
        client,
        customer_strategy_ref=None,
    ):
        self.market = market
        self._client = client
        self._id = id_  # unique per market only
        self._async_place_orders = async_place_orders
        self._pending_orders = False
        self._pending_place = []  # list of (<Order>, market_version)
        self._pending_cancel = []  # list of (<Order>, None)
        self._pending_update = []  # list of (<Order>, None)
        self._pending_replace = []  # list of (<Order>, market_version)
        self.customer_strategy_ref = (
            config.customer_strategy_ref or customer_strategy_ref
        )

    def place_order(
        self,
        order,
        market_version: int = None,
        execute: bool = True,
        force: bool = False,
    ) -> bool:
        pass

    def cancel_order(
        self, order, size_reduction: float = None, force: bool = False
    ) -> bool:
        if order.client != self._client:
            raise OrderError(
                "cancel_order: Order client '{0}' does not match transaction client '{1}'".format(
                    order.client, self._client
                )
            )
        if (
            not force
            and self._validate_controls(order, OrderPackageType.CANCEL) is False
        ):
            return False
        # cancel
        order.cancel(size_reduction)
        self._pending_cancel.append((order, None))
        self._pending_orders = True
        return True

    def update_order(
        self,
        order,
        # BETFAIR
        new_persistence_type: str = None,
        # BETDAQ
        size_delta: float = 0.0,
        new_price: float = None,
        expected_selection_reset_count: int = None,
        expected_withdrawal_sequence_number: int = None,
        cancel_on_in_running: bool = None,
        cancel_if_selection_reset: bool = None,
        set_to_be_sp_if_unmatched: bool = None,
        force: bool = False,
    ) -> bool:
        pass

    def replace_order(
        self, order, new_price: float, market_version: int = None, force: bool = False
    ) -> bool:
        if order.VENUE not in [VenueType.BETFAIR, VenueType.SIMULATED]:
            raise OrderError(f"replace_order: Order VENUE cannot be {order.VENUE}")
        if order.client != self._client:
            raise OrderError(
                "replace_order: Order client '{0}' does not match transaction client '{1}'".format(
                    order.client, self._client
                )
            )
        if (
            not force
            and self._validate_controls(order, OrderPackageType.REPLACE) is False
        ):
            return False
        # replace
        order.replace(new_price)
        self._pending_replace.append((order, market_version))
        self._pending_orders = True
        return True

    def execute(self) -> int:
        pass

    def _validate_controls(self, order, package_type: OrderPackageType) -> bool:
        # return False on violation
        try:
            for control in self.market.flumine.trading_controls:
                control(order, package_type)
            for control in self._client.trading_controls:
                control(order, package_type)
        except ControlError:
            if package_type != OrderPackageType.PLACE:
                order.executable()  # reset
            return False
        else:
            return True

    def _create_order_package(
        self, orders: list, package_type: OrderPackageType, async_: bool = False
    ) -> list:
        pass

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self._pending_orders:
            self.execute()
