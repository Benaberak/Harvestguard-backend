
from PIL import Image
from transformers import pipeline

print("Loading fruit and vegetable model...")

classifier = pipeline(
    "image-classification",
    model="jazzmacedo/fruits-and-vegetables-detector-36",
    top_k=5,
)

print("Model loaded. Analyzing test.jpg...")

results = classifier("test.jpg")

for result in results:
    print(
        f"{result['label']}: "
        f"{result['score']:.2%}"
    )
