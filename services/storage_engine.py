
SUPPORTED_CROPS = {"tomato", "avocado", "banana"}

# Initial prototype rules only.
# Verify crop-specific suitability before real-world use.
STORAGE_OPTIONS = [
    {
        "id": "sorting",
        "name": "Sort and separate damaged produce",
        "crops": {"tomato", "avocado", "banana"},
        "budget": "low",
        "electricity": False,
        "space": "low",
        "materials": set(),
        "reason": (
            "Separating visibly damaged produce can help "
            "prevent damaged items from affecting handling "
            "and storage decisions for the rest."
        ),
        "limitation": (
            "Does not stop deterioration and requires "
            "regular inspection."
        ),
    },
    {
        "id": "shade",
        "name": "Move produce away from direct sunlight",
        "crops": {"tomato", "avocado", "banana"},
        "budget": "low",
        "electricity": False,
        "space": "low",
        "materials": set(),
        "reason": (
            "Can reduce direct solar heating while produce "
            "awaits its next handling or storage step."
        ),
        "limitation": (
            "Shade alone does not control temperature "
            "or guarantee a longer shelf life."
        ),
    },
    {
        "id": "clean_ventilated_crates",
        "name": "Use clean, suitable ventilated crates",
        "crops": {"tomato", "avocado", "banana"},
        "budget": "medium",
        "electricity": False,
        "space": "medium",
        "materials": {"suitable_crates"},
        "reason": (
            "Suitable crates may improve handling and "
            "reduce compression compared with unsuitable "
            "containers."
        ),
        "limitation": (
            "Crate design, stacking and ventilation must "
            "be appropriate for the particular crop."
        ),
    },
]


def find_storage_options(
    crop: str,
    budget: str,
    electricity_available: bool,
    available_space: str,
    available_materials: list[str],
):
    crop = crop.lower().strip()
    budget = budget.lower().strip()
    available_space = available_space.lower().strip()
    materials = set(available_materials)

    if crop not in SUPPORTED_CROPS:
        raise ValueError(
            f"Unsupported crop. Choose from: "
            f"{', '.join(sorted(SUPPORTED_CROPS))}"
        )

    if budget not in {"low", "medium", "high"}:
        raise ValueError("Budget must be low, medium, or high.")

    if available_space not in {"low", "medium", "high"}:
        raise ValueError(
            "Available space must be low, medium, or high."
        )

    budget_rank = {"low": 1, "medium": 2, "high": 3}
    space_rank = {"low": 1, "medium": 2, "high": 3}

    feasible = []
    excluded = []

    for option in STORAGE_OPTIONS:
        reasons = []

        if crop not in option["crops"]:
            reasons.append("Not listed for this crop")

        if budget_rank[budget] < budget_rank[option["budget"]]:
            reasons.append("Estimated cost category exceeds budget")

        if space_rank[available_space] < space_rank[option["space"]]:
            reasons.append("Insufficient available space")

        if option["electricity"] and not electricity_available:
            reasons.append("Requires electricity")

        missing_materials = option["materials"] - materials
        if missing_materials:
            reasons.append(
                "Missing materials: "
                + ", ".join(sorted(missing_materials))
            )

        if reasons:
            excluded.append({
                "option": option["name"],
                "reasons": reasons,
            })
        else:
            feasible.append({
                "id": option["id"],
                "name": option["name"],
                "reason": option["reason"],
                "limitation": option["limitation"],
                "estimated_cost_category": option["budget"],
            })

    return {
        "crop": crop,
        "feasible_options": feasible,
        "excluded_options": excluded,
        "notice": (
            "Prototype results. Crop-specific storage "
            "suitability and local costs require verification."
        ),
    }
