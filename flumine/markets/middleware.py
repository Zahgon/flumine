import os
import logging
from collections import defaultdict
from betfairlightweight.resources.bettingresources import RunnerBook

from ..order.order import OrderStatus, OrderTypes
from ..utils import wap, call_strategy_error_handling
from ..streams.historicalstream import (
    HistoricListener,
    FlumineHistoricalGeneratorStream,
)
from .. import config

logger = logging.getLogger(__name__)

WIN_MINIMUM_ADJUSTMENT_FACTOR = 2.5
PLACE_MINIMUM_ADJUSTMENT_FACTOR = 0  # todo implement correctly (https://en-betfair.custhelp.com/app/answers/detail/a_id/406)
LIVE_STATUS = [
    OrderStatus.EXECUTABLE,
    OrderStatus.CANCELLING,
    OrderStatus.UPDATING,
    OrderStatus.REPLACING,
]


class Middleware:
    def __call__(self, market) -> None:
        pass

    def add_market(self, market) -> None:
        pass

    def remove_market(self, market) -> None:
        pass


class SimulatedMiddleware(Middleware):
    """
    Calculates matched amounts per runner
    to be used in simulated matching.
    # todo currency fluctuations fucks everything
    """

    def __init__(self):
        # {marketId: {(selectionId, handicap): RunnerAnalytics}}
        self.markets = defaultdict(dict)
        self._runner_removals = []

    def __call__(self, market) -> None:
        market_analytics = self.markets[market.market_id]
        runner_removals = []  # [(selectionId, handicap, adjustmentFactor)..]

        for runner in market.market_book.runners:
            if runner.status == "ACTIVE":
                self._process_runner(market_analytics, runner)
            elif runner.status == "REMOVED":
                _removal = (
                    runner.selection_id,
                    runner.handicap,
                    runner.adjustment_factor,
                )
                if _removal not in self._runner_removals:
                    logger.warning(
                        "Runner %s (%s) removed from market %s",
                        runner.selection_id,
                        runner.adjustment_factor,
                        market.market_id,
                    )
                    self._runner_removals.append(_removal)
                    runner_removals.append(_removal)

        for _removal in runner_removals:
            self._process_runner_removal(market, *_removal)

        market.context["simulated"] = market_analytics
        # process simulated orders
        if market.blotter.active:
            self._process_simulated_orders(market, market_analytics)

    def remove_market(self, market) -> None:
        try:
            del self.markets[market.market_id]
        except KeyError:
            pass

    def _process_runner_removal(
        self,
        market,
        removal_selection_id: int,
        removal_handicap: int,
        removal_adjustment_factor: float,
    ) -> None:
        pass

    @staticmethod
    def _calculate_reduction_factor(price: float, adjustment_factor: float) -> float:
        pass

    def _process_simulated_orders(self, market, market_analytics: dict) -> None:
        """
        #538 smart matching
          - isolation per order
            Potential double counting of passive liquidity, old logic no longer implemented
          - isolation per strategy (default)
            Prevent double counting of passive liquidity per strategy
          - isolation per instance
            Prevent double counting of passive liquidity on all orders regardless of strategy (interaction across strategies)
        """
        # isolation per strategy (default)
        if config.simulated_strategy_isolation:
            for strategy, orders in market.blotter._strategy_orders.items():
                live_orders = [
                    o for o in orders if o.status in LIVE_STATUS and o.simulated
                ]
                if live_orders:
                    _lookup = {
                        k: (v.runner, v.traded.copy())
                        for k, v in market_analytics.items()
                    }
                    live_orders_sorted = self._sort_orders(live_orders)
                    for order in live_orders_sorted:
                        runner_traded = _lookup[(order.selection_id, order.handicap)]
                        order.simulated(market.market_book, runner_traded)
        else:  # isolation per instance
            live_orders = list(market.blotter.live_orders)
            if live_orders:
                _lookup = {
                    k: (v.runner, v.traded.copy()) for k, v in market_analytics.items()
                }
                live_orders_sorted = self._sort_orders(live_orders)
                for order in live_orders_sorted:
                    if order.status in LIVE_STATUS and order.simulated:
                        runner_traded = _lookup[(order.selection_id, order.handicap)]
                        order.simulated(market.market_book, runner_traded)

    @staticmethod
    def _sort_orders(orders: list) -> list:
        # order by betId (default), side (Lay,Back) and then price
        lay_orders = sorted(
            [
                o
                for o in orders
                if o.side == "LAY"
                and o.order_type.ORDER_TYPE != OrderTypes.MARKET_ON_CLOSE
            ],
            key=lambda x: -x.order_type.price,
        )
        back_orders = sorted(
            [
                o
                for o in orders
                if o.side == "BACK"
                and o.order_type.ORDER_TYPE != OrderTypes.MARKET_ON_CLOSE
            ],
            key=lambda x: x.order_type.price,
        )
        moc = [
            o for o in orders if o.order_type.ORDER_TYPE == OrderTypes.MARKET_ON_CLOSE
        ]
        return lay_orders + back_orders + moc

    @staticmethod
    def _process_runner(market_analytics: dict, runner: RunnerBook) -> None:
        pass


class RunnerAnalytics:
    def __init__(self, runner: RunnerBook):
        self.runner = runner
        self.traded = {}  # price: size traded since last update
        self._traded_volume = runner.ex.traded_volume
        self._p_v = {
            i["price"]: i["size"] for i in runner.ex.traded_volume
        }  # cached current volume

    def __call__(self, runner: RunnerBook):
        _tv = runner.ex.traded_volume
        if self._traded_volume == _tv:
            self.traded = {}
        else:
            self.traded = self._calculate_traded(_tv)
            self._traded_volume = _tv
        self.runner = runner

    def _calculate_traded(self, traded_volume: list) -> dict:
        pass


class SimulatedSportsDataMiddleware(Middleware):
    """
    Middleware to allow simulation of historic
    sports data.
    Creates generator of sports data that is cycled
    chronologically with the MarketBooks calling
    `strategy.process_sports_data`
    """

    def __init__(self, operation: str, directory: str):
        self.operation = operation  # "cricketSubscription" or "raceSubscription"
        self.directory = directory  # sports data directory (marketId used for lookup)
        self._gen = None
        self._next = None

    def __call__(self, market) -> None:
        pt = market.market_book.publish_time_epoch
        while True:
            if self._next is None:
                break
            for update in self._next:
                if update.market_id != market.market_id:
                    continue
                if pt > update.publish_time_epoch:
                    for strategy in market.flumine.strategies:
                        if (
                            market.market_book.streaming_unique_id
                            in strategy.stream_ids
                        ):
                            if call_strategy_error_handling(
                                strategy.check_sports_data, market, update
                            ):
                                call_strategy_error_handling(
                                    strategy.process_sports_data, market, update
                                )
                else:
                    return
            try:
                self._next = next(self._gen)
            except StopIteration:
                break

    def add_market(self, market) -> None:
        # create sports data generator
        file_path = os.path.join(self.directory, market.market_id)
        self._gen = self._create_generator(file_path, self.operation, 123)()
        try:
            self._next = next(self._gen)
        except StopIteration:
            logger.error(
                f"File {market.market_id} cannot be processed (data is not valid)"
            )
            self._next = None

    def remove_market(self, market) -> None:
        # clear gens
        self._gen = None
        self._next = None

    @staticmethod
    def _create_generator(file_path: str, operation: str, unique_id: int):
        listener = HistoricListener(max_latency=None, update_clk=False)
        stream = FlumineHistoricalGeneratorStream(
            file_path=file_path,
            listener=listener,
            operation=operation,
            unique_id=unique_id,
        )
        return stream.get_generator()
