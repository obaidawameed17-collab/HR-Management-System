import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "employees.json"
DEMO_FILE = BASE_DIR / "data.json"


def load_demo_employees():

    with open(DEMO_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def load_employees():

    if not DATA_FILE.exists():
        return load_demo_employees()

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_employees(employees):

    temp_file = DATA_FILE.with_suffix(".tmp")

    with open(temp_file, "w", encoding="utf-8") as file:
        json.dump(employees, file, indent=4, ensure_ascii=False)

    temp_file.replace(DATA_FILE)