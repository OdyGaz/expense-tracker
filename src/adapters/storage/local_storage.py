import re
import uuid
from pathlib import Path
from typing import Optional

from src.config import settings
from src.use_cases.ports.storage_port import StoragePort


class LocalStorageAdapter(StoragePort):
    """
    Υλοποίηση (Adapter) του StoragePort για τη διαχείριση αρχείων
    στον τοπικό σκληρό δίσκο του διακομιστή/υπολογιστή.
    """

    def __init__(self, upload_dir: Optional[str] = None) -> None:
        """
        Αρχικοποίηση του Adapter.
        Αν δεν οριστεί συγκεκριμένος φάκελος, χρησιμοποιεί αυτόν από το config.py (.env).
        Διασφαλίζει επίσης ότι ο φάκελος υπάρχει τοπικά.
        """
        self.upload_dir: Path = Path(upload_dir or settings.UPLOAD_DIR)
        # Δημιουργία του φακέλου αν δεν υπάρχει ήδη
        self.upload_dir.mkdir(parents=True, exist_ok=True)

    def _sanitize_filename(self, filename: str) -> str:
        """
        Βοηθητική μέθοδος για την εξυγίανση του ονόματος του αρχείου.
        Αντικαθιστά τους μη ασφαλείς χαρακτήρες και τα κενά διαστήματα με κάτω παύλες (_).
        """
        # Διατήρηση μόνο αλφαριθμητικών, παυλών, κάτω παυλών και τελειών
        clean_name: str = re.sub(r"[^\w\-.]", "_", filename)
        return clean_name

    def save(self, filename: str, content: bytes) -> str:
        """
        Αποθηκεύει τα δεδομένα (bytes) στο δίσκο παράγοντας ένα μοναδικό όνομα αρχείου.
        Επιστρέφει τη σχετική διαδρομή (path) του αρχείου για αποθήκευση στη βάση.
        """
        # 1. Καθαρισμός του ονόματος του αρχείου από ειδικούς χαρακτήρες
        clean_name: str = self._sanitize_filename(filename)

        # 2. Παραγωγή ενός μοναδικού UUID για την αποφυγή διπλότυπων ονομάτων (collisions)
        # π.χ. "receipt.png" -> "a8f3c7e9..._receipt.png"
        unique_id: str = uuid.uuid4().hex
        unique_filename: str = f"{unique_id}_{clean_name}"

        # 3. Σύνθεση της τελικής διαδρομής
        target_path: Path = self.upload_dir / unique_filename

        # 4. Εγγραφή των bytes στο αρχείο
        with open(target_path, "wb") as file_handler:
            file_handler.write(content)

        # Επιστροφή της σχετικής διαδρομής ως string (π.χ. "src/uploads/unique_name.jpg")
        return str(target_path)

    def delete(self, file_path: str) -> None:
        """
        Διαγράφει το αρχείο από τον δίσκο με βάση τη διαδρομή του.
        """
        target_path: Path = Path(file_path)

        # Έλεγχος αν το αρχείο υπάρχει και είναι όντως αρχείο (όχι φάκελος) πριν τη διαγραφή
        if target_path.exists() and target_path.is_file():
            target_path.unlink()