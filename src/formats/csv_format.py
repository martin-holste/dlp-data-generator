"""CSV format with header row and multiple data rows."""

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

# Filler data for non-entity columns
DEPARTMENTS = ["Engineering", "Sales", "Marketing", "Finance", "HR", "Operations", "Legal", "Support"]
STATUSES = ["Active", "Pending", "Complete", "Inactive", "Under Review"]
AMOUNTS = ["1250.00", "3478.50", "892.15", "15600.00", "4210.75", "780.30", "12050.00", "2345.90"]
DATES = ["2024-01-05", "2024-01-12", "2024-02-03", "2024-02-18", "2024-03-01", "2024-03-15", "2024-04-02", "2024-04-20"]
IDS = ["EMP-1001", "EMP-1002", "EMP-1003", "EMP-1004", "EMP-1005", "EMP-1006", "EMP-1007", "EMP-1008"]
NAMES_FILLER = ["Alice Johnson", "Bob Martinez", "Carol Chen", "David Kim", "Elena Petrov", "Frank O'Brien", "Grace Nakamura", "Hector Ramirez"]

# Realistic filler SSNs (not real, but realistic format — not masked patterns)
FILLER_SSNS = ["412-55-7831", "523-66-8942", "634-77-9053", "745-88-0164", "856-99-1275", "367-44-2386", "478-33-3497", "589-22-4508"]
# Realistic filler credit card numbers (Luhn-invalid, but realistic format)
FILLER_CARDS = ["4532015112830366", "5425233430109903", "4716161626287988", "5390016632813025", "4929598027464614", "5186059863613718", "4024007198964305", "5375628095498529"]
# Filler bank accounts
FILLER_BANK_ACCOUNTS = ["7283940156", "8394051267", "9405162378", "0516273489", "1627384590", "2738495601", "3849506712", "4950617823"]
# Filler routing numbers
FILLER_ROUTING_NUMBERS = ["021000021", "011401533", "091000019", "071000013", "081000210", "061000104", "031000503", "051000017"]

# -- Country-specific filler values --
# France
FILLER_NIR = ["1850175123456-78", "2920399234567-45", "1780256345678-23", "2650188456789-67", "1930475567890-12", "2870563678901-89", "1710642789012-34", "2800731890123-56"]
FILLER_CNI = ["0123456789012", "1234567890123", "2345678901234", "3456789012345", "4567890123456", "5678901234567", "6789012345678", "7890123456789"]
FILLER_FRENCH_PASSPORT = ["12AB34567", "23CD45678", "34EF56789", "45GH67890", "56IJ78901", "67KL89012", "78MN90123", "89OP01234"]

# Germany
FILLER_PERSONALAUSWEIS = ["T220001293", "L012345678", "C987654321", "T330012345", "L543216789", "C112233445", "T445566778", "L667788990"]
FILLER_STEUER_ID = ["12345678911", "23456789012", "34567890123", "45678901234", "56789012345", "67890123456", "78901234567", "89012345678"]
FILLER_SVN = ["12 150165 A 123", "34 280278 B 456", "56 030389 C 789", "78 110491 D 012", "90 250502 E 345", "11 060613 F 678", "22 170724 G 901", "33 280835 H 234"]

# Japan
FILLER_MY_NUMBER = ["123456789012", "234567890123", "345678901234", "456789012345", "567890123456", "678901234567", "789012345678", "890123456789"]
FILLER_JAPANESE_PASSPORT = ["TK1234567", "TK2345678", "TK3456789", "TK4567890", "TK5678901", "TK6789012", "TK7890123", "TK8901234"]

# China
FILLER_RESIDENT_ID = ["110101199003071234", "310115198806152345", "440103199711233456", "510108200102284567", "330106198504115678", "120103199607196789", "500103198909077890", "210102200310188901"]
FILLER_CHINESE_PASSPORT = ["E12345678", "E23456789", "E34567890", "E45678901", "E56789012", "E67890123", "E78901234", "E89012345"]

# India
FILLER_AADHAAR = ["2345 6789 0123", "3456 7890 1234", "4567 8901 2345", "5678 9012 3456", "6789 0123 4567", "7890 1234 5678", "8901 2345 6789", "9012 3456 7890"]
FILLER_PAN = ["ABCDE1234F", "BCDEF2345G", "CDEFG3456H", "DEFGH4567I", "EFGHI5678J", "FGHIJ6789K", "GHIJK7890L", "HIJKL8901M"]
FILLER_VOTER_ID = ["ABC1234567", "BCD2345678", "CDE3456789", "DEF4567890", "EFG5678901", "FGH6789012", "GHI7890123", "HIJ8901234"]
FILLER_INDIAN_PASSPORT = ["J1234567", "K2345678", "L3456789", "M4567890", "N5678901", "P6789012", "R7890123", "S8901234"]

# UK
FILLER_NINO = ["AB123456C", "CD234567D", "EF345678A", "GH456789B", "JK567890C", "LM678901D", "NP789012A", "QR890123B"]
FILLER_NHS = ["1234567890", "2345678901", "3456789012", "4567890123", "5678901234", "6789012345", "7890123456", "8901234567"]
FILLER_UK_PASSPORT = ["123456789", "234567890", "345678901", "456789012", "567890123", "678901234", "789012345", "890123456"]
FILLER_UK_DL = ["JONES910215AB1CD", "SMITH850620BC2DE", "BROWN780312CD3EF", "DAVIS900831DE4FG", "CLARK870115EF5GH", "LEWIS950722FG6HI", "YOUNG810408GH7IJ", "MOORE880617HI8JK"]

# US
FILLER_US_DL = ["D123-4567-8901", "S234-5678-9012", "B345-6789-0123", "M456-7890-1234", "C567-8901-2345", "L678-9012-3456", "W789-0123-4567", "T890-1234-5678"]
FILLER_US_PASSPORT = ["412345678", "523456789", "634567890", "745678901", "856789012", "967890123", "378901234", "489012345"]
FILLER_EIN = ["12-3456789", "23-4567890", "34-5678901", "45-6789012", "56-7890123", "67-8901234", "78-9012345", "89-0123456"]
FILLER_ITIN = ["912-70-1234", "913-80-2345", "914-90-3456", "915-70-4567", "916-80-5678", "917-90-6789", "918-70-7890", "919-80-8901"]

# PHI
FILLER_MRN = ["MRN-12345678", "MRN-23456789", "MRN-34567890", "MRN-45678901", "MRN-56789012", "MRN-67890123", "MRN-78901234", "MRN-89012345"]
FILLER_NPI = ["1234567890", "2345678901", "3456789012", "4567890123", "5678901234", "6789012345", "7890123456", "8901234567"]
FILLER_HEALTH_PLAN = ["HP-ABC1234567", "HP-DEF2345678", "HP-GHI3456789", "HP-JKL4567890", "HP-MNO5678901", "HP-PQR6789012", "HP-STU7890123", "HP-VWX8901234"]
FILLER_ICD10 = ["I10 - Essential hypertension", "E11.9 - Type 2 diabetes", "J06.9 - Acute URI", "M54.5 - Low back pain", "F32.9 - MDD", "K21.0 - GERD", "E78.5 - Dyslipidemia", "N39.0 - UTI"]
FILLER_LABS = ["HbA1c: 5.4 %", "Glucose: 92 mg/dL", "WBC: 7.2 K/uL", "Creatinine: 0.9 mg/dL", "TSH: 2.1 mIU/L", "Hemoglobin: 14.2 g/dL", "Sodium: 140 mEq/L", "Potassium: 4.2 mEq/L"]
FILLER_PRESCRIPTIONS = ["Lisinopril 10 mg once daily", "Metformin 500 mg twice daily", "Atorvastatin 20 mg daily", "Omeprazole 20 mg daily", "Sertraline 50 mg daily", "Amlodipine 5 mg daily", "Losartan 50 mg daily", "Gabapentin 300 mg TID"]
FILLER_DIAGNOSES = ["Essential hypertension", "Type 2 diabetes mellitus", "Chronic low back pain", "Generalized anxiety disorder", "Hyperlipidemia", "GERD", "Hypothyroidism", "Osteoarthritis"]
FILLER_PROCEDURE_CODES = ["99213 - Office visit", "99214 - Office visit moderate", "36415 - Venipuncture", "93000 - ECG 12-lead", "71046 - Chest X-ray", "80053 - CMP", "85025 - CBC", "81001 - UA"]
FILLER_PROVIDER_NAMES = ["Dr. Sarah Mitchell, MD", "Dr. James Chen, DO", "Dr. Maria Garcia, MD", "Dr. Robert Kim, MD", "Dr. Lisa Johnson, DO", "Dr. David Lee, MD", "Dr. Amy Patel, MD", "Dr. Mark Wilson, MD"]

# PCI
FILLER_CVV = ["123", "456", "789", "234", "567", "890", "345", "678"]
FILLER_EXPIRY = ["03/27", "06/28", "09/26", "12/27", "01/29", "04/26", "07/28", "10/27"]
FILLER_CARD_TYPE = ["Visa", "Mastercard", "Visa", "Amex", "Discover", "Visa", "Mastercard", "Visa"]
FILLER_MERCHANT_ID = ["MID-A1B2C3D4E5", "MID-F6G7H8I9J0", "MID-K1L2M3N4O5", "MID-P6Q7R8S9T0", "MID-U1V2W3X4Y5", "MID-Z6A7B8C9D0", "MID-E1F2G3H4I5", "MID-J6K7L8M9N0"]
FILLER_TXN_ID = ["TXN-A1B2C3D4E5F6", "TXN-G7H8I9J0K1L2", "TXN-M3N4O5P6Q7R8", "TXN-S9T0U1V2W3X4", "TXN-Y5Z6A7B8C9D0", "TXN-E1F2G3H4I5J6", "TXN-K7L8M9N0O1P2", "TXN-Q3R4S5T6U7V8"]

# SOX/GLBA
FILLER_SWIFT = ["BOFAUS3N", "CHASUS33", "CITIUS33", "WFBIUS6S", "PNBPUS33", "USBKUS44", "FNBMUS44", "COBAUS33"]
FILLER_REVENUE = ["$2.4M", "$5.1M", "$8.7M", "$12.3M", "$3.6M", "$15.8M", "$7.2M", "$22.1M"]
FILLER_LOAN = ["$150000.00", "$250000.00", "$350000.00", "$450000.00", "$75000.00", "$500000.00", "$125000.00", "$300000.00"]
FILLER_INTEREST = ["4.25%", "5.50%", "3.75%", "6.00%", "4.99%", "5.25%", "3.50%", "4.75%"]
FILLER_BALANCE = ["$12450.67", "$34567.89", "$56789.01", "$78901.23", "$23456.78", "$45678.90", "$67890.12", "$89012.34"]
FILLER_FIN_REF = ["FS-2024-Q4-001", "FS-2024-Q4-002", "FS-2024-Q4-003", "FS-2024-Q4-004", "FS-2024-Q4-005", "FS-2024-Q4-006", "FS-2024-Q4-007", "FS-2024-Q4-008"]


def _csv_quote(value: str) -> str:
    """Wrap a value in double quotes if it contains commas, quotes, or newlines."""
    if "," in value or '"' in value or "\n" in value:
        escaped = value.replace('"', '""')
        return f'"{escaped}"'
    return value


def _sensitivity(entity_type: str) -> str:
    return SENSITIVITY_MAP.get(entity_type, "medium")


def build_document(builder: AnnotatedBuilder, scene: Scene, entities: dict[str, str],
                   regulation: str, category: str) -> None:
    entity_keys = list(entities.keys())

    # Determine number of data rows (3-8)
    num_rows = min(max(3, len(entity_keys) + 2), 8)

    # Build column headers: ID, filler columns, then one column per entity type
    base_columns = ["ID", "Date", "Status"]
    entity_columns = [k.replace("_", " ").title() for k in entity_keys]
    all_columns = base_columns + entity_columns

    # Write header row
    builder.add_text(",".join(all_columns))
    builder.add_text("\n")

    # Distribute entities across rows. Place the real entity value in a random row for each entity.
    entity_placement_rows: dict[str, int] = {}
    for key in entity_keys:
        entity_placement_rows[key] = random.randint(0, num_rows - 1)

    for row_idx in range(num_rows):
        # ID column
        builder.add_text(IDS[row_idx % len(IDS)])
        builder.add_text(",")

        # Date column
        builder.add_text(DATES[row_idx % len(DATES)])
        builder.add_text(",")

        # Status column
        builder.add_text(STATUSES[row_idx % len(STATUSES)])

        # Entity columns
        for key in entity_keys:
            builder.add_text(",")
            if entity_placement_rows[key] == row_idx:
                # Place the real entity value here.
                # If it needs CSV quoting, wrap quotes around it as text
                # so the annotation tracks only the raw entity value.
                value = entities[key]
                needs_quoting = "," in value or '"' in value or "\n" in value
                if needs_quoting:
                    builder.add_text('"')
                    # Escape any internal quotes by doubling them
                    escaped = value.replace('"', '""')
                    builder.add_entity(
                        escaped, key, regulation,
                        _sensitivity(key), category
                    )
                    builder.add_text('"')
                else:
                    builder.add_entity(
                        value, key, regulation,
                        _sensitivity(key), category
                    )
            else:
                # Filler value for this column
                filler = _filler_for_type(key, row_idx)
                builder.add_text(_csv_quote(filler))

        builder.add_text("\n")


def _filler_for_type(entity_type: str, row_idx: int) -> str:
    """Return a realistic, non-sensitive filler value appropriate for the entity type column."""
    et = entity_type.lower()

    # --- Names ---
    if et in ("person_name", "full_name", "first_name", "last_name", "patient_name", "cardholder_name", "provider_name"):
        return NAMES_FILLER[row_idx % len(NAMES_FILLER)]

    # --- Contact ---
    if "email" in et:
        name = NAMES_FILLER[row_idx % len(NAMES_FILLER)].lower().replace(" ", ".").replace("'", "")
        return f"{name}@example.com"
    if "phone" in et:
        return f"555-01{row_idx:02d}"
    if et in ("address", "street_address"):
        return f"{100 + row_idx} Main St"

    # --- US identifiers ---
    if et == "ssn" or et == "social_security_number":
        return FILLER_SSNS[row_idx % len(FILLER_SSNS)]
    if et == "ein":
        return FILLER_EIN[row_idx % len(FILLER_EIN)]
    if et == "itin":
        return FILLER_ITIN[row_idx % len(FILLER_ITIN)]
    if et == "us_drivers_license":
        return FILLER_US_DL[row_idx % len(FILLER_US_DL)]
    if et == "us_passport":
        return FILLER_US_PASSPORT[row_idx % len(FILLER_US_PASSPORT)]

    # --- UK identifiers ---
    if et == "nino":
        return FILLER_NINO[row_idx % len(FILLER_NINO)]
    if et == "nhs_number":
        return FILLER_NHS[row_idx % len(FILLER_NHS)]
    if et == "uk_passport":
        return FILLER_UK_PASSPORT[row_idx % len(FILLER_UK_PASSPORT)]
    if et == "uk_driving_licence":
        return FILLER_UK_DL[row_idx % len(FILLER_UK_DL)]

    # --- France identifiers ---
    if et == "nir":
        return FILLER_NIR[row_idx % len(FILLER_NIR)]
    if et == "cni":
        return FILLER_CNI[row_idx % len(FILLER_CNI)]
    if et == "french_passport":
        return FILLER_FRENCH_PASSPORT[row_idx % len(FILLER_FRENCH_PASSPORT)]

    # --- Germany identifiers ---
    if et == "personalausweis":
        return FILLER_PERSONALAUSWEIS[row_idx % len(FILLER_PERSONALAUSWEIS)]
    if et == "steuer_id":
        return FILLER_STEUER_ID[row_idx % len(FILLER_STEUER_ID)]
    if et == "sozialversicherungsnummer":
        return FILLER_SVN[row_idx % len(FILLER_SVN)]

    # --- Japan identifiers ---
    if et == "my_number":
        return FILLER_MY_NUMBER[row_idx % len(FILLER_MY_NUMBER)]
    if et == "japanese_passport":
        return FILLER_JAPANESE_PASSPORT[row_idx % len(FILLER_JAPANESE_PASSPORT)]

    # --- China identifiers ---
    if et == "resident_id":
        return FILLER_RESIDENT_ID[row_idx % len(FILLER_RESIDENT_ID)]
    if et == "chinese_passport":
        return FILLER_CHINESE_PASSPORT[row_idx % len(FILLER_CHINESE_PASSPORT)]

    # --- India identifiers ---
    if et == "aadhaar":
        return FILLER_AADHAAR[row_idx % len(FILLER_AADHAAR)]
    if et == "pan":
        return FILLER_PAN[row_idx % len(FILLER_PAN)]
    if et == "voter_id":
        return FILLER_VOTER_ID[row_idx % len(FILLER_VOTER_ID)]
    if et == "indian_passport":
        return FILLER_INDIAN_PASSPORT[row_idx % len(FILLER_INDIAN_PASSPORT)]

    # --- PHI ---
    if et == "medical_record_number" or et == "mrn":
        return FILLER_MRN[row_idx % len(FILLER_MRN)]
    if et == "npi":
        return FILLER_NPI[row_idx % len(FILLER_NPI)]
    if et == "health_plan_id" or et == "health_insurance_id":
        return FILLER_HEALTH_PLAN[row_idx % len(FILLER_HEALTH_PLAN)]
    if et == "icd10_diagnosis":
        return FILLER_ICD10[row_idx % len(FILLER_ICD10)]
    if et == "lab_results":
        return FILLER_LABS[row_idx % len(FILLER_LABS)]
    if et == "prescription":
        return FILLER_PRESCRIPTIONS[row_idx % len(FILLER_PRESCRIPTIONS)]
    if et == "diagnosis":
        return FILLER_DIAGNOSES[row_idx % len(FILLER_DIAGNOSES)]
    if et == "procedure_code":
        return FILLER_PROCEDURE_CODES[row_idx % len(FILLER_PROCEDURE_CODES)]

    # --- PCI ---
    if et == "credit_card_number" or et == "credit_card":
        return FILLER_CARDS[row_idx % len(FILLER_CARDS)]
    if et == "cvv":
        return FILLER_CVV[row_idx % len(FILLER_CVV)]
    if et == "card_expiry":
        return FILLER_EXPIRY[row_idx % len(FILLER_EXPIRY)]
    if et == "card_type":
        return FILLER_CARD_TYPE[row_idx % len(FILLER_CARD_TYPE)]
    if et == "merchant_id":
        return FILLER_MERCHANT_ID[row_idx % len(FILLER_MERCHANT_ID)]
    if et == "transaction_id":
        return FILLER_TXN_ID[row_idx % len(FILLER_TXN_ID)]
    if et == "transaction_amount":
        return AMOUNTS[row_idx % len(AMOUNTS)]

    # --- SOX/GLBA ---
    if et == "bank_account_number" or et == "bank_account":
        return FILLER_BANK_ACCOUNTS[row_idx % len(FILLER_BANK_ACCOUNTS)]
    if et == "routing_number":
        return FILLER_ROUTING_NUMBERS[row_idx % len(FILLER_ROUTING_NUMBERS)]
    if et == "swift_code":
        return FILLER_SWIFT[row_idx % len(FILLER_SWIFT)]
    if et == "revenue_figure":
        return FILLER_REVENUE[row_idx % len(FILLER_REVENUE)]
    if et == "loan_amount":
        return FILLER_LOAN[row_idx % len(FILLER_LOAN)]
    if et == "interest_rate":
        return FILLER_INTEREST[row_idx % len(FILLER_INTEREST)]
    if et == "account_balance":
        return FILLER_BALANCE[row_idx % len(FILLER_BALANCE)]
    if et == "tax_id":
        return FILLER_EIN[row_idx % len(FILLER_EIN)]
    if et == "financial_statement_ref":
        return FILLER_FIN_REF[row_idx % len(FILLER_FIN_REF)]

    # --- Generic fallbacks ---
    if "date_of_birth" in et or "dob" in et:
        return f"19{80 + row_idx}-01-15"
    if "ip_address" in et or "ip" in et:
        return f"10.0.{row_idx}.1"
    if "amount" in et or "salary" in et or "balance" in et:
        return AMOUNTS[row_idx % len(AMOUNTS)]
    if "department" in et:
        return DEPARTMENTS[row_idx % len(DEPARTMENTS)]
    if "passport" in et:
        return FILLER_US_PASSPORT[row_idx % len(FILLER_US_PASSPORT)]
    if "license" in et or "licence" in et:
        return FILLER_US_DL[row_idx % len(FILLER_US_DL)]
    if "username" in et:
        return NAMES_FILLER[row_idx % len(NAMES_FILLER)].lower().replace(" ", ".")
    if "password" in et:
        return f"Tr0ub4dor&{row_idx + 3}"

    # Last resort — use the entity type label as a column hint
    return f"record-{row_idx + 1:03d}"
