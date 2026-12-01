
from services.photo_analyzer import analyze_photo

photo_path = "test.jpg"

print("Loading and running HarvestGuard AI...")
result = analyze_photo(photo_path)

print("\nAI Analysis Result:")
print(result)
