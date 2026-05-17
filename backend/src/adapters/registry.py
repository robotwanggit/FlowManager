from __future__ import annotations

from adapters.models import AdapterCapability


class AdapterRegistry:
    def __init__(self) -> None:
        self._adapters: dict[tuple[str, str], AdapterCapability] = {}

    def register(self, adapter: AdapterCapability) -> None:
        self._adapters[(adapter.name, adapter.version)] = adapter

    def get(self, name: str, version: str) -> AdapterCapability | None:
        return self._adapters.get((name, version))

    def to_document(self) -> dict[str, object]:
        return {
            "adapters": [
                adapter.to_document()
                for _, adapter in sorted(
                    self._adapters.items(), key=lambda item: item[0]
                )
            ]
        }
