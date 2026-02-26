from faker import Faker

from src.entities.base import EntityFactory
from src.entities.pii_entities import PIIEntityFactory
from src.entities.pci_entities import PciEntityFactory
from src.generators.base import BaseGenerator


class PCIGenerator(BaseGenerator):
    def __init__(self, fake: Faker):
        super().__init__(fake)

    def get_entity_factories(self) -> list[EntityFactory]:
        return [PciEntityFactory(self.fake), PIIEntityFactory(self.fake)]
