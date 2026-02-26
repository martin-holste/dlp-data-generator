"""RFC 2822 style .eml email format."""

import re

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
    """Add an entity if present. Returns True if added."""
    if key in entities:
        builder.add_entity(entities[key], key, regulation, _sensitivity(key), category)
        return True
    return False


def build_document(builder: AnnotatedBuilder, scene: Scene, entities: dict[str, str],
                   regulation: str, category: str) -> None:
    persona = scene.persona
    setting = scene.setting

    # Derive email-like addresses from persona info
    sender_name = persona.name
    sender_org = persona.organization or "company.com"
    org_domain = re.sub(r"[^a-z0-9-]", "", sender_org.lower().replace(" ", "")) + ".com"

    # --- RFC 2822 Headers ---
    builder.add_text("From: ")
    if "email" in entities or "email_address" in entities:
        email_key = "email" if "email" in entities else "email_address"
        builder.add_text(f"{sender_name} <")
        _add(builder, entities, email_key, regulation, category)
        builder.add_text(">\n")
    else:
        builder.add_text(f"{sender_name} <{sender_name.lower().replace(' ', '.')}@{org_domain}>\n")

    builder.add_text("To: ")
    if "person_name" in entities:
        _add(builder, entities, "person_name", regulation, category)
        builder.add_text(f" <recipient@{org_domain}>\n")
    elif "full_name" in entities:
        _add(builder, entities, "full_name", regulation, category)
        builder.add_text(f" <recipient@{org_domain}>\n")
    else:
        builder.add_text(f"team@{org_domain}\n")

    builder.add_text(f"Subject: {scene.title}\n")
    builder.add_text(f"Date: {date_from_scene(scene)}\n")
    builder.add_text("MIME-Version: 1.0\n")
    builder.add_text("Content-Type: text/plain; charset=\"UTF-8\"\n")
    builder.add_text("\n")

    # --- Body ---
    # Collect remaining entities not yet used
    used_keys: set[str] = set()
    if "email" in entities or "email_address" in entities:
        used_keys.add("email" if "email" in entities else "email_address")
    if "person_name" in entities:
        used_keys.add("person_name")
    if "full_name" in entities:
        used_keys.add("full_name")

    remaining = {k: v for k, v in entities.items() if k not in used_keys}
    remaining_keys = list(remaining.keys())

    # Paragraph 1 - Introduction
    role_desc = persona.role or "team member"
    dept_desc = persona.department or "our department"
    context = strip_trailing_period(setting.context)
    builder.add_text(
        f"Hi,\n\nI am writing regarding {context}. "
        f"As {role_desc} in {dept_desc} at {persona.organization or 'our organization'}, "
        f"I wanted to share some important details that require your attention.\n\n"
    )

    # Paragraph 2 - First batch of entities
    mid = len(remaining_keys) // 2 if remaining_keys else 0
    first_batch = remaining_keys[:mid] if mid > 0 else remaining_keys
    second_batch = remaining_keys[mid:] if mid > 0 else []

    if first_batch:
        builder.add_text("For your records, please note the following information:\n")
        for key in first_batch:
            label = key.replace("_", " ").title()
            builder.add_text(f"  - {label}: ")
            _add(builder, remaining, key, regulation, category)
            builder.add_text("\n")
        builder.add_text("\n")
    else:
        builder.add_text(
            "I have reviewed the current status and everything appears to be in order. "
            "Please let me know if you have any questions about the details.\n\n"
        )

    # Paragraph 3 - Context and second batch
    builder.add_text(
        "I would like to confirm the following additional details "
        "related to this matter"
    )
    if persona.location:
        builder.add_text(f" at our {persona.location} office")
    builder.add_text(":\n")

    if second_batch:
        for key in second_batch:
            label = key.replace("_", " ").title()
            builder.add_text(f"  - {label}: ")
            _add(builder, remaining, key, regulation, category)
            builder.add_text("\n")
        builder.add_text("\n")
    else:
        builder.add_text("  All records have been verified and are up to date.\n\n")

    # Paragraph 4 - Closing
    builder.add_text(
        "Please review the above and confirm receipt. If any corrections are needed, "
        "do not hesitate to reach out. This information is confidential and should be "
        "handled in accordance with our data protection policies.\n\n"
    )

    # Paragraph 5 - Signature
    builder.add_text("Best regards,\n")
    builder.add_text(f"{sender_name}\n")
    if persona.role:
        builder.add_text(f"{persona.role}")
        if persona.department:
            builder.add_text(f", {persona.department}")
        builder.add_text("\n")
    if persona.organization:
        builder.add_text(f"{persona.organization}\n")
