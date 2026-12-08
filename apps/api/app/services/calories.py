from typing import Literal

ActivityLevel = Literal["sedentary", "light", "moderate", "high", "very_high"]
ACTIVITY_FACTORS: dict[ActivityLevel, float] = {
    "sedentary": 1.2,
    "light": 1.375,
    "moderate": 1.55,
    "high": 1.725,
    "very_high": 1.9,
}


def calculate_kcal_target(
    age: int,
    weight_kg: float,
    height_cm: float,
    sex: Literal["female", "male"],
    activity_level: ActivityLevel,
) -> int:
    sex_coefficient = -161 if sex == "female" else 5
    basal = 10 * weight_kg + 6.25 * height_cm - 5 * age + sex_coefficient
    target = round(basal * ACTIVITY_FACTORS[activity_level])
    if target <= 0:
        raise ValueError("El objetivo energético estimado debe ser positivo.")
    return target
