from faker import Faker

from src.entities.base import EntityFactory
from src.entities.pii_entities import PIIEntityFactory
from src.entities.financial_entities import FinancialEntityFactory
from src.entities.us_entities import USEntityFactory
from src.generators.base import BaseGenerator


class SOXGLBAGenerator(BaseGenerator):
    def __init__(self, fake: Faker):
        super().__init__(fake)

    def get_entity_factories(self) -> list[EntityFactory]:
        return [
            FinancialEntityFactory(self.fake),
            PIIEntityFactory(self.fake),
            USEntityFactory(self.fake),
        ]
