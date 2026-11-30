from app.adapters.csv_parser import parse_deliveries_csv
from app.ports.repositories import IDeliveryRepository


class IngestService:
    def __init__(self, repo: IDeliveryRepository):
        self._repo = repo

    def ingest_csv(self, content: str | bytes) -> int:
        deliveries = parse_deliveries_csv(content)
        self._repo.replace_all(deliveries)
        return len(deliveries)

    def load_deliveries(self, deliveries) -> int:
        self._repo.replace_all(deliveries)
        return len(deliveries)