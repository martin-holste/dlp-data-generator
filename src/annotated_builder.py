from src.models import Annotation


class AnnotatedBuilder:
    """Builds text content while tracking entity positions."""

    def __init__(self):
        self._parts: list[str] = []
        self._annotations: list[Annotation] = []
        self._offset: int = 0

    def add_text(self, text: str) -> "AnnotatedBuilder":
        self._parts.append(text)
        self._offset += len(text)
        return self

    def add_entity(
        self,
        value: str,
        entity_type: str,
        regulation: str,
        sensitivity: str,
        category: str = "",
    ) -> "AnnotatedBuilder":
        start = self._offset
        self._parts.append(value)
        self._offset += len(value)
        self._annotations.append(
            Annotation(
                entity_type=entity_type,
                value=value,
                start=start,
                end=self._offset,
                regulation=regulation,
                sensitivity=sensitivity,
                category=category,
            )
        )
        return self

    def build(self) -> tuple[str, list[Annotation]]:
        return "".join(self._parts), list(self._annotations)

    @property
    def offset(self) -> int:
        return self._offset
