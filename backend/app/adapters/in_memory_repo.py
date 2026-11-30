from app.domain.entities import Delivery
from app.ports.repositories import IDeliveryRepository


class InMemoryDeliveryRepository(IDeliveryRepository):
    def __init__(self) -> None:
        self._by_id: dict[str, Delivery] = {}

    def list_all(self) -> list[Delivery]:
        return list(self._by_id.values())

    def get_by_id(self, delivery_id: str) -> Delivery | None:
        return self._by_id.get(delivery_id)

    def replace_all(self, deliveries: list[Delivery]) -> None:
        self._by_id = {d.id: d for d in deliveries}