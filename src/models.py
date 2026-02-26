from __future__ import annotations

from typing import Optional

from pydantic import BaseModel


class Persona(BaseModel):
    name: str
    role: str
    department: str = ""
    organization: str = ""
    location: str = ""


class Setting(BaseModel):
    context: str
    platform: str = ""
    intended_platform: str = ""
    device: str = ""
    document_type: str = "memo"
    format: str = "txt"


class EntitySpec(BaseModel):
    type: str


class Scene(BaseModel):
    scene_id: str
    category: str
    subcategory: str = ""
    title: str
    persona: Persona
    setting: Setting
    entities_to_include: list[EntitySpec]
    regulations: list[str] = []


class Annotation(BaseModel):
    entity_type: str
    value: str
    start: int
    end: int
    regulation: str
    sensitivity: str
    category: str = ""


class EntitySummary(BaseModel):
    total_entities: int
    entity_types: list[str]
    regulations_triggered: list[str]


class DocumentMetadata(BaseModel):
    document_id: str
    scene_id: str
    category: str
    subcategory: str = ""
    title: str
    scenario: str
    format: str
    regulations: list[str]
    persona: dict
    annotations: list[Annotation]
    entity_summary: EntitySummary


class GeneratedDocument(BaseModel):
    document_id: str
    scene: Scene
    text: str
    annotations: list[Annotation]
    binary_content: Optional[bytes] = None
    extracted_text: Optional[str] = None

    class Config:
        arbitrary_types_allowed = True
