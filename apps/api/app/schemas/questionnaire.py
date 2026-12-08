from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class QuestionnaireInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    eating_habits: dict[str, object]
    preferred_foods: list[str] = Field(max_length=30)
    child_name: str = Field(min_length=1, max_length=100)
    child_age: int = Field(ge=1, le=18)
    child_weight_kg: float = Field(ge=5, le=200)
    child_height_cm: float = Field(ge=40, le=230)
    sex_for_equation: Literal["female", "male"]
    activity_level: Literal["sedentary", "light", "moderate", "high", "very_high"]
    consent_accepted: Literal[True]

    @field_validator("preferred_foods")
    @classmethod
    def normalize_foods(cls, foods: list[str]) -> list[str]:
        import unicodedata

        def normalize(food: str) -> str:
            decomposed = unicodedata.normalize("NFKD", food.strip().casefold())
            return "".join(char for char in decomposed if not unicodedata.combining(char))

        return list(dict.fromkeys(normalize(food) for food in foods if food.strip()))

    @field_validator("child_name")
    @classmethod
    def clean_child_name(cls, value: str) -> str:
        clean = value.strip()
        if not clean:
            raise ValueError("El nombre no puede estar vacío.")
        return clean


class QuestionnaireCreated(BaseModel):
    session_id: str
    kcal_target: int
    kcal_target_is_estimate: Literal[True] = True
    created_at: str
