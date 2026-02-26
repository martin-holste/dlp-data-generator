from abc import ABC, abstractmethod

from faker import Faker


class EntityFactory(ABC):
    def __init__(self, fake: Faker):
        self.fake = fake

    @abstractmethod
    def generate(self, entity_type: str) -> str:
        """Generate a synthetic value for the given entity type."""
        ...

    def supported_types(self) -> list[str]:
        """Return list of entity types this factory can generate."""
        return []
