import pytest

from app.services.calories import calculate_kcal_target


def test_mifflin_st_jeor_uses_sex_coefficient_and_activity_factor() -> None:
    female = calculate_kcal_target(8, 28, 128, "female", "moderate")
    male = calculate_kcal_target(8, 28, 128, "male", "moderate")
    assert female == 1362
    assert male == 1620


def test_activity_level_must_be_known() -> None:
    with pytest.raises(KeyError):
        calculate_kcal_target(8, 28, 128, "female", "unknown")  # type: ignore[arg-type]
