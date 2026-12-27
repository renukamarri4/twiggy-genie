
import json
from pathlib import Path

from app.database import SessionLocal
from app.models import Restaurant, Dish


DATA_DIR = (
    Path(__file__).resolve().parents[2]
    / "dataset"
    / "twiggy_genie_v1"
)


def load_json(filename):
    file_path = DATA_DIR / filename

    if not file_path.exists():
        raise FileNotFoundError(f"Dataset file not found: {file_path}")

    with file_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def import_data():
    restaurants = load_json("restaurants.json")
    dishes = load_json("dishes.json")

    db = SessionLocal()

    try:
        db.query(Dish).delete()
        db.query(Restaurant).delete()

        for item in restaurants:
            db.add(Restaurant(**item))

        db.flush()

        for item in dishes:
            db.add(Dish(**item))

        db.commit()

        print(f"Imported restaurants: {db.query(Restaurant).count()}")
        print(f"Imported dishes: {db.query(Dish).count()}")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    import_data()
