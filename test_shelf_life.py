from datetime import datetime, timezone
from services.shelf_life import predict_shelf_life

result = predict_shelf_life(
    crop="tomato",
    storage_method="low_temperature",
    harvest_time=datetime.now(timezone.utc),
    temperature_c=25,
    humidity_percent=70,
)

print("HarvestGuard Shelf-Life Test")
print(result)