from abc import ABC, abstractmethod

from app.domain.entities import Delivery, ReplyDraft


class IReplyDrafter(ABC):
    @abstractmethod
    def draft(self, delivery: Delivery, tone: str = "neutral") -> ReplyDraft:
        ...