"""Business letter format with addresses, salutation, body, closing, and signature."""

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
    placed: set[str] = set()

    org = persona.organization or "Professional Services Inc."
    sender_location = persona.location or "New York, NY"

    # --- Sender Address Block ---
    builder.add_text(f"{persona.name}\n")
    if persona.role:
        builder.add_text(f"{persona.role}\n")
    builder.add_text(f"{org}\n")

    if "address" in entities or "street_address" in entities:
        addr_key = "address" if "address" in entities else "street_address"
        _add(builder, entities, addr_key, regulation, category)
        placed.add(addr_key)
        builder.add_text("\n")
    else:
        builder.add_text(f"123 Business Avenue\n")
        builder.add_text(f"{sender_location}\n")

    # Phone/email in letterhead
    for k in ("phone_number", "phone"):
        if k in entities:
            builder.add_text("Tel: ")
            _add(builder, entities, k, regulation, category)
            placed.add(k)
            builder.add_text("\n")
            break

    for k in ("email", "email_address"):
        if k in entities:
            builder.add_text("Email: ")
            _add(builder, entities, k, regulation, category)
            placed.add(k)
            builder.add_text("\n")
            break

    builder.add_text("\n")

    # --- Date ---
    builder.add_text(f"{date_from_scene(scene)}\n\n")

    # --- Recipient Address Block ---
    recipient_name = None
    for k in ("person_name", "full_name"):
        if k in entities:
            recipient_name = k
            break

    if recipient_name:
        _add(builder, entities, recipient_name, regulation, category)
        placed.add(recipient_name)
        builder.add_text("\n")
    else:
        builder.add_text("Valued Client\n")

    for k in ("company_name", "organization"):
        if k in entities and k not in placed:
            _add(builder, entities, k, regulation, category)
            placed.add(k)
            builder.add_text("\n")
            break

    builder.add_text("\n")

    # --- Salutation ---
    if recipient_name and recipient_name in entities:
        greeting_name = entities[recipient_name].split()[0]
        builder.add_text(f"Dear {greeting_name},\n\n")
    else:
        builder.add_text("Dear Sir or Madam,\n\n")

    # --- Subject Line ---
    builder.add_text(f"RE: {scene.title}\n\n")

    # --- Body Paragraph 1 ---
    context = strip_trailing_period(setting.context)
    builder.add_text(
        f"I am writing to you in connection with {context}. "
        f"On behalf of {org}, I wanted to provide you with the relevant details "
        f"and ensure all records are current and accurate.\n\n"
    )

    # --- Body Paragraph 2 - Entities ---
    remaining = {k: v for k, v in entities.items() if k not in placed}

    if remaining:
        builder.add_text(
            "For your reference, please find the following information "
            "pertaining to your account:\n\n"
        )
        for key, value in remaining.items():
            label = key.replace("_", " ").title()
            builder.add_text(f"    {label}: ")
            builder.add_entity(value, key, regulation, _sensitivity(key), category)
            placed.add(key)
            builder.add_text("\n")
        builder.add_text("\n")

    # --- Body Paragraph 3 ---
    builder.add_text(
        "Please review the above information carefully and notify our office "
        "immediately if any corrections are required. This correspondence and "
        "all enclosed information are strictly confidential and intended solely "
        "for the named recipient.\n\n"
    )

    # --- Body Paragraph 4 ---
    builder.add_text(
        "We appreciate your continued trust and look forward to serving you. "
        "Should you have any questions or require further assistance, please do "
        "not hesitate to contact our office at your earliest convenience.\n\n"
    )

    # --- Closing ---
    builder.add_text("Sincerely,\n\n\n")
    builder.add_text(f"{persona.name}\n")
    if persona.role:
        builder.add_text(f"{persona.role}\n")
    if persona.department:
        builder.add_text(f"{persona.department}\n")
    builder.add_text(f"{org}\n")
