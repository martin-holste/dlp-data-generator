"""Application/system log format with timestamped entries and PII in payloads."""

import random

from src.annotated_builder import AnnotatedBuilder
from src.formats.utils import date_iso_from_scene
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

# Log message templates per entity type. {} is where the entity value is inserted.
LOG_TEMPLATES: dict[str, list[str]] = {
    "email": [
        "User login successful: user={}",
        "Password reset requested for account: {}",
        "New session created for user={}",
    ],
    "email_address": [
        "User authentication: email={}",
        "Account notification sent to {}",
        "Failed login attempt for user={}",
    ],
    "ip_address": [
        "Connection established from {}",
        "Request received from client_ip={}",
        "Suspicious activity detected from {}",
    ],
    "person_name": [
        "User profile accessed: display_name=\"{}\"",
        "Account lookup: name=\"{}\"",
        "Record modified by user=\"{}\"",
    ],
    "full_name": [
        "Customer record accessed: name=\"{}\"",
        "New account created for \"{}\"",
        "Profile update: full_name=\"{}\"",
    ],
    "phone_number": [
        "SMS verification sent to {}",
        "MFA code dispatched to phone={}",
        "Contact number updated: phone=\"{}\"",
    ],
    "phone": [
        "Two-factor auth sent to {}",
        "Outbound notification: dest_phone={}",
        "Phone verification: number={}",
    ],
    "ssn": [
        "Identity verification: ssn_hash=PLAIN({}) WARNING-UNMASKED",
        "KYC check submitted: ssn={}",
        "Tax document generated: taxpayer_ssn={}",
    ],
    "social_security_number": [
        "ID verification payload: ssn={}",
        "Background check initiated: social_security_number={}",
        "Compliance record: ssn_value={}",
    ],
    "credit_card": [
        "Payment processed: card_number={}",
        "Transaction authorized: cc={}",
        "Billing update: payment_method={}",
    ],
    "credit_card_number": [
        "Charge submitted: card={}",
        "Payment gateway: card_number={}",
        "Recurring billing: cc_num={}",
    ],
    "bank_account": [
        "ACH transfer initiated: account={}",
        "Direct deposit configured: bank_account={}",
        "Wire transfer: dest_account={}",
    ],
    "bank_account_number": [
        "Funds transfer: acct_number={}",
        "Payroll deposit: bank_acct={}",
        "Account verification: account_number={}",
    ],
    "routing_number": [
        "ACH routing: routing_number={}",
        "Bank verification: routing={}",
        "Transfer config: aba_routing={}",
    ],
    "address": [
        "Shipping label generated: address=\"{}\"",
        "Geocoding request: addr=\"{}\"",
        "Delivery confirmation: ship_to=\"{}\"",
    ],
    "street_address": [
        "Address validation: street=\"{}\"",
        "Order fulfillment: delivery_addr=\"{}\"",
        "Customer location: address=\"{}\"",
    ],
    "date_of_birth": [
        "Age verification: dob={}",
        "Identity check: date_of_birth={}",
        "Account registration: birth_date={}",
    ],
    "dob": [
        "DOB verification: dob={}",
        "Age gate check: birthdate={}",
        "ID confirmation: dob_value={}",
    ],
    "password": [
        "SECURITY ALERT: plaintext password logged: pass=\"{}\"",
        "Debug output: user_password=\"{}\"",
        "Auth payload dump: password={}",
    ],
    "driver_license": [
        "ID scan: dl_number={}",
        "Verification: drivers_license={}",
        "KYC document: license_no={}",
    ],
    "drivers_license_number": [
        "Identity document: dl={}",
        "DMV lookup: license_number={}",
        "ID verification: drivers_license_number={}",
    ],
    "passport_number": [
        "Travel document: passport={}",
        "International verification: passport_no={}",
        "Border check: passport_number={}",
    ],
    "tax_id": [
        "Tax filing: ein={}",
        "Business registration: tax_id={}",
        "IRS submission: taxpayer_id={}",
    ],
    "medical_record_number": [
        "EHR access: mrn={}",
        "Patient lookup: medical_record={}",
        "Chart opened: mrn_id={}",
    ],
    "health_insurance_id": [
        "Insurance verification: policy_id={}",
        "Claims submission: insurance_id={}",
        "Eligibility check: health_plan_id={}",
    ],
}

LOG_LEVELS = ["INFO", "DEBUG", "WARN", "ERROR", "INFO", "INFO", "DEBUG", "INFO"]
SERVICE_NAMES = ["auth-service", "api-gateway", "user-service", "payment-processor", "data-pipeline", "compliance-engine"]


def _sensitivity(entity_type: str) -> str:
    return SENSITIVITY_MAP.get(entity_type, "medium")


def _get_template(entity_type: str) -> str:
    templates = LOG_TEMPLATES.get(entity_type)
    if templates:
        return random.choice(templates)
    label = entity_type.replace("_", " ")
    return f"Data field: {label}=" + "{}"


def build_document(builder: AnnotatedBuilder, scene: Scene, entities: dict[str, str],
                   regulation: str, category: str) -> None:
    persona = scene.persona
    setting = scene.setting

    entity_keys = list(entities.keys())
    total_entries = max(len(entity_keys) + 6, 12)

    # Determine which log entries carry entities
    entity_positions: set[int] = set()
    entity_assignment: dict[int, str] = {}
    # Space them out across the log
    if entity_keys:
        spacing = max(1, (total_entries - 2) // len(entity_keys))
        for i, key in enumerate(entity_keys):
            pos = min(2 + i * spacing, total_entries - 2)
            entity_positions.add(pos)
            entity_assignment[pos] = key

    base_hour = 14
    base_minute = 23
    base_second = 7
    log_date = date_iso_from_scene(scene)

    for entry_idx in range(total_entries):
        # Timestamp
        seconds = base_second + entry_idx * random.randint(1, 15)
        minute = base_minute + seconds // 60
        second = seconds % 60
        hour = base_hour + minute // 60
        minute = minute % 60
        timestamp = f"{log_date}T{hour:02d}:{minute:02d}:{second:02d}.{random.randint(100, 999)}Z"

        level = LOG_LEVELS[entry_idx % len(LOG_LEVELS)]
        service = SERVICE_NAMES[entry_idx % len(SERVICE_NAMES)]

        builder.add_text(f"{timestamp} [{level:5s}] {service}: ")

        if entry_idx in entity_positions:
            key = entity_assignment[entry_idx]
            template = _get_template(key)
            # Split template around {}
            parts = template.split("{}", 1)
            builder.add_text(parts[0])
            builder.add_entity(entities[key], key, regulation, _sensitivity(key), category)
            if len(parts) > 1:
                builder.add_text(parts[1])
        elif entry_idx == 0:
            builder.add_text(f"Application startup - {setting.context}")
        elif entry_idx == 1:
            builder.add_text(f"Service initialized for {persona.organization or 'system'}")
        elif entry_idx == total_entries - 1:
            builder.add_text("Request processing complete, closing connection pool")
        else:
            filler = _filler_log_message(entry_idx)
            builder.add_text(filler)

        builder.add_text("\n")


def _filler_log_message(idx: int) -> str:
    """Return a realistic filler log line."""
    messages = [
        "Health check passed: status=OK latency=12ms",
        "Cache miss: key=session_store_7f2a, fetching from primary",
        "Database query executed: rows_affected=3 duration=45ms",
        "Rate limiter: bucket=api_v2 remaining=847/1000",
        "TLS handshake completed: protocol=TLSv1.3 cipher=AES-256-GCM",
        "Queue depth: pending_jobs=23 processing=5 completed=1847",
        "Configuration reloaded: config_version=2024.01.15.3",
        "Garbage collection: freed=128MB duration=34ms",
        "Connection pool: active=12 idle=38 max=50",
        "Metrics flush: datapoints=2847 endpoint=monitoring.internal",
        "Request routing: path=/api/v2/users method=GET status=200",
        "Worker thread started: id=worker-14 queue=default",
        "Audit log rotation: archived=audit-2024-01-14.log.gz",
        "Feature flag evaluation: flag=new_ui_enabled result=true",
        "Middleware processing: latency=3ms handler=AuthMiddleware",
        "Background task completed: task_id=cleanup-7f3b duration=1.2s",
    ]
    return messages[idx % len(messages)]
