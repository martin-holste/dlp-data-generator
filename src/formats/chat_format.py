"""Slack/Teams style chat transcript format."""

import random

from src.annotated_builder import AnnotatedBuilder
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

# Pre/post context phrases for weaving entities into chat messages
ENTITY_INTROS = {
    "ssn": "their SSN is ",
    "social_security_number": "Social Security Number: ",
    "credit_card": "the card number is ",
    "credit_card_number": "credit card ending in... actually the full number is ",
    "bank_account": "bank account: ",
    "bank_account_number": "the account number is ",
    "routing_number": "routing number: ",
    "password": "the password is ",
    "passport_number": "passport number: ",
    "driver_license": "DL number: ",
    "drivers_license_number": "driver's license: ",
    "tax_id": "tax ID: ",
    "date_of_birth": "DOB is ",
    "dob": "date of birth: ",
    "phone_number": "you can reach them at ",
    "phone": "phone: ",
    "email": "email them at ",
    "email_address": "their email is ",
    "address": "the address is ",
    "street_address": "they're at ",
    "ip_address": "connecting from IP ",
    "person_name": "the person is ",
    "full_name": "the name is ",
    "first_name": "first name: ",
    "last_name": "last name: ",
    "medical_record_number": "MRN: ",
    "health_insurance_id": "insurance ID: ",
    "organization": "the company is ",
    "company_name": "company: ",
}


def _sensitivity(entity_type: str) -> str:
    return SENSITIVITY_MAP.get(entity_type, "medium")


def _username(name: str) -> str:
    """Convert a display name to a chat username."""
    parts = name.lower().split()
    if len(parts) >= 2:
        return f"{parts[0]}.{parts[1]}"
    return parts[0] if parts else "user"


def build_document(builder: AnnotatedBuilder, scene: Scene, entities: dict[str, str],
                   regulation: str, category: str) -> None:
    persona = scene.persona
    setting = scene.setting

    # Define chat participants
    user1 = _username(persona.name)
    other_names = ["sarah.connor", "mike.zhang", "priya.patel"]
    random.shuffle(other_names)
    user2 = other_names[0]
    user3 = other_names[1]
    participants = [user1, user2, user3]

    # Channel name from scene — truncate at word boundary
    raw_channel = scene.title.lower().replace(" ", "-")
    if len(raw_channel) > 50:
        raw_channel = raw_channel[:50].rsplit("-", 1)[0]
    channel_name = raw_channel

    # Header
    builder.add_text(f"# #{channel_name}\n")
    builder.add_text(f"# Topic: {setting.context}\n")
    builder.add_text("---\n\n")

    entity_keys = list(entities.keys())
    msg_idx = 0
    base_hour = 9
    base_minute = 15

    # Opening message
    timestamp = f"{base_hour:02d}:{base_minute + msg_idx * 3:02d}"
    builder.add_text(f"[{timestamp}] {user2}: Hey, do you have the details for {scene.title.lower()}? I need to update the records.\n\n")
    msg_idx += 1

    # Response with context
    timestamp = f"{base_hour:02d}:{base_minute + msg_idx * 3:02d}"
    builder.add_text(f"[{timestamp}] {user1}: Yeah, let me pull that up. One sec.\n\n")
    msg_idx += 1

    # Messages containing entities
    for i, key in enumerate(entity_keys):
        speaker = participants[i % len(participants)]
        minute = base_minute + msg_idx * 3
        hour = base_hour + minute // 60
        minute = minute % 60
        timestamp = f"{hour:02d}:{minute:02d}"

        intro = ENTITY_INTROS.get(key, f"the {key.replace('_', ' ')} is ")

        builder.add_text(f"[{timestamp}] {speaker}: ")

        # Vary the message style
        style = i % 4
        if style == 0:
            builder.add_text(f"Got it - {intro}")
            builder.add_entity(entities[key], key, regulation, _sensitivity(key), category)
            builder.add_text("\n\n")
        elif style == 1:
            builder.add_text(f"Sure, {intro}")
            builder.add_entity(entities[key], key, regulation, _sensitivity(key), category)
            builder.add_text(". Let me know if you need anything else.\n\n")
        elif style == 2:
            builder.add_text(f"Here you go: {intro}")
            builder.add_entity(entities[key], key, regulation, _sensitivity(key), category)
            builder.add_text("\n\n")
        else:
            builder.add_text(f"Just confirmed, {intro}")
            builder.add_entity(entities[key], key, regulation, _sensitivity(key), category)
            builder.add_text(". Double-checked that.\n\n")

        msg_idx += 1

    # Acknowledgement message
    minute = base_minute + msg_idx * 3
    hour = base_hour + minute // 60
    minute = minute % 60
    timestamp = f"{hour:02d}:{minute:02d}"
    builder.add_text(f"[{timestamp}] {user2}: Perfect, got everything. I'll update the system now.\n\n")
    msg_idx += 1

    # Reminder about sensitivity
    minute = base_minute + msg_idx * 3
    hour = base_hour + minute // 60
    minute = minute % 60
    timestamp = f"{hour:02d}:{minute:02d}"
    builder.add_text(
        f"[{timestamp}] {user3}: Heads up - remember this info is sensitive. "
        f"Probably shouldn't be sharing it in chat. Let's use the secure portal next time.\n\n"
    )
    msg_idx += 1

    # Final message
    minute = base_minute + msg_idx * 3
    hour = base_hour + minute // 60
    minute = minute % 60
    timestamp = f"{hour:02d}:{minute:02d}"
    builder.add_text(f"[{timestamp}] {user1}: Good point. Will do.\n")
