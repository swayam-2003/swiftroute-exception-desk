import os
import urllib.error
import urllib.request

from app.adapters.template_drafter import TemplateReplyDrafter
from app.domain.entities import Delivery, ReplyDraft
from app.ports.drafter import IReplyDrafter


class LlmReplyDrafter(IReplyDrafter):
    """Optional tone polish via OpenAI-compatible API; falls back to templates."""

    def __init__(self, fallback: IReplyDrafter | None = None):
        self._fallback = fallback or TemplateReplyDrafter()

    def draft(self, delivery: Delivery, tone: str = "neutral") -> ReplyDraft:
        base = self._fallback.draft(delivery, tone)
        api_key = os.environ.get("OPENAI_API_KEY", "").strip()
        if not api_key:
            return base
        try:
            polished = self._polish(base.text, tone, api_key)
            if polished:
                return ReplyDraft(delivery_id=delivery.id, text=polished, tone=tone)
        except (urllib.error.URLError, TimeoutError, ValueError):
            pass
        return base

    def _polish(self, text: str, tone: str, api_key: str) -> str | None:
        import json

        base_url = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
        model = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
        payload = {
            "model": model,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "Rewrite the customer email for clarity. "
                        "Do not add new facts, dates, or tracking numbers."
                    ),
                },
                {"role": "user", "content": text},
            ],
            "max_tokens": 300,
        }
        req = urllib.request.Request(
            f"{base_url}/chat/completions",
            data=json.dumps(payload).encode(),
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=8) as resp:
            body = json.loads(resp.read().decode())
        choice = body["choices"][0]["message"]["content"]
        return choice.strip() if choice else None