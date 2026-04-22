import time
import requests
from typing import Optional

from .baseexecution import BaseExecution
from .. import config
from ..clients.clients import VenueType
from ..order.orderpackage import BaseOrderPackage, OrderPackageType


class SimulatedExecution(BaseExecution):
    VENUE = VenueType.SIMULATED

    def handler(self, order_package: BaseOrderPackage) -> None:
        """Only uses _thread_pool if paper_trade"""
        if order_package.package_type == OrderPackageType.PLACE:
            func = self.execute_place
        elif order_package.package_type == OrderPackageType.CANCEL:
            func = self.execute_cancel
        elif order_package.package_type == OrderPackageType.UPDATE:
            func = self.execute_update
        elif order_package.package_type == OrderPackageType.REPLACE:
            func = self.execute_replace
        else:
            raise NotImplementedError()

        if order_package.client.paper_trade:
            self._thread_pool.submit(func, order_package, None)
        else:
            func(order_package, http_session=None)

    def execute_place(
        self, order_package, http_session: Optional[requests.Session]
    ) -> None:
        pass

    def execute_cancel(
        self, order_package, http_session: Optional[requests.Session]
    ) -> None:
        pass

    def execute_update(
        self, order_package, http_session: Optional[requests.Session]
    ) -> None:
        pass

    def execute_replace(
        self, order_package, http_session: Optional[requests.Session]
    ) -> None:
        pass
