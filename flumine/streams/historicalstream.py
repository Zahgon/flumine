import logging
import datetime
import smart_open
from typing import Optional
from betfairlightweight.streaming import StreamListener, HistoricalGeneratorStream
from betfairlightweight.streaming.stream import MarketStream, RaceStream, CricketStream
from betfairlightweight.streaming.cache import (
    MarketBookCache,
    RaceCache,
    CricketMatchCache,
)
from betfairlightweight.resources.baseresource import BaseResource
from betfairlightweight.compat import json

from .basestream import BaseStream
from ..exceptions import ListenerError
from ..utils import create_time

logger = logging.getLogger(__name__)


class FlumineMarketStream(MarketStream):
    """
    Custom bflw stream to speed up processing
    by limiting to inplay/not inplay or limited
    seconds to start.
    `_process` updated to not call `on_process`
    which reduces some function calls.
    """

    def __init__(self, *args, **kwargs):
        super(FlumineMarketStream, self).__init__(*args, **kwargs)
        self.inplay_publish_times = {}

    def _process(self, data: list, publish_time: int) -> bool:
        pass


class FlumineRaceStream(RaceStream):
    """
    `_process` updated to not call `on_process`
    which reduces some function calls.
    """

    def _process(self, race_updates: list, publish_time: int) -> bool:
        pass


class FlumineCricketStream(CricketStream):
    """
    `_process` updated to not call `on_process`
    which reduces some function calls.
    """

    def _process(self, cricket_changes: list, publish_time: int) -> bool:
        pass


class HistoricListener(StreamListener):
    """
    Custom listener to restrict processing by
    inplay or seconds_to_start.
    """

    def __init__(
        self,
        inplay: Optional[bool] = None,
        seconds_to_start: Optional[float] = None,
        max_inplay_seconds: Optional[float] = None,
        **kwargs,
    ):
        super(HistoricListener, self).__init__(**kwargs)
        self.inplay = inplay
        self.seconds_to_start = seconds_to_start
        self.max_inplay_seconds = max_inplay_seconds

    def _add_stream(self, unique_id: int, operation: str):
        pass

    def on_data(self, raw_data: bytes) -> Optional[bool]:
        pass


class FlumineHistoricalGeneratorStream(HistoricalGeneratorStream):
    """Super fast historical stream"""

    def _read_loop(self) -> dict:
        pass


class HistoricalStream(BaseStream):
    LISTENER = HistoricListener
    MAX_LATENCY = None

    def run(self) -> None:
        pass

    def handle_output(self) -> None:
        pass

    def create_generator(self):
        self._listener.update_clk = (
            False  # do not update clk on updates (not required when simulating)
        )
        stream = FlumineHistoricalGeneratorStream(
            file_path=self.market_filter,
            listener=self._listener,
            operation=self.operation,
            unique_id=self.stream_id,
        )
        return stream.get_generator()
