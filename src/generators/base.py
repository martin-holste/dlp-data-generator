from abc import ABC, abstractmethod

from faker import Faker

from src.annotated_builder import AnnotatedBuilder
from src.entities.base import EntityFactory
from src.models import GeneratedDocument, Scene


class BaseGenerator(ABC):
    def __init__(self, fake: Faker):
        self.fake = fake

    @abstractmethod
    def get_entity_factories(self) -> list[EntityFactory]:
        """Return entity factories for this generator's category."""
        ...

    def generate_entities(self, scene: Scene) -> dict[str, str]:
        """Generate synthetic values for all entities in a scene."""
        factories = self.get_entity_factories()
        entities: dict[str, str] = {}
        for entity_spec in scene.entities_to_include:
            entity_type = entity_spec.type
            for factory in factories:
                if entity_type in factory.supported_types():
                    entities[entity_type] = factory.generate(entity_type)
                    break
        return entities

    def get_format_builder(self, format_name: str):
        """Get the build_document function for a given format."""
        format_map = {
            "eml": "src.formats.email_format",
            "csv": "src.formats.csv_format",
            "txt": None,  # determined by document_type
            "docx": "src.formats.docx_format",
            "xlsx": "src.formats.xlsx_format",
        }
        doc_type_map = {
            "memo": "src.formats.memo_format",
            "chat": "src.formats.chat_format",
            "medical_record": "src.formats.medical_record",
            "financial_report": "src.formats.financial_report",
            "letter": "src.formats.letter_format",
            "log": "src.formats.log_format",
            "json_api": "src.formats.json_api_format",
            "email": "src.formats.email_format",
        }

        module_name = format_map.get(format_name)
        if module_name is None:
            module_name = doc_type_map.get(format_name)
        if module_name is None:
            module_name = "src.formats.memo_format"

        import importlib
        module = importlib.import_module(module_name)
        return module.build_document

    def resolve_format_module(self, scene: Scene) -> str:
        """Determine which format module to use based on scene settings."""
        fmt = scene.setting.format
        doc_type = scene.setting.document_type

        if fmt in ("docx", "xlsx", "eml", "csv"):
            return fmt
        return doc_type

    def generate(self, scene: Scene) -> GeneratedDocument:
        """Generate a document from a scene definition."""
        entities = self.generate_entities(scene)
        regulation = scene.regulations[0] if scene.regulations else ""
        category = scene.category

        builder = AnnotatedBuilder()
        format_key = self.resolve_format_module(scene)
        build_fn = self.get_format_builder(format_key)

        binary_content = None
        extracted_text = None

        if scene.setting.format in ("docx", "xlsx"):
            binary_content = build_fn(builder, scene, entities, regulation, category)
            extracted_text, annotations = builder.build()
            text = extracted_text
        else:
            build_fn(builder, scene, entities, regulation, category)
            text, annotations = builder.build()

        return GeneratedDocument(
            document_id=scene.scene_id,
            scene=scene,
            text=text,
            annotations=annotations,
            binary_content=binary_content,
            extracted_text=extracted_text,
        )
