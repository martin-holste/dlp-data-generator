"""XLSX binary format template for DLP dataset creator.

Produces an Excel spreadsheet (.xlsx) and builds an extracted text
representation (tab-separated values, one row per line) whose character
offsets align with annotations tracked by the AnnotatedBuilder.
"""

from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

from src.annotated_builder import AnnotatedBuilder
from src.models import Scene


# ------------------------------------------------------------------ #
# Layout definitions keyed by common scene / document-type hints.
# Each layout is a tuple of (sheet_title, headers, entity_column_map).
# entity_column_map: entity_type -> column index (0-based).
# ------------------------------------------------------------------ #

_EMPLOYEE_ROSTER_HEADERS = [
    "Employee ID",
    "Full Name",
    "Email",
    "Phone",
    "Department",
    "SSN",
    "Date of Birth",
    "Address",
]
_EMPLOYEE_ROSTER_MAP: dict[str, int] = {
    "employee_id": 0,
    "full_name": 1,
    "name": 1,
    "email": 2,
    "email_address": 2,
    "phone": 3,
    "phone_number": 3,
    "department": 4,
    "ssn": 5,
    "social_security_number": 5,
    "dob": 6,
    "date_of_birth": 6,
    "address": 7,
}

_TRANSACTION_LOG_HEADERS = [
    "Transaction ID",
    "Date",
    "Account Number",
    "Cardholder Name",
    "Card Number",
    "Amount",
    "Merchant",
    "Status",
]
_TRANSACTION_LOG_MAP: dict[str, int] = {
    "transaction_id": 0,
    "date": 1,
    "date_of_birth": 1,
    "account_number": 2,
    "bank_account": 2,
    "bank_account_number": 2,
    "full_name": 3,
    "name": 3,
    "credit_card": 4,
    "credit_card_number": 4,
    "amount": 5,
    "merchant": 6,
    "status": 7,
}

_CUSTOMER_LIST_HEADERS = [
    "Customer ID",
    "Name",
    "Email",
    "Phone",
    "Address",
    "Passport/ID",
    "Tax/National ID",
    "Notes",
]
_CUSTOMER_LIST_MAP: dict[str, int] = {
    "customer_id": 0,
    "full_name": 1,
    "name": 1,
    "person_name": 1,
    "email": 2,
    "email_address": 2,
    "phone": 3,
    "phone_number": 3,
    "address": 4,
    # All passport / ID document types -> column 5
    "passport": 5,
    "passport_number": 5,
    "drivers_license": 5,
    "drivers_license_number": 5,
    "us_drivers_license": 5,
    "us_passport": 5,
    "uk_passport": 5,
    "uk_driving_licence": 5,
    "french_passport": 5,
    "japanese_passport": 5,
    "chinese_passport": 5,
    "indian_passport": 5,
    "personalausweis": 5,
    "cni": 5,
    # All national/tax ID types -> column 6
    "ssn": 6,
    "social_security_number": 6,
    "national_id": 6,
    "nino": 6,
    "nir": 6,
    "nhs_number": 6,
    "steuer_id": 6,
    "sozialversicherungsnummer": 6,
    "my_number": 6,
    "resident_id": 6,
    "aadhaar": 6,
    "pan": 6,
    "voter_id": 6,
    "ein": 6,
    "itin": 6,
    "tax_id": 6,
    "notes": 7,
}

_CLINICAL_RECORDS_HEADERS = [
    "Record ID",
    "Patient Name",
    "MRN",
    "Date of Birth",
    "Diagnosis/Code",
    "Provider",
    "Details",
    "Plan ID",
]
_CLINICAL_RECORDS_MAP: dict[str, int] = {
    "patient_name": 1,
    "person_name": 1,
    "full_name": 1,
    "medical_record_number": 2,
    "mrn": 2,
    "date_of_birth": 3,
    "dob": 3,
    "icd10_diagnosis": 4,
    "diagnosis": 4,
    "diagnosis_code": 4,
    "procedure_code": 4,
    "provider_name": 5,
    "npi": 5,
    "lab_results": 6,
    "prescription": 6,
    "medication": 6,
    "health_plan_id": 7,
    "health_insurance_id": 7,
    "phone_number": 6,
    "phone": 6,
    "email": 6,
    "email_address": 6,
    "address": 6,
    "ssn": 6,
}

_PAYMENT_RECORDS_HEADERS = [
    "Transaction ID",
    "Date",
    "Cardholder",
    "Card Number",
    "CVV/Expiry",
    "Amount",
    "Merchant",
    "Status",
]
_PAYMENT_RECORDS_MAP: dict[str, int] = {
    "transaction_id": 0,
    "date": 1,
    "date_of_birth": 1,
    "cardholder_name": 2,
    "person_name": 2,
    "full_name": 2,
    "credit_card": 3,
    "credit_card_number": 3,
    "cvv": 4,
    "card_expiry": 4,
    "card_type": 4,
    "transaction_amount": 5,
    "amount": 5,
    "merchant_id": 6,
    "email": 7,
    "email_address": 7,
    "phone": 7,
    "phone_number": 7,
    "address": 7,
    "bank_account_number": 3,
    "bank_account": 3,
    "routing_number": 4,
    "swift_code": 4,
}

_LAYOUTS = [
    ("Employee Roster", _EMPLOYEE_ROSTER_HEADERS, _EMPLOYEE_ROSTER_MAP),
    ("Transaction Log", _TRANSACTION_LOG_HEADERS, _TRANSACTION_LOG_MAP),
    ("Customer List", _CUSTOMER_LIST_HEADERS, _CUSTOMER_LIST_MAP),
    ("Clinical Records", _CLINICAL_RECORDS_HEADERS, _CLINICAL_RECORDS_MAP),
    ("Payment Records", _PAYMENT_RECORDS_HEADERS, _PAYMENT_RECORDS_MAP),
]


def _pick_layout(
    scene: Scene, entities: dict[str, str]
) -> tuple[str, list[str], dict[str, int]]:
    """Heuristically choose the best spreadsheet layout for the entities."""
    doc_type = (scene.setting.document_type or "").lower()
    context = (scene.setting.context or "").lower()
    category = (scene.category or "").lower()
    hint = f"{doc_type} {context} {category}"

    # Check for clinical/PHI content
    phi_types = {"patient_name", "medical_record_number", "icd10_diagnosis",
                 "diagnosis", "npi", "health_plan_id", "lab_results",
                 "prescription", "procedure_code", "provider_name"}
    if any(et in phi_types for et in entities) or "phi" in hint or "clinical" in hint or "medical" in hint:
        return _LAYOUTS[3]  # Clinical Records

    # Check for PCI/payment content
    pci_types = {"credit_card_number", "cvv", "card_expiry", "cardholder_name",
                 "card_type", "merchant_id", "transaction_id", "transaction_amount"}
    if any(et in pci_types for et in entities) or "pci" in hint:
        return _LAYOUTS[4]  # Payment Records

    if "transaction" in hint or "payment" in hint or "financial" in hint:
        return _LAYOUTS[1]
    if "employee" in hint or "roster" in hint or "hr" in hint:
        return _LAYOUTS[0]
    if "customer" in hint or "client" in hint:
        return _LAYOUTS[2]

    # Fall back: pick the layout that maps the most entity types.
    best_idx = 0
    best_score = -1
    for i, (_, _, col_map) in enumerate(_LAYOUTS):
        score = sum(1 for et in entities if et.lower() in col_map)
        if score > best_score:
            best_score = score
            best_idx = i
    return _LAYOUTS[best_idx]


# ------------------------------------------------------------------ #
# Sensitivity helper
# ------------------------------------------------------------------ #
_SENSITIVITY_MAP: dict[str, str] = {
    "ssn": "high",
    "social_security_number": "high",
    "credit_card": "high",
    "credit_card_number": "high",
    "bank_account": "high",
    "bank_account_number": "high",
    "password": "high",
    "dob": "medium",
    "date_of_birth": "medium",
    "drivers_license": "high",
    "passport": "high",
    "passport_number": "high",
    "email": "medium",
    "email_address": "medium",
    "phone": "low",
    "phone_number": "low",
    "address": "medium",
    "name": "low",
    "full_name": "low",
}


def _sensitivity(entity_type: str) -> str:
    return _SENSITIVITY_MAP.get(entity_type.lower(), "medium")


# ------------------------------------------------------------------ #
# Filler value generators (deterministic, no randomness needed)
# ------------------------------------------------------------------ #
_FILLER_DEFAULTS: dict[str, list[str]] = {
    "Employee ID": ["E-1001", "E-1002", "E-1003", "E-1004", "E-1005", "E-1006", "E-1007", "E-1008"],
    "Customer ID": ["C-2001", "C-2002", "C-2003", "C-2004", "C-2005", "C-2006", "C-2007", "C-2008"],
    "Record ID": ["R-4001", "R-4002", "R-4003", "R-4004", "R-4005", "R-4006", "R-4007", "R-4008"],
    "Transaction ID": ["TXN-3001", "TXN-3002", "TXN-3003", "TXN-3004", "TXN-3005", "TXN-3006", "TXN-3007", "TXN-3008"],
    "Full Name": ["Alice Johnson", "Bob Martinez", "Carol Chen", "David Kim", "Eva Petrov", "Frank Okafor", "Grace Liu", "Henry Schultz"],
    "Name": ["Alice Johnson", "Bob Martinez", "Carol Chen", "David Kim", "Eva Petrov", "Frank Okafor", "Grace Liu", "Henry Schultz"],
    "Patient Name": ["Alice Johnson", "Bob Martinez", "Carol Chen", "David Kim", "Eva Petrov", "Frank Okafor", "Grace Liu", "Henry Schultz"],
    "Cardholder": ["Alice Johnson", "Bob Martinez", "Carol Chen", "David Kim", "Eva Petrov", "Frank Okafor", "Grace Liu", "Henry Schultz"],
    "Cardholder Name": ["Alice Johnson", "Bob Martinez", "Carol Chen", "David Kim", "Eva Petrov", "Frank Okafor", "Grace Liu", "Henry Schultz"],
    "Email": ["ajohnson@corp.com", "bmartinez@corp.com", "cchen@corp.com", "dkim@corp.com", "epetrov@corp.com", "fokafor@corp.com", "gliu@corp.com", "hschultz@corp.com"],
    "Phone": ["555-100-2001", "555-100-2002", "555-100-2003", "555-100-2004", "555-100-2005", "555-100-2006", "555-100-2007", "555-100-2008"],
    "Date": ["2024-01-15", "2024-02-20", "2024-03-10", "2024-04-05", "2024-05-12", "2024-06-08", "2024-07-22", "2024-08-30"],
    "Date of Birth": ["1985-03-12", "1990-07-25", "1978-11-03", "1995-01-18", "1982-09-30", "1988-05-14", "1992-12-07", "1976-06-22"],
    "Department": ["Engineering", "Sales", "Marketing", "Finance", "HR", "Operations", "Legal", "Support"],
    "Address": ["123 Oak St, Portland OR", "456 Elm Ave, Austin TX", "789 Pine Rd, Denver CO", "321 Maple Dr, Seattle WA", "654 Cedar Ln, Chicago IL", "987 Birch Ct, Miami FL", "147 Spruce Way, Boston MA", "258 Ash Blvd, Phoenix AZ"],
    "SSN": ["412-55-7831", "523-66-8942", "634-77-9053", "745-88-0164", "856-99-1275", "367-44-2386", "478-33-3497", "589-22-4508"],
    "MRN": ["MRN-12345678", "MRN-23456789", "MRN-34567890", "MRN-45678901", "MRN-56789012", "MRN-67890123", "MRN-78901234", "MRN-89012345"],
    "Diagnosis/Code": ["I10 - Hypertension", "E11.9 - Type 2 DM", "J06.9 - Acute URI", "M54.5 - Low back pain", "F32.9 - MDD", "K21.0 - GERD", "E78.5 - Dyslipidemia", "N39.0 - UTI"],
    "Provider": ["Dr. Sarah Mitchell, MD", "Dr. James Chen, DO", "Dr. Maria Garcia, MD", "Dr. Robert Kim, MD", "Dr. Lisa Johnson, DO", "Dr. David Lee, MD", "Dr. Amy Patel, MD", "Dr. Mark Wilson, MD"],
    "Details": ["Follow-up in 2 weeks", "Labs ordered", "Imaging pending", "Stable condition", "New medication started", "Referral placed", "Monitoring vitals", "Discharge planned"],
    "Plan ID": ["HP-ABC1234567", "HP-DEF2345678", "HP-GHI3456789", "HP-JKL4567890", "HP-MNO5678901", "HP-PQR6789012", "HP-STU7890123", "HP-VWX8901234"],
    "Passport/ID": ["P1001234", "P1005678", "P1009012", "P1003456", "P1007890", "P1002345", "P1006789", "P1000123"],
    "Tax/National ID": ["412-55-7831", "523-66-8942", "634-77-9053", "745-88-0164", "856-99-1275", "367-44-2386", "478-33-3497", "589-22-4508"],
    "Account Number": ["7283940156", "8394051267", "9405162378", "0516273489", "1627384590", "2738495601", "3849506712", "4950617823"],
    "Card Number": ["4532015112830366", "5425233430109903", "4716161626287988", "5390016632813025", "4929598027464614", "5186059863613718", "4024007198964305", "5375628095498529"],
    "CVV/Expiry": ["03/27", "06/28", "09/26", "12/27", "01/29", "04/26", "07/28", "10/27"],
    "Amount": ["$1,250.00", "$340.75", "$8,920.00", "$55.99", "$2,100.50", "$499.00", "$12,300.00", "$780.25"],
    "Merchant": ["Amazon", "Walmart", "Target", "Best Buy", "Home Depot", "Costco", "Apple Store", "Staples"],
    "Status": ["Completed", "Pending", "Completed", "Completed", "Pending", "Completed", "Completed", "Completed"],
    "Notes": ["VIP account", "New customer", "Renewal due", "Priority", "Standard", "Follow-up", "Active", "Review"],
}


def _filler(header: str, row_idx: int) -> str:
    """Return a plausible filler value for non-entity columns."""
    values = _FILLER_DEFAULTS.get(header)
    if values:
        return values[row_idx % len(values)]
    return ""


def build_document(
    builder: AnnotatedBuilder,
    scene: Scene,
    entities: dict[str, str],
    regulation: str,
    category: str,
) -> bytes:
    """Build a spreadsheet (.xlsx) with entities placed in appropriate columns.

    The AnnotatedBuilder receives tab-separated rows (header + data) so
    that the extracted-text character offsets align exactly with annotation
    spans.  The Excel workbook mirrors this content cell-for-cell.

    Args:
        builder: Tracks extracted text and annotation offsets.
        scene: Scene metadata.
        entities: Mapping of entity type to generated value.
        regulation: Primary regulation tag for annotations.
        category: Category label for annotations.

    Returns:
        The .xlsx file content as raw bytes.
    """

    sheet_title, headers, col_map = _pick_layout(scene, entities)
    num_cols = len(headers)

    # Decide how many data rows to produce (3-8).  We want at least one
    # row that contains a real entity, and we want entities spread across
    # multiple rows when possible.
    entity_items = list(entities.items())
    num_entities = len(entity_items)
    num_rows = max(3, min(8, num_entities + 2))

    # Pre-assign each entity to a (row, col).  If the entity type has a
    # known column we use it; otherwise we pick the first unused column
    # in a round-robin fashion.
    cell_assignments: dict[tuple[int, int], tuple[str, str]] = {}
    used_cols = set()
    unplaced: list[tuple[str, str]] = []

    for etype, evalue in entity_items:
        col_idx = col_map.get(etype.lower())
        if col_idx is not None:
            # Spread across rows: first available row for this column.
            for r in range(num_rows):
                if (r, col_idx) not in cell_assignments:
                    cell_assignments[(r, col_idx)] = (etype, evalue)
                    used_cols.add(col_idx)
                    break
            else:
                # All rows for this column are taken -- just stack on last row.
                cell_assignments[(num_rows - 1, col_idx)] = (etype, evalue)
        else:
            unplaced.append((etype, evalue))

    # Place unplaced entities in the last non-ID column of successive rows.
    fallback_col = num_cols - 1
    for i, (etype, evalue) in enumerate(unplaced):
        row = i % num_rows
        while (row, fallback_col) in cell_assignments:
            fallback_col = (fallback_col - 1) % num_cols
        cell_assignments[(row, fallback_col)] = (etype, evalue)

    # ------------------------------------------------------------------ #
    # Build extracted text (TSV) via the AnnotatedBuilder
    # ------------------------------------------------------------------ #
    # grid[row][col] holds the string that goes into each cell.
    grid: list[list[str]] = []
    for r in range(num_rows):
        row_cells: list[str] = []
        for c in range(num_cols):
            if (r, c) in cell_assignments:
                _, evalue = cell_assignments[(r, c)]
                row_cells.append(evalue)
            else:
                row_cells.append(_filler(headers[c], r))
        grid.append(row_cells)

    # Write header row into builder.
    for c, header in enumerate(headers):
        if c > 0:
            builder.add_text("\t")
        builder.add_text(header)
    builder.add_text("\n")

    # Write data rows into builder, emitting add_entity for entity cells.
    for r in range(num_rows):
        for c in range(num_cols):
            if c > 0:
                builder.add_text("\t")
            if (r, c) in cell_assignments:
                etype, evalue = cell_assignments[(r, c)]
                builder.add_entity(
                    value=evalue,
                    entity_type=etype,
                    regulation=regulation,
                    sensitivity=_sensitivity(etype),
                    category=category,
                )
            else:
                builder.add_text(grid[r][c])
        if r < num_rows - 1:
            builder.add_text("\n")

    # ------------------------------------------------------------------ #
    # Build the .xlsx workbook with the same cell data
    # ------------------------------------------------------------------ #
    wb = Workbook()
    ws = wb.active
    ws.title = sheet_title

    # Style the header row.
    header_font = Font(name="Calibri", bold=True, size=11, color="FFFFFF")
    header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")

    for c, header in enumerate(headers, start=1):
        cell = ws.cell(row=1, column=c, value=header)
        cell.font = header_font
        cell.fill = header_fill

    # Data rows.
    for r, row_cells in enumerate(grid, start=2):
        for c, value in enumerate(row_cells, start=1):
            ws.cell(row=r, column=c, value=value)

    # Auto-size columns (approximate).
    for c, header in enumerate(headers, start=1):
        max_len = len(header)
        for r in range(len(grid)):
            cell_len = len(grid[r][c - 1])
            if cell_len > max_len:
                max_len = cell_len
        ws.column_dimensions[ws.cell(row=1, column=c).column_letter].width = max_len + 4

    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()
