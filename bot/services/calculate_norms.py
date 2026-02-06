from typing import Literal

WorkoutType = Literal["бег", "ходьба", "велосипед"]


def calculate_water_norm(
    weight_kg: int,
    activity_minutes: int,
    temperature_c: float,
) -> int:
    water_ml = weight_kg * 30
    water_ml += (activity_minutes // 30) * 500

    if temperature_c > 25:
        water_ml += 700

    return water_ml


def calculate_calorie_norm(
    weight_kg: int,
    height_cm: int,
    age: int,
    activity_minutes: int,
) -> int:
    base = 10 * weight_kg + 6.25 * height_cm - 5 * age
    activity_bonus = min(400, activity_minutes * 5)
    return int(base + activity_bonus)


def calculate_workout_calories(
    workout: WorkoutType,
    minutes: int,
) -> int:
    rates = {
        "бег": 10,
        "ходьба": 5,
        "велосипед": 8,
    }
    return rates.get(workout, 6) * minutes
