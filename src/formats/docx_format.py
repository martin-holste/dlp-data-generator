"""DOCX binary format template for DLP dataset creator.

Produces a Word document (.docx) and builds an extracted text representation
whose character offsets align with annotations tracked by the AnnotatedBuilder.
"""

from io import BytesIO

from docx import Document
from docx.shared import Pt

from src.annotated_builder import AnnotatedBuilder
from src.formats.utils import date_from_scene, strip_trailing_period
from src.models import Scene


def build_document(
    builder: AnnotatedBuilder,
    scene: Scene,
    entities: dict[str, str],
    regulation: str,
    category: str,
) -> bytes:
    """Build a professional business letter/report as a .docx file.

    The AnnotatedBuilder is used to produce an extracted-text representation
    with accurate character offsets for every entity.  The Word document is
    then constructed to contain the same textual content so that downstream
    consumers can map annotations back to the binary file.

    Args:
        builder: Tracks extracted text and annotation offsets.
        scene: Scene metadata (title, persona, setting, entities_to_include).
        entities: Mapping of entity type to generated value.
        regulation: Primary regulation tag for annotations.
        category: Category label for annotations.

    Returns:
        The .docx file content as raw bytes.
    """

    persona = scene.persona
    title = scene.title
    doc_date = date_from_scene(scene)

    # ------------------------------------------------------------------ #
    # Decide on a sensitivity level per entity type
    # ------------------------------------------------------------------ #
    _sensitivity_map: dict[str, str] = {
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
        return _sensitivity_map.get(entity_type.lower(), "medium")

    # ------------------------------------------------------------------ #
    # Build the extracted text via the AnnotatedBuilder
    # ------------------------------------------------------------------ #
    # All text flows through the builder so character offsets stay correct.
    # The .docx is later constructed from the same extracted text.

    def _add_text(text: str) -> None:
        builder.add_text(text)

    def _add_entity(value: str, entity_type: str) -> None:
        builder.add_entity(
            value=value,
            entity_type=entity_type,
            regulation=regulation,
            sensitivity=_sensitivity(entity_type),
            category=category,
        )

    # -- Title ---------------------------------------------------------
    _add_text(title)
    _add_text("\n\n")

    # -- Date ----------------------------------------------------------
    _add_text(doc_date)
    _add_text("\n\n")

    # -- From / header block -------------------------------------------
    from_line = f"From: {persona.name}"
    if persona.role:
        from_line += f", {persona.role}"
    if persona.department:
        from_line += f", {persona.department}"
    _add_text(from_line)
    _add_text("\n")

    if persona.organization:
        org_line = f"Organization: {persona.organization}"
        _add_text(org_line)
        _add_text("\n")

    _add_text("\n")

    # -- Body paragraphs with entities woven in ------------------------
    entity_items = list(entities.items())
    total = len(entity_items)

    if total == 0:
        body = "This document contains no sensitive data fields."
        _add_text(body)
        _add_text("\n")
    else:
        # Opening paragraph
        context = strip_trailing_period(scene.setting.context or "matter at hand")
        opener = (
            f"Please find below the details pertaining to the "
            f"{context}. "
            f"This document has been prepared for internal review."
        )
        _add_text(opener)
        _add_text("\n\n")

        # Distribute entities across several short paragraphs.
        # Group into chunks of 1-3 entities per paragraph.
        chunk_size = max(1, min(3, (total + 2) // 3))
        idx = 0
        para_num = 0
        while idx < total:
            chunk = entity_items[idx : idx + chunk_size]
            idx += chunk_size
            para_num += 1

            for i, (etype, evalue) in enumerate(chunk):
                label = etype.replace("_", " ").title()
                if i == 0 and para_num > 1:
                    _add_text("\n")
                prefix = f"The {label} on file is "
                _add_text(prefix)
                _add_entity(evalue, etype)
                _add_text(". ")

        _add_text("\n\n")

        # Closing paragraph
        closer = (
            "Please handle the above information in accordance with "
            f"applicable {regulation} requirements. "
            "Do not redistribute without authorization."
        )
        _add_text(closer)
        _add_text("\n")

    # -- Signature block -----------------------------------------------
    _add_text("\n")
    sig = f"Regards,\n{persona.name}"
    if persona.role:
        sig += f"\n{persona.role}"
    if persona.organization:
        sig += f"\n{persona.organization}"
    _add_text(sig)
    _add_text("\n")

    # ------------------------------------------------------------------ #
    # Build the .docx from the extracted text
    # ------------------------------------------------------------------ #
    extracted_text, _ = builder.build()

    doc = Document()

    style = doc.styles["Normal"]
    font = style.font
    font.name = "Calibri"
    font.size = Pt(11)

    # Split extracted text into paragraphs on double-newlines, then on
    # single newlines within those blocks.
    blocks = extracted_text.split("\n\n")
    for i, block in enumerate(blocks):
        block = block.strip("\n")
        if not block:
            continue
        if i == 0:
            # First block is the title
            doc.add_heading(block, level=1)
        else:
            for sub_line in block.split("\n"):
                if sub_line.strip():
                    doc.add_paragraph(sub_line.strip())

    buf = BytesIO()
    doc.save(buf)
    return buf.getvalue()
