"""Internal memo format with TO/FROM/DATE/RE headers and body paragraphs."""

from src.annotated_builder import AnnotatedBuilder
from src.formats.utils import date_from_scene, strip_trailing_period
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


def _sensitivity(entity_type: str) -> str:
    return SENSITIVITY_MAP.get(entity_type, "medium")


def _add(builder: AnnotatedBuilder, entities: dict[str, str], key: str,
         regulation: str, category: str) -> bool:
    if key in entities:
        builder.add_entity(entities[key], key, regulation, _sensitivity(key), category)
        return True
    return False


def build_document(builder: AnnotatedBuilder, scene: Scene, entities: dict[str, str],
                   regulation: str, category: str) -> None:
    persona = scene.persona
    setting = scene.setting

    # --- MEMO HEADER ---
    builder.add_text("=" * 60 + "\n")
    builder.add_text("                     INTERNAL MEMORANDUM\n")
    builder.add_text("=" * 60 + "\n\n")

    # TO line
    builder.add_text("TO:      ")
    if "person_name" in entities:
        _add(builder, entities, "person_name", regulation, category)
    elif "full_name" in entities:
        _add(builder, entities, "full_name", regulation, category)
    else:
        dept = persona.department or "All Staff"
        builder.add_text(dept)
    builder.add_text("\n")

    # FROM line
    builder.add_text(f"FROM:    {persona.name}")
    if persona.role:
        builder.add_text(f", {persona.role}")
    builder.add_text("\n")

    # DATE line
    builder.add_text(f"DATE:    {date_from_scene(scene)}\n")

    # RE line
    builder.add_text(f"RE:      {scene.title}\n")

    builder.add_text("\n" + "-" * 60 + "\n\n")

    # --- BODY ---
    # Track which entities have been placed
    placed: set[str] = set()
    if "person_name" in entities:
        placed.add("person_name")
    if "full_name" in entities:
        placed.add("full_name")

    remaining = [(k, v) for k, v in entities.items() if k not in placed]

    # Paragraph 1 - Purpose
    context = strip_trailing_period(setting.context)
    builder.add_text(
        f"This memo is to inform you regarding {context}. "
        f"The {persona.department or 'management'} team at "
        f"{persona.organization or 'our organization'} has completed its review "
        f"and the following information is being shared for official purposes.\n\n"
    )

    # Paragraph 2 - Details with entities
    if remaining:
        builder.add_text("Please take note of the following details:\n\n")
        for key, value in remaining:
            label = key.replace("_", " ").title()
            builder.add_text(f"    {label}: ")
            builder.add_entity(value, key, regulation, _sensitivity(key), category)
            builder.add_text("\n")
        builder.add_text("\n")

    # Paragraph 3 - Action items
    builder.add_text(
        "This information is classified as confidential and should only be shared "
        "with authorized personnel on a need-to-know basis. Please ensure that "
        "all records are stored securely and in compliance with applicable "
        f"regulatory requirements ({regulation}).\n\n"
    )

    # Paragraph 4 - Closing
    builder.add_text(
        "If you have any questions or require clarification, please contact "
        f"the {persona.department or 'administrative'} office directly. "
        "A follow-up meeting will be scheduled to discuss the next steps.\n\n"
    )

    builder.add_text(f"Regards,\n{persona.name}\n")
    if persona.role:
        builder.add_text(f"{persona.role}\n")
    if persona.organization:
        builder.add_text(f"{persona.organization}\n")
