import time
import threading
import logging
from typing import Callable, Optional
from betdaq import BetdaqError
from betfairlightweight import BetfairError, filters, exceptions

from . import config
from .events import events
from .utils import chunks
from .clients import VenueType

logger = logging.getLogger(__name__)


class BackgroundWorker(threading.Thread):
    def __init__(
        self,
        flumine,
        function: Callable,
        interval: Optional[int],
        func_args: tuple = None,
        func_kwargs: dict = None,
        start_delay: int = 0,
        context: dict = None,
        name: str = None,
        **kwargs,
    ):
        name = name or function.__name__
        threading.Thread.__init__(self, daemon=True, name=name, **kwargs)
        self.flumine = flumine
        self.function = function
        self.interval = interval
        self.func_args = func_args if func_args is not None else []
        self.func_kwargs = func_kwargs if func_kwargs is not None else {}
        self.start_delay = start_delay
        self.context = context or {}
        self._running = False

    def run(self) -> None:
        logger.info(
            "BackgroundWorker %s starting",
            self.name,
            extra={
                "worker_name": self.name,
                "function": self.function,
                "context": self.context,
                "start_delay": self.start_delay,
                "interval": self.interval,
                "func_args": self.func_args,
                "func_kwargs": self.func_kwargs,
            },
        )
        time.sleep(self.start_delay)
        self._running = True
        while self._running:
            logger.debug(
                "BackgroundWorker %s executing",
                self.name,
                extra={
                    "worker_name": self.name,
                    "function": self.function,
                    "context": self.context,
                },
            )
            try:
                self.function(
                    self.context, self.flumine, *self.func_args, **self.func_kwargs
                )
            except Exception as e:
                logger.error(
                    "Error in BackgroundWorker %s: %s",
                    self.name,
                    e,
                    extra={
                        "worker_name": self.name,
                        "function": self.function,
                        "context": self.context,
                    },
                    exc_info=True,
                )
            if self.interval is None:
                break
            time.sleep(self.interval)

    def shutdown(self, timeout: int = 4) -> None:
        pass


def keep_alive(context: dict, flumine) -> None:
    """Attempt keep alive if required or
    login if keep alive failed
    """
    pass


def poll_market_catalogue(context: dict, flumine) -> None:
    # get betfair client
    pass


def poll_account_balance(context: dict, flumine) -> None:
    pass


def poll_market_closure(context: dict, flumine) -> None:
    pass


def _get_cleared_orders(flumine, betting_client, market_id: str) -> bool:
    pass


def _get_cleared_market(flumine, betting_client, market_id: str) -> bool:
    pass


def betdaq_settled_orders(context: dict, flumine) -> None:
    pass
