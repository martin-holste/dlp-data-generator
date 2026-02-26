from faker import Faker

from src.entities.base import EntityFactory
from src.entities.pii_entities import PIIEntityFactory
from src.entities.us_entities import USEntityFactory
from src.entities.uk_entities import UKEntityFactory
from src.entities.france_entities import FranceEntityFactory
from src.entities.germany_entities import GermanyEntityFactory
from src.entities.japan_entities import JapanEntityFactory
from src.entities.china_entities import ChinaEntityFactory
from src.entities.india_entities import IndiaEntityFactory
from src.generators.base import BaseGenerator

COUNTRY_FACTORY_MAP = {
    "us_pii": USEntityFactory,
    "uk_pii": UKEntityFactory,
    "france_pii": FranceEntityFactory,
    "germany_pii": GermanyEntityFactory,
    "japan_pii": JapanEntityFactory,
    "china_pii": ChinaEntityFactory,
    "india_pii": IndiaEntityFactory,
}


class CountryPIIGenerator(BaseGenerator):
    def __init__(self, fake: Faker, country_category: str):
        super().__init__(fake)
        self.country_category = country_category

    def get_entity_factories(self) -> list[EntityFactory]:
        factories: list[EntityFactory] = [PIIEntityFactory(self.fake)]
        country_cls = COUNTRY_FACTORY_MAP.get(self.country_category)
        if country_cls:
            factories.append(country_cls(self.fake))
        return factories
