from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from src.config import settings

# 1. Ρύθμιση ειδικών παραμέτρων για την SQLite.
# Το "check_same_thread": False είναι απαραίτητο για την SQLite στην Python,
# καθώς επιτρέπει σε διαφορετικά async threads του FastAPI να αποκτούν πρόσβαση στη βάση.
connect_args = {}
if settings.DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

# 2. Δημιουργία της μηχανής (engine) του SQLAlchemy.
# Το settings.DEBUG ορίζει αν θα εκτυπώνονται όλα τα SQL queries στην κονσόλα (echo).
engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    echo=settings.DEBUG,
)

# 3. Δημιουργία του SessionLocal.
# Κάθε κλήση του SessionLocal() παράγει μια νέα, αυτόνομη συνεδρία (Session) με τη βάση.
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


# 4. Ορισμός της βασικής κλάσης (Declarative Base) για το SQLAlchemy 2.0.
# Όλα τα ORM μοντέλα μας θα κληρονομούν από αυτή την κλάση.
class Base(DeclarativeBase):
    pass


# 5. Συνάρτηση αρχικοποίησης (αρχική δημιουργία πινάκων)
def init_db() -> None:
    """
    Αρχικοποιεί τη βάση δεδομένων δημιουργώντας όλους τους πίνακες.
    Εισάγει δυναμικά τα μοντέλα ORM ώστε να καταγραφούν στο Base.metadata
    πριν εκτελεστεί το create_all.
    """
    # Εισαγωγή του αρχείου models.py των adapters για να "καταγραφούν" οι πίνακες
    import src.adapters.db.models  # noqa: F401

    Base.metadata.create_all(bind=engine)


# 6. Dependency Helper για το FastAPI
def get_db() -> Generator[Session, None, None]:
    """
    Generator συνάρτηση που παρέχει μια ασφαλή συνεδρία (Session) βάσης δεδομένων
    για κάθε HTTP αίτημα και εξασφαλίζει το κλείσιμό της μετά την ολοκλήρωση.
    """
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()