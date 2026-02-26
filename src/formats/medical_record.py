"""Clinical/medical record note format with standard sections."""

from src.annotated_builder import AnnotatedBuilder
from src.formats.utils import date_from_scene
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
    "mrn": "high",
    "diagnosis_code": "high",
    "medication": "medium",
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
    "patient_name": "medium",
    "provider_name": "low",
    "organization": "low",
    "company_name": "low",
}

# Which entity types belong to which clinical sections
PATIENT_INFO_KEYS = {
    "person_name", "full_name", "patient_name", "first_name", "last_name",
    "date_of_birth", "dob", "ssn", "social_security_number",
    "medical_record_number", "mrn", "health_insurance_id", "health_plan_id",
    "phone_number", "phone", "email", "email_address",
    "address", "street_address",
}

CLINICAL_KEYS = {
    "diagnosis_code", "medication", "provider_name",
    "icd10_diagnosis", "lab_results", "npi", "prescription",
    "procedure_code", "diagnosis",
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

    facility = persona.organization or "Regional Medical Center"
    provider = persona.name

    # --- Document Header ---
    builder.add_text("=" * 60 + "\n")
    builder.add_text(f"  {facility}\n")
    builder.add_text("  CLINICAL NOTE\n")
    builder.add_text("=" * 60 + "\n\n")

    builder.add_text(f"Date of Service: {date_from_scene(scene)}\n")
    builder.add_text(f"Provider: {provider}")
    if persona.role:
        builder.add_text(f", {persona.role}")
    builder.add_text("\n")
    if persona.department:
        builder.add_text(f"Department: {persona.department}\n")
    builder.add_text("\n")

    # --- PATIENT INFORMATION ---
    builder.add_text("-" * 40 + "\n")
    builder.add_text("PATIENT INFORMATION\n")
    builder.add_text("-" * 40 + "\n")

    # Patient name
    name_key = None
    for k in ("patient_name", "person_name", "full_name"):
        if k in entities:
            name_key = k
            break

    builder.add_text("Patient Name: ")
    if name_key:
        _add(builder, entities, name_key, regulation, category)
        placed.add(name_key)
    else:
        builder.add_text(persona.name)
    builder.add_text("\n")

    # Date of birth
    dob_key = None
    for k in ("date_of_birth", "dob"):
        if k in entities:
            dob_key = k
            break
    if dob_key:
        builder.add_text("Date of Birth: ")
        _add(builder, entities, dob_key, regulation, category)
        placed.add(dob_key)
        builder.add_text("\n")

    # MRN
    mrn_key = None
    for k in ("medical_record_number", "mrn"):
        if k in entities:
            mrn_key = k
            break
    if mrn_key:
        builder.add_text("MRN: ")
        _add(builder, entities, mrn_key, regulation, category)
        placed.add(mrn_key)
        builder.add_text("\n")

    # Insurance
    for ins_key in ("health_insurance_id", "health_plan_id"):
        if ins_key in entities and ins_key not in placed:
            builder.add_text("Insurance/Plan ID: ")
            _add(builder, entities, ins_key, regulation, category)
            placed.add(ins_key)
            builder.add_text("\n")
            break

    # SSN
    for ssn_key in ("ssn", "social_security_number"):
        if ssn_key in entities:
            builder.add_text("SSN: ")
            _add(builder, entities, ssn_key, regulation, category)
            placed.add(ssn_key)
            builder.add_text("\n")
            break

    # Contact info
    for k in ("phone_number", "phone"):
        if k in entities:
            builder.add_text("Phone: ")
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

    for k in ("address", "street_address"):
        if k in entities:
            builder.add_text("Address: ")
            _add(builder, entities, k, regulation, category)
            placed.add(k)
            builder.add_text("\n")
            break

    builder.add_text("\n")

    # --- CHIEF COMPLAINT ---
    builder.add_text("-" * 40 + "\n")
    builder.add_text("CHIEF COMPLAINT\n")
    builder.add_text("-" * 40 + "\n")
    builder.add_text(f"{setting.context}\n\n")

    # --- HISTORY OF PRESENT ILLNESS ---
    builder.add_text("-" * 40 + "\n")
    builder.add_text("HISTORY OF PRESENT ILLNESS\n")
    builder.add_text("-" * 40 + "\n")

    patient_ref = "the patient"
    if name_key and name_key in entities:
        patient_ref = entities[name_key].split()[0]

    builder.add_text(
        f"{patient_ref.title()} presents today for evaluation. "
        f"The patient reports symptoms consistent with the chief complaint noted above. "
        f"A thorough history was obtained and reviewed.\n\n"
    )

    # Place any remaining entities that fit into clinical context
    remaining = {k: v for k, v in entities.items() if k not in placed}
    clinical_remaining = {k: v for k, v in remaining.items() if k in CLINICAL_KEYS}
    other_remaining = {k: v for k, v in remaining.items() if k not in CLINICAL_KEYS}

    if clinical_remaining:
        for key, value in clinical_remaining.items():
            label = key.replace("_", " ").title()
            builder.add_text(f"{label}: ")
            builder.add_entity(value, key, regulation, _sensitivity(key), category)
            placed.add(key)
            builder.add_text("\n")
        builder.add_text("\n")

    # --- ASSESSMENT ---
    builder.add_text("-" * 40 + "\n")
    builder.add_text("ASSESSMENT\n")
    builder.add_text("-" * 40 + "\n")
    builder.add_text(
        "Based on the clinical evaluation, the patient's condition is being "
        "managed with appropriate interventions. "
        "Follow-up labs and imaging have been ordered as indicated.\n"
    )

    # Place any truly remaining entities in assessment notes
    still_remaining = {k: v for k, v in entities.items() if k not in placed}
    if still_remaining:
        builder.add_text("\nAdditional patient identifiers on file:\n")
        for key, value in still_remaining.items():
            label = key.replace("_", " ").title()
            builder.add_text(f"  {label}: ")
            builder.add_entity(value, key, regulation, _sensitivity(key), category)
            placed.add(key)
            builder.add_text("\n")
    builder.add_text("\n")

    # --- PLAN ---
    builder.add_text("-" * 40 + "\n")
    builder.add_text("PLAN\n")
    builder.add_text("-" * 40 + "\n")
    builder.add_text(
        "1. Continue current management plan.\n"
        "2. Follow up in 2 weeks or sooner if symptoms worsen.\n"
        "3. Patient educated on warning signs and when to seek emergency care.\n"
        "4. All findings discussed with patient who verbalized understanding.\n\n"
    )

    builder.add_text(f"Electronically signed by: {provider}")
    if persona.role:
        builder.add_text(f", {persona.role}")
    builder.add_text(f"\nDate: {date_from_scene(scene)}\n")
    builder.add_text(f"{facility}\n")
