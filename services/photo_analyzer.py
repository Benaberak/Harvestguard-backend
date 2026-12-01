
from pathlib import Path

from PIL import Image
from transformers import pipeline

# Load the agricultural produce classifier once.
MODEL_NAME = "jazzmacedo/fruits-and-vegetables-detector-36"

classifier = pipeline(
    "image-classification",
    model=MODEL_NAME,
    top_k=5,
)


def analyze_photo(image_path: str) -> dict:
    """Identify likely fruit or vegetable categories in an image."""
    path = Path(image_path)

    if not path.is_file():
        return {
            "status": "error",
            "message": f"Image file not found: {path}",
        }

    try:
        with Image.open(path) as image:
            image = image.convert("RGB")
            predictions = classifier(image)

        results = [
            {
                "label": item["label"],
                "confidence": round(float(item["score"]), 4),
            }
            for item in predictions
        ]

        return {
            "status": "success",
            "model": MODEL_NAME,
            "predictions": results,
            "warning": (
                "Predictions identify likely produce categories only. "
                "They do not diagnose spoilage or establish remaining "
                "shelf life."
            ),
        }

    except Exception as error:
        return {
            "status": "error",
            "message": str(error),
        }
