from typing import Protocol


class ReferenceResolver(Protocol):
    def resolve(self, value: str, context: object):
        pass


class ConfigResolver:
    def resolve(self, value: str, context: object):
        parts = value.split(".")
        resolved = context
        for part in parts: resolved = getattr(resolved, part)
        return resolved


class LiteralResolver:
    def resolve(self, value: str, context: object) -> str:
        return value
