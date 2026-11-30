from abc import ABC, abstractmethod

from app.domain.entities import Delivery


class IDeliveryRepository(ABC):
    @abstractmethod
    def list_all(self) -> list[Delivery]:
        ...

    @abstractmethod
    def get_by_id(self, delivery_id: str) -> Delivery | None:
        ...

    @abstractmethod
    def replace_all(self, deliveries: list[Delivery]) -> None:
        ...