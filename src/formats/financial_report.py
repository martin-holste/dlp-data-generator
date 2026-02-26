"""Financial document/report format with sections for summary, details, and figures."""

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
    "account_number": "high",
    "amount": "medium",
    "salary": "high",
    "revenue": "medium",
    "balance": "high",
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
    org = persona.organization or "Acme Financial Group"

    # --- Title Block ---
    builder.add_text("+" + "=" * 58 + "+\n")
    builder.add_text(f"|{'CONFIDENTIAL':^58}|\n")
    builder.add_text("+" + "=" * 58 + "+\n\n")

    builder.add_text(f"  {org}\n")
    builder.add_text(f"  Financial Report - Q4 2024\n")
    builder.add_text(f"  {scene.title}\n\n")

    builder.add_text(f"  Prepared by: {persona.name}")
    if persona.role:
        builder.add_text(f", {persona.role}")
    builder.add_text("\n")
    if persona.department:
        builder.add_text(f"  Department: {persona.department}\n")
    builder.add_text(f"  Date: {date_from_scene(scene)}\n")
    builder.add_text("  Classification: Confidential\n\n")

    builder.add_text("-" * 60 + "\n")

    # Split entities into groups for different sections
    entity_keys = list(entities.keys())
    placed: set[str] = set()

    # --- EXECUTIVE SUMMARY ---
    builder.add_text("\n1. EXECUTIVE SUMMARY\n")
    builder.add_text("-" * 60 + "\n\n")

    context = strip_trailing_period(setting.context)
    builder.add_text(
        f"This report summarizes the financial activity related to {context}. "
        f"The {persona.department or 'finance'} team has conducted a thorough review "
        f"of all transactions and account records for the reporting period.\n\n"
    )

    # Place name/org entities in the summary
    for k in ("person_name", "full_name", "company_name", "organization"):
        if k in entities and k not in placed:
            label = k.replace("_", " ").title()
            builder.add_text(f"Primary account holder: ")
            _add(builder, entities, k, regulation, category)
            placed.add(k)
            builder.add_text("\n")

    if placed:
        builder.add_text("\n")

    # --- ACCOUNT DETAILS ---
    builder.add_text("2. ACCOUNT DETAILS\n")
    builder.add_text("-" * 60 + "\n\n")

    # Financial identifiers
    financial_keys = [
        "bank_account", "bank_account_number", "account_number",
        "routing_number", "credit_card", "credit_card_number",
        "tax_id", "ssn", "social_security_number",
    ]
    has_financial = False
    for k in financial_keys:
        if k in entities and k not in placed:
            has_financial = True
            label = k.replace("_", " ").title()
            builder.add_text(f"  {label}: ")
            _add(builder, entities, k, regulation, category)
            placed.add(k)
            builder.add_text("\n")

    if not has_financial:
        builder.add_text("  Account details are maintained in the secure ledger system.\n")

    builder.add_text("\n")

    # --- TRANSACTION SUMMARY ---
    builder.add_text("3. TRANSACTION SUMMARY\n")
    builder.add_text("-" * 60 + "\n\n")

    builder.add_text("  Date          | Description              | Reference\n")
    builder.add_text("  ------------- | ------------------------ | ---------\n")

    # Place contact/address entities as transaction line items
    contact_keys = [
        "email", "email_address", "phone_number", "phone",
        "address", "street_address", "ip_address",
        "date_of_birth", "dob",
    ]
    row_dates = ["2024-01-03", "2024-01-07", "2024-01-11", "2024-01-14"]
    descriptions = [
        "Account verification",
        "Wire transfer processed",
        "Statement mailed to",
        "Compliance audit record",
    ]
    row_idx = 0
    for k in contact_keys:
        if k in entities and k not in placed:
            date_str = row_dates[row_idx % len(row_dates)]
            desc = descriptions[row_idx % len(descriptions)]
            builder.add_text(f"  {date_str}    | {desc:24s} | ")
            _add(builder, entities, k, regulation, category)
            placed.add(k)
            builder.add_text("\n")
            row_idx += 1

    if row_idx == 0:
        builder.add_text("  2024-01-03    | Opening balance          | REF-0001\n")
        builder.add_text("  2024-01-14    | Period closing            | REF-0002\n")

    builder.add_text("\n")

    # --- ADDITIONAL DETAILS ---
    remaining = {k: v for k, v in entities.items() if k not in placed}
    if remaining:
        builder.add_text("4. ADDITIONAL DETAILS\n")
        builder.add_text("-" * 60 + "\n\n")

        for key, value in remaining.items():
            label = key.replace("_", " ").title()
            builder.add_text(f"  {label}: ")
            builder.add_entity(value, key, regulation, _sensitivity(key), category)
            placed.add(key)
            builder.add_text("\n")

        builder.add_text("\n")

    # --- DISCLAIMER ---
    section_num = 5 if remaining else 4
    builder.add_text(f"{section_num}. DISCLAIMER\n")
    builder.add_text("-" * 60 + "\n\n")
    builder.add_text(
        "This document contains confidential financial information intended solely "
        "for the use of authorized recipients. Unauthorized disclosure, copying, or "
        "distribution of this report is strictly prohibited. All data herein is subject "
        f"to {regulation} and applicable financial regulations.\n\n"
    )

    builder.add_text("+" + "=" * 58 + "+\n")
    builder.add_text(f"|{'END OF REPORT':^58}|\n")
    builder.add_text("+" + "=" * 58 + "+\n")
