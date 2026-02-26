"""JSON API response format. Produces text that looks like a JSON payload with entities in field values."""

from src.annotated_builder import AnnotatedBuilder
from src.formats.utils import datetime_from_scene
from src.models import Scene

SENSITIVITY_MAP = {
    "ssn": "high",
    "social_security_number": "high",
    "credit_card": "high",
    "credit_card_number": "high",
    "bank_account": "high",
    "bank_account_number": "high",
    "routing_number": "high",
    "password": "high",
    "passport_number": "high",
    "driver_license": "high",
    "drivers_license_number": "high",
    "tax_id": "high",
    "medical_record_number": "high",
    "health_insurance_id": "high",
    "date_of_birth": "medium",
    "dob": "medium",
    "phone_number": "medium",
    "phone": "medium",
    "email": "medium",
    "email_address": "medium",
    "address": "medium",
    "street_address": "medium",
    "ip_address": "medium",
    "person_name": "low",
    "full_name": "low",
    "first_name": "low",
    "last_name": "low",
    "organization": "low",
    "company_name": "low",
    "job_title": "low",
}

# Map entity types to JSON field names
FIELD_NAMES: dict[str, str] = {
    "person_name": "name",
    "full_name": "full_name",
    "first_name": "first_name",
    "last_name": "last_name",
    "email": "email",
    "email_address": "email_address",
    "phone_number": "phone_number",
    "phone": "phone",
    "ssn": "ssn",
    "social_security_number": "social_security_number",
    "credit_card": "credit_card_number",
    "credit_card_number": "credit_card_number",
    "bank_account": "bank_account",
    "bank_account_number": "bank_account_number",
    "routing_number": "routing_number",
    "address": "address",
    "street_address": "street_address",
    "date_of_birth": "date_of_birth",
    "dob": "date_of_birth",
    "ip_address": "ip_address",
    "password": "password",
    "passport_number": "passport_number",
    "driver_license": "drivers_license",
    "drivers_license_number": "drivers_license_number",
    "tax_id": "tax_id",
    "medical_record_number": "medical_record_number",
    "health_insurance_id": "health_insurance_id",
    "organization": "organization",
    "company_name": "company_name",
    "job_title": "job_title",
}


def _sensitivity(entity_type: str) -> str:
    return SENSITIVITY_MAP.get(entity_type, "medium")


def _json_field_name(entity_type: str) -> str:
    return FIELD_NAMES.get(entity_type, entity_type)


def build_document(builder: AnnotatedBuilder, scene: Scene, entities: dict[str, str],
                   regulation: str, category: str) -> None:
    persona = scene.persona
    setting = scene.setting
    entity_keys = list(entities.keys())

    ts = datetime_from_scene(scene)

    # API response envelope
    builder.add_text("{\n")
    builder.add_text('  "api_version": "2.1",\n')
    builder.add_text('  "status": "success",\n')
    builder.add_text('  "request_id": "req-a7f3b2c1-4e89-4d12-b5a6-9c8d7e6f5a4b",\n')
    builder.add_text(f'  "endpoint": "/api/v2/records/{scene.scene_id}",\n')
    builder.add_text(f'  "timestamp": "{ts}",\n')

    # Metadata section
    builder.add_text('  "metadata": {\n')
    builder.add_text(f'    "source": "{persona.organization or "internal-system"}",\n')
    builder.add_text(f'    "category": "{category}",\n')
    builder.add_text(f'    "context": "{setting.context}",\n')
    builder.add_text(f'    "processed_by": "{persona.name}"\n')
    builder.add_text("  },\n")

    # Data section with entities
    builder.add_text('  "data": {\n')
    builder.add_text(f'    "record_type": "{scene.title}",\n')

    for i, key in enumerate(entity_keys):
        field_name = _json_field_name(key)
        is_last = i == len(entity_keys) - 1

        builder.add_text(f'    "{field_name}": "')
        builder.add_entity(entities[key], key, regulation, _sensitivity(key), category)

        if is_last:
            builder.add_text('"\n')
        else:
            builder.add_text('",\n')

    builder.add_text("  },\n")

    # Audit trail section
    builder.add_text('  "audit": {\n')
    builder.add_text(f'    "created_at": "{ts}",\n')
    builder.add_text(f'    "created_by": "{persona.name}",\n')
    builder.add_text(f'    "department": "{persona.department or "general"}",\n')
    builder.add_text(f'    "regulation": "{regulation}",\n')
    builder.add_text(f'    "classification": "confidential",\n')
    builder.add_text('    "retention_days": 365\n')
    builder.add_text("  }\n")

    builder.add_text("}\n")
