
from datetime import datetime, timezone

# Preliminary prototype ranges in days, not validated guarantees.
SHELF_LIFE_DAYS = {
    "tomato": {
        "room_temperature": (3, 7),
        "low_temperature": (7, 14),
        "refrigeration": (7, 14),
    },
    "avocado": {
        "room_temperature": (2, 5),
        "low_temperature": (5, 10),
        "refrigeration": (5, 10),
    },
    "banana": {
        "room_temperature": (2, 7),
        "low_temperature": (5, 10),
        "refrigeration": (5, 10),
    },
}


def predict_shelf_life(
    crop: str,
    storage_method: str,
    harvest_time: datetime,
    temperature_c: float | None = None,
    humidity_percent: float | None = None,
) -> dict:
    """Return a preliminary shelf-life estimate for a supported crop."""

    crop = crop.strip().lower()
    method = storage_method.strip().lower()

    if crop not in SHELF_LIFE_DAYS:
        return {
            "status": "unavailable",
            "message": f"No estimate is configured for {crop}.",
        }

    if method not in SHELF_LIFE_DAYS[crop]:
        return {
            "status": "unavailable",
            "message": (
                f"No estimate is configured for '{method}' "
                f"for {crop}. Use room_temperature, "
                "low_temperature, or refrigeration."
            ),
        }

    minimum_days, maximum_days = SHELF_LIFE_DAYS[crop][method]

    # This is a basic estimate only. Do not imply that temperature
    # and humidity have been scientifically calibrated.
    now = datetime.now(timezone.utc)

    if harvest_time.tzinfo is None:
        harvest_time = harvest_time.replace(tzinfo=timezone.utc)
    else:
        harvest_time = harvest_time.astimezone(timezone.utc)

    elapsed_days = max(
        0,
        (now - harvest_time).total_seconds() / 86400,
    )

    remaining_minimum = max(0, round(minimum_days - elapsed_days, 1))
    remaining_maximum = max(0, round(maximum_days - elapsed_days, 1))

    return {
        "status": "estimated",
        "crop": crop,
        "storage_method": method,
        "estimated_total_days": {
            "minimum": minimum_days,
            "maximum": maximum_days,
        },
        "estimated_remaining_days": {
            "minimum": remaining_minimum,
            "maximum": remaining_maximum,
        },
        "temperature_c": temperature_c,
        "humidity_percent": humidity_percent,
        "warning": (
            "Preliminary rule-based estimate, not scientifically "
            "validated. Actual shelf life depends on ripeness, "
            "variety, handling, and storage conditions. Inspect "
            "produce for deterioration; this estimate does not "
            "establish food safety."
        ),
    }
