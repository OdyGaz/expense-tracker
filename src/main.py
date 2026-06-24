from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncGenerator
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

# Εισαγωγή ρυθμίσεων και adapters (θα υλοποιηθούν στα επόμενα βήματα)
from src.config import settings
from src.adapters.db.session import init_db
from src.adapters.web.routes.expenses import router as expenses_router
from src.adapters.web.routes.attachments import router as attachments_router


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Διαχειρίζεται τον κύκλο ζωής (lifespan) της FastAPI εφαρμογής.
    Εκτελεί ενέργειες κατά την εκκίνηση (startup) και τον τερματισμό (shutdown).
    """
    print("Εκκίνηση εφαρμογής: Προετοιμασία συστήματος...")

    # 1. Αρχικοποίηση της βάσης δεδομένων SQLite (Δημιουργία πινάκων αν δεν υπάρχουν)
    try:
        init_db()
        print("Η βάση δεδομένων αρχικοποιήθηκε επιτυχώς.")
    except Exception as e:
        print(f"Σφάλμα κατά την αρχικοποίηση της βάσης δεδομένων: {e}")

    # 2. Διασφάλιση ότι ο φάκελος των μεταφορτώσεων (uploads) υπάρχει τοπικά
    upload_path: Path = Path(settings.UPLOAD_DIR)
    upload_path.mkdir(parents=True, exist_ok=True)
    print(f"Ο φάκελος αποθήκευσης αρχείων είναι έτοιμος: {upload_path.resolve()}")

    yield  # Στο σημείο αυτό η εφαρμογή εκτελείται και δέχεται αιτήματα

    print("Τερματισμός εφαρμογής: Καθαρισμός πόρων...")


# Δημιουργία της FastAPI εφαρμογής με τις ρυθμίσεις μας
app = FastAPI(
    title="Expense Tracker",
    description="Μια Clean Architecture εφαρμογή για γρήγορη καταγραφή εξόδων",
    version="0.1.0",
    lifespan=lifespan,
    debug=settings.DEBUG,
)

# Υπολογισμός της απόλυτης διαδρομής για τον φάκελο των στατικών αρχείων
BASE_DIR: Path = Path(__file__).resolve().parent
STATIC_DIR: Path = BASE_DIR / "adapters" / "web" / "static"

# Προσάρτηση (mount) των στατικών αρχείων (CSS, εικόνες) για να είναι προσβάσιμα από τον browser
# Παράδειγμα: http://127.0.0.1:8000/static/css/style.css
app.mount(
    "/static",
    StaticFiles(directory=str(STATIC_DIR)),
    name="static",
)

# Ενσωμάτωση των routers (διαδρομών) της εφαρμογής μας
app.include_router(expenses_router)
app.include_router(attachments_router)