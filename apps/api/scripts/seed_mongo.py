from app.db.mongo import get_catalog
from app.db.seed import seed_catalog


if __name__ == "__main__":
    seed_catalog(get_catalog())
    print("Seed de 20 ingredientes y 20 platos completado.")
