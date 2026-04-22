import time
import logging
from typing import Optional, Union, Iterator

from ..strategy.strategy import BaseStrategy
from .marketstream import MarketStream
from .sportsdatastream import SportsDataStream
from .datastream import DataStream
from .historicalstream import HistoricalStream
from .orderstream import OrderStream
from .simulatedorderstream import SimulatedOrderStream
from .betdaqorderpolling import BetdaqOrderPolling
from ..clients import VenueType, BaseClient
from ..utils import get_file_md
from betfairlightweight.resources.streamingresources import MarketDefinition

logger = logging.getLogger(__name__)


class Streams:
    def __init__(self, flumine):
        self.flumine = flumine
        self._streams = []
        self._stream_id = 0

    def __call__(self, strategy: BaseStrategy) -> None:
        if self.flumine.SIMULATED:
            markets = strategy.market_filter.get("markets")
            market_types = strategy.market_filter.get("market_types")
            country_codes = strategy.market_filter.get("country_codes")
            event_processing = strategy.market_filter.get("event_processing", False)
            event_groups = strategy.market_filter.get("event_groups", {})
            events = strategy.market_filter.get("events")
            listener_kwargs = strategy.market_filter.get("listener_kwargs", {})
            if markets and events:
                logger.warning(
                    "Markets and events found for strategy %s skipping as flumine can only handle one type",
                    strategy,
                )
            elif markets is None and events is None:
                logger.warning("No markets or events found for strategy %s", strategy)
            elif markets:
                # order markets by name as an attempt to process in chronological order
                markets.sort()
                for market in markets:
                    market_definition = get_file_md(market)
                    market_type = getattr(market_definition, "market_type", None)
                    country_code = getattr(market_definition, "country_code", None)
                    if market_types and market_type and market_type not in market_types:
                        logger.warning(
                            "Skipping market %s (%s) for strategy %s due to marketType filter",
                            market,
                            market_type,
                            strategy,
                        )
                    elif (
                        country_codes
                        and country_code
                        and country_code not in country_codes
                    ):
                        logger.warning(
                            "Skipping market %s (%s) for strategy %s due to countryCode filter"
                            % (market, country_code, strategy)
                        )
                    else:
                        stream = self.add_historical_stream(
                            strategy,
                            market,
                            market_definition,
                            event_processing,
                            event_groups,
                            **listener_kwargs,
                        )
                        strategy.streams.append(stream)
                        strategy.historic_stream_ids.add(stream.stream_id)
            elif events:
                raise NotImplementedError()
        else:
            self.add_stream(strategy)

    def add_client(self, client: BaseClient) -> None:
        if client.order_stream:
            if client.order_stream_cls:
                order_stream = client.order_stream_cls(
                    flumine=self.flumine,
                    client=client,
                    custom=True,
                )
                self.add_custom_stream(order_stream)
            else:
                if client.paper_trade:
                    self.add_simulated_order_stream(client)
                elif client.VENUE == VenueType.BETFAIR:
                    self.add_order_stream(
                        client, conflate_ms=client.order_stream_conflate_ms
                    )
                elif client.VENUE == VenueType.BETDAQ:
                    self.add_betdaq_order_polling(client)

    """ market data """

    def add_stream(self, strategy: BaseStrategy) -> None:
        # markets
        pass

    def add_historical_stream(
        self,
        strategy: BaseStrategy,
        market: str,
        market_definition: Optional[MarketDefinition],
        event_processing: bool,
        event_groups: dict,
        **listener_kwargs,
    ) -> HistoricalStream:
        pass

    """ order data """

    def add_order_stream(
        self,
        client: BaseClient,
        conflate_ms: int = None,
        streaming_timeout: float = 0.25,
    ) -> OrderStream:
        stream_id = self._increment_stream_id()
        stream = OrderStream(
            flumine=self.flumine,
            stream_id=stream_id,
            conflate_ms=conflate_ms,
            streaming_timeout=streaming_timeout,
            client=client,
        )
        self._streams.append(stream)
        return stream

    def add_simulated_order_stream(
        self,
        client: BaseClient,
        conflate_ms: int = None,
        streaming_timeout: float = 0.25,
    ) -> SimulatedOrderStream:
        logger.warning("Client %s now paper trading", client.betting_client.username)
        stream_id = self._increment_stream_id()
        stream = SimulatedOrderStream(
            flumine=self.flumine,
            stream_id=stream_id,
            conflate_ms=conflate_ms,
            streaming_timeout=streaming_timeout,
            client=client,
            custom=True,
        )
        self._streams.append(stream)
        return stream

    def add_betdaq_order_polling(
        self,
        client: BaseClient,
        streaming_timeout: float = 0.25,
    ) -> BetdaqOrderPolling:
        stream_id = self._increment_stream_id()
        stream = BetdaqOrderPolling(
            flumine=self.flumine,
            stream_id=stream_id,
            client=client,
            streaming_timeout=streaming_timeout,
        )
        self._streams.append(stream)
        return stream

    """ custom stream """

    def add_custom_stream(self, stream):
        stream.stream_id = self._increment_stream_id()
        self._streams.append(stream)
        return stream

    def start(self) -> None:
        if not self.flumine.SIMULATED:
            logger.info("Starting streams..")
            for stream in self:
                stream.start()
                # wait for successful start
                while not stream.custom and not stream.stream_running:
                    time.sleep(0.25)
                time.sleep(0.5)  # prevent an SSL lock

    def stop(self) -> None:
        pass

    def _increment_stream_id(self) -> int:
        self._stream_id += int(1e4)
        return self._stream_id

    def __iter__(self) -> Iterator[Union[MarketStream, DataStream, HistoricalStream]]:
        return iter(self._streams)

    def __len__(self) -> int:
        return len(self._streams)
