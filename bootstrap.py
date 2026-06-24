import os
from pathlib import Path
from typing import List

# Ορισμός των φακέλων που πρέπει να δημιουργηθούν
DIRECTORIES_TO_CREATE: List[str] = [
    "src",
    "src/domain",
    "src/use_cases",
    "src/use_cases/ports",
    "src/adapters",
    "src/adapters/db",
    "src/adapters/storage",
    "src/adapters/web",
    "src/adapters/web/routes",
    "src/adapters/web/schemas",
    "src/adapters/web/static/css",
    "src/adapters/web/templates",
    "src/adapters/web/templates/components",
    "src/uploads",
]

# Ορισμός των αρχείων που πρέπει να δημιουργηθούν (άδεια)
FILES_TO_CREATE: List[str] = [
    ".env",
    ".gitignore",
    "pyproject.toml",
    "README.md",
    "src/__init__.py",
    "src/main.py",
    "src/config.py",
    "src/domain/__init__.py",
    "src/domain/models.py",
    "src/domain/exceptions.py",
    "src/use_cases/__init__.py",
    "src/use_cases/expense_service.py",
    "src/use_cases/file_service.py",
    "src/use_cases/ports/__init__.py",
    "src/use_cases/ports/db_port.py",
    "src/use_cases/ports/storage_port.py",
    "src/adapters/__init__.py",
    "src/adapters/db/__init__.py",
    "src/adapters/db/session.py",
    "src/adapters/db/models.py",
    "src/adapters/db/repository.py",
    "src/adapters/storage/__init__.py",
    "src/adapters/storage/local_storage.py",
    "src/adapters/web/__init__.py",
    "src/adapters/web/routes/__init__.py",
    "src/adapters/web/routes/expenses.py",
    "src/adapters/web/routes/attachments.py",
    "src/adapters/web/schemas/__init__.py",
    "src/adapters/web/schemas/expense_schemas.py",
    "src/adapters/web/schemas/attachment_schemas.py",
    "src/adapters/web/static/css/style.css",
    "src/adapters/web/templates/base.html",
    "src/adapters/web/templates/index.html",
    "src/adapters/web/templates/components/expense_row.html",
    "src/adapters/web/templates/components/file_preview.html",
    "src/adapters/web/templates/components/stats_card.html",
]


def create_structure() -> None:
    """
    Δημιουργεί τη δομή φακέλων και τα κενά αρχεία για την εφαρμογή Expense Tracker
    ακολουθώντας τις αρχές του Clean Architecture.
    """
    print("Έναρξη δημιουργίας δομής φακέλων...")

    # 1. Δημιουργία των φακέλων
    for dir_path_str in DIRECTORIES_TO_CREATE:
        dir_path: Path = Path(dir_path_str)
        # Το parents=True δημιουργεί και τους ενδιάμεσους φακέλους αν δεν υπάρχουν
        # Το exist_ok=True αποτρέπει το σφάλμα αν ο φάκελος υπάρχει ήδη
        dir_path.mkdir(parents=True, exist_ok=True)
        print(f"Δημιουργήθηκε ο φάκελος: {dir_path}")

    print("\nΈναρξη δημιουργίας αρχείων...")

    # 2. Δημιουργία των άδειων αρχείων
    for file_path_str in FILES_TO_CREATE:
        file_path: Path = Path(file_path_str)
        # Δημιουργία του αρχείου. Αν υπάρχει ήδη, δεν το αντικαθιστά ούτε το διαγράφει
        file_path.touch(exist_ok=True)
        print(f"Δημιουργήθηκε το αρχείο: {file_path}")

    print("\nΗ δομή της εφαρμογής δημιουργήθηκε επιτυχώς.")


if __name__ == "__main__":
    create_structure()