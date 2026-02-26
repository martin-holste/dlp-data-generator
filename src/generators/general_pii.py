from faker import Faker

from src.entities.base import EntityFactory
from src.entities.pii_entities import PIIEntityFactory
from src.generators.base import BaseGenerator


class GeneralPIIGenerator(BaseGenerator):
    def __init__(self, fake: Faker):
        super().__init__(fake)

    def get_entity_factories(self) -> list[EntityFactory]:
        return [PIIEntityFactory(self.fake)]
