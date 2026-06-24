from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

# Υπολογισμός της απόλυτης διαδρομής του ριζικού φακέλου (root directory) του project.
# Το αρχείο config.py βρίσκεται στο 'src/', οπότε ο ριζικός φάκελος είναι ένας γονικός φάκελος πάνω (.parent.parent).
ROOT_DIR: Path = Path(__file__).resolve().parent.parent
ENV_FILE_PATH: Path = ROOT_DIR / ".env"


class Settings(BaseSettings):
    """
    Κλάση ρυθμίσεων που κληρονομεί από το BaseSettings του Pydantic.
    Αναλαμβάνει την αυτόματη ανάγνωση και επικύρωση των μεταβλητών από το αρχείο .env.
    """

    # ==========================================================================
    # ΡΥΘΜΙΣΕΙΣ ΕΦΑΡΜΟΓΗΣ (APPLICATION SETTINGS)
    # ==========================================================================
    APP_ENV: str = "development"
    DEBUG: bool = True
    HOST: str = "127.0.0.1"
    PORT: int = 8000
    SECRET_KEY: str = "temporary_secret_key_for_development_123456789"

    # ==========================================================================
    # ΡΥΘΜΙΣΕΙΣ ΒΑΣΗΣ ΔΕΔΟΜΕΝΩΝ (DATABASE SETTINGS)
    # ==========================================================================
    DATABASE_URL: str = "sqlite:///./expense_tracker.db"

    # ==========================================================================
    # ΡΥΘΜΙΣΕΙΣ ΑΠΟΘΗΚΕΥΣΗΣ ΑΡΧΕΙΩΝ (FILE STORAGE SETTINGS)
    # ==========================================================================
    UPLOAD_DIR: str = "src/uploads"

    # ==========================================================================
    # ΡΥΘΜΙΣΗ CONFIGURATION ΓΙΑ ΤΟ PYDANTIC v2
    # ==========================================================================
    # model_config (SettingsConfigDict): Καθορίζει τον τρόπο που το Pydantic θα φορτώσει τις ρυθμίσεις.
    model_config = SettingsConfigDict(
        env_file=ENV_FILE_PATH,
        env_file_encoding="utf-8",
        extra="ignore",  # Αγνοεί τυχόν επιπλέον μεταβλητές στο .env που δεν έχουν οριστεί στην κλάση
    )


# Δημιουργία ενός μοναδικού αντικειμένου (Singleton pattern) ρυθμίσεων για όλη την εφαρμογή
settings: Settings = Settings()