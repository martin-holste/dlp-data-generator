import json
import sys
from pathlib import Path

import yaml
from faker import Faker

from src.models import DocumentMetadata, EntitySummary, GeneratedDocument
from src.scene_builder import build_all_scenes, CATEGORY_LOCALES
from src.scene_loader import load_all_scenes
from src.generators.general_pii import GeneralPIIGenerator
from src.generators.country_pii import CountryPIIGenerator
from src.generators.phi import PHIGenerator
from src.generators.sox_glba import SOXGLBAGenerator
from src.generators.pci import PCIGenerator


COUNTRY_CATEGORIES = {"us_pii", "uk_pii", "france_pii", "germany_pii", "japan_pii", "china_pii", "india_pii"}


def get_generator(category: str, fake: Faker):
    if category == "general_pii":
        return GeneralPIIGenerator(fake)
    elif category in COUNTRY_CATEGORIES:
        return CountryPIIGenerator(fake, category)
    elif category == "phi":
        return PHIGenerator(fake)
    elif category == "sox_glba":
        return SOXGLBAGenerator(fake)
    elif category == "pci":
        return PCIGenerator(fake)
    else:
        return GeneralPIIGenerator(fake)


def get_file_extension(scene_format: str) -> str:
    ext_map = {
        "eml": ".eml",
        "csv": ".csv",
        "txt": ".txt",
        "docx": ".docx",
        "xlsx": ".xlsx",
    }
    return ext_map.get(scene_format, ".txt")


def build_metadata(doc: GeneratedDocument) -> DocumentMetadata:
    scene = doc.scene
    entity_types = list({a.entity_type for a in doc.annotations})
    regs = list({a.regulation for a in doc.annotations if a.regulation})

    return DocumentMetadata(
        document_id=doc.document_id,
        scene_id=scene.scene_id,
        category=scene.category,
        subcategory=scene.subcategory,
        title=scene.title,
        scenario=scene.setting.context.strip(),
        format=scene.setting.format,
        regulations=scene.regulations,
        persona={
            "name": scene.persona.name,
            "role": scene.persona.role,
            "organization": scene.persona.organization,
        },
        annotations=doc.annotations,
        entity_summary=EntitySummary(
            total_entities=len(doc.annotations),
            entity_types=sorted(entity_types),
            regulations_triggered=sorted(regs),
        ),
    )


def write_document(doc: GeneratedDocument, output_dir: Path, doc_num: int) -> dict:
    category_dir = output_dir / doc.scene.category
    category_dir.mkdir(parents=True, exist_ok=True)

    ext = get_file_extension(doc.scene.setting.format)
    base_name = f"doc_{doc_num:03d}"

    if doc.binary_content is not None:
        doc_path = category_dir / f"{base_name}{ext}"
        doc_path.write_bytes(doc.binary_content)

        extracted_path = category_dir / f"{base_name}_extracted.txt"
        extracted_path.write_text(doc.extracted_text or doc.text, encoding="utf-8")
    else:
        doc_path = category_dir / f"{base_name}{ext}"
        doc_path.write_text(doc.text, encoding="utf-8")

    metadata = build_metadata(doc)
    meta_path = category_dir / f"{base_name}_meta.json"
    meta_path.write_text(
        json.dumps(metadata.model_dump(), indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    return {
        "document_id": doc.document_id,
        "category": doc.scene.category,
        "file": str(doc_path.relative_to(output_dir)),
        "meta": str(meta_path.relative_to(output_dir)),
        "entities": len(doc.annotations),
        "format": doc.scene.setting.format,
    }


def validate_annotations(doc: GeneratedDocument) -> list[str]:
    """Validate that all annotation positions are correct."""
    errors = []
    text = doc.extracted_text if doc.extracted_text else doc.text
    for ann in doc.annotations:
        extracted = text[ann.start:ann.end]
        if extracted != ann.value:
            errors.append(
                f"  Annotation mismatch for {ann.entity_type}: "
                f"expected '{ann.value}' at [{ann.start}:{ann.end}], "
                f"got '{extracted}'"
            )
    return errors


def main():
    config_path = Path("config.yaml")
    if not config_path.exists():
        print("ERROR: config.yaml not found")
        sys.exit(1)

    with open(config_path) as f:
        config = yaml.safe_load(f)

    seed = config["generation"]["seed"]
    output_dir = Path(config["output"]["directory"])
    output_dir.mkdir(parents=True, exist_ok=True)

    scenes_dir = "scenes"

    print("=== DLP Dataset Creator ===")
    print(f"Seed: {seed}")
    print()

    print("Step 1: Building scenes...")
    build_all_scenes(scenes_dir, seed=seed)

    print("Step 2: Loading scenes...")
    all_scenes = load_all_scenes(scenes_dir)
    total_scenes = sum(len(s) for s in all_scenes.values())
    print(f"  Loaded {total_scenes} scenes across {len(all_scenes)} categories")

    print("Step 3: Generating documents...")
    summary_docs = []
    total_errors = 0
    total_generated = 0

    for category, scenes in sorted(all_scenes.items()):
        cat_config = config["categories"].get(category, {})
        if not cat_config.get("enabled", True):
            print(f"  Skipping {category} (disabled)")
            continue

        locale = CATEGORY_LOCALES.get(category, "en_US")
        fake = Faker(locale)
        Faker.seed(seed)
        fake.seed_instance(seed)
        generator = get_generator(category, fake)

        print(f"  Generating {category}: {len(scenes)} documents...")
        for i, scene in enumerate(scenes, 1):
            doc = generator.generate(scene)

            errors = validate_annotations(doc)
            if errors:
                total_errors += len(errors)
                print(f"    WARNING: {scene.scene_id} has annotation issues:")
                for err in errors:
                    print(err)

            doc_info = write_document(doc, output_dir, i)
            summary_docs.append(doc_info)
            total_generated += 1

    print()
    print(f"Step 4: Writing summary...")
    summary = {
        "total_documents": total_generated,
        "total_annotation_errors": total_errors,
        "categories": {},
        "documents": summary_docs,
    }

    for category in sorted(all_scenes.keys()):
        cat_docs = [d for d in summary_docs if d["category"] == category]
        total_entities = sum(d["entities"] for d in cat_docs)
        summary["categories"][category] = {
            "documents": len(cat_docs),
            "total_entities": total_entities,
        }

    summary_path = output_dir / "summary.json"
    summary_path.write_text(
        json.dumps(summary, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print()
    print("=== Generation Complete ===")
    print(f"Total documents: {total_generated}")
    print(f"Annotation errors: {total_errors}")
    print(f"Output directory: {output_dir}")
    if total_errors > 0:
        print(f"WARNING: {total_errors} annotation alignment issues found")


if __name__ == "__main__":
    main()
