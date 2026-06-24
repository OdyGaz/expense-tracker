from typing import List

from src.domain.exceptions import AttachmentNotFoundError, ExpenseNotFoundError
from src.domain.models import Attachment
from src.use_cases.ports.db_port import ExpenseRepositoryPort
from src.use_cases.ports.storage_port import StoragePort

# Ορισμός επιτρεπόμενων τύπων αρχείων (MIME Types) για τις αποδείξεις
ALLOWED_MIME_TYPES: List[str] = [
    "image/jpeg",
    "image/png",
    "image/webp",
    "application/pdf",
]

# Μέγιστο επιτρεπόμενο μέγεθος αρχείου σε bytes (π.χ. 5 MB)
MAX_FILE_SIZE_BYTES: int = 5 * 1024 * 1024


class FileService:
    """
    Service που περιέχει την επιχειρηματική λογική για τη διαχείριση των αρχείων.
    Συντονίζει τη φυσική αποθήκευση (Storage Port) και την ενημέρωση των μεταδεδομένων (DB Port).
    """

    def __init__(
        self, storage_port: StoragePort, db_port: ExpenseRepositoryPort
    ) -> None:
        """
        Αρχικοποίηση με Dependency Injection των απαραίτητων Ports.
        """
        self.storage_port = storage_port
        self.db_port = db_port

    def validate_file(self, filename: str, content: bytes, mime_type: str) -> None:
        """
        Επικυρώνει αν το αρχείο πληροί τις προδιαγραφές ασφαλείας και μεγέθους.
        """
        # 1. Έλεγχος μεγέθους αρχείου
        if len(content) > MAX_FILE_SIZE_BYTES:
            raise ValueError(
                f"Το αρχείο υπερβαίνει το μέγιστο επιτρεπόμενο μέγεθος των {MAX_FILE_SIZE_BYTES // (1024 * 1024)}MB."
            )

        # 2. Έλεγχος τύπου αρχείου (MIME Type)
        if mime_type not in ALLOWED_MIME_TYPES:
            raise ValueError(
                "Μη υποστηριζόμενος τύπος αρχείου. Επιτρέπονται μόνο εικόνες (JPEG, PNG, WEBP) και αρχεία PDF."
            )

    def upload_attachment(
        self, expense_id: int, filename: str, content: bytes, mime_type: str
    ) -> Attachment:
        """
        Ανεβάζει ένα αρχείο, το αποθηκεύει στο φυσικό μέσο και καταχωρεί τα μεταδεδομένα του στη βάση.
        """
        # 1. Έλεγχος αν το έξοδο στο οποίο θα γίνει η επισύναψη υπάρχει στη βάση
        expense = self.db_port.get_by_id(expense_id)
        if not expense:
            raise ExpenseNotFoundError(expense_id)

        # 2. Επικύρωση του αρχείου
        self.validate_file(filename, content, mime_type)

        # 3. Φυσική αποθήκευση του αρχείου μέσω του Storage Port
        # Ο adapter θα επιστρέψει τη μοναδική διαδρομή (path) όπου αποθηκεύτηκε το αρχείο
        saved_file_path = self.storage_port.save(filename, content)

        # 4. Δημιουργία του Domain Model 'Attachment'
        attachment = Attachment(
            filename=filename,
            file_path=saved_file_path,
            mime_type=mime_type,
            expense_id=expense_id,
        )

        # 5. Αποθήκευση των μεταδεδομένων στη βάση δεδομένων
        return self.db_port.save_attachment(attachment)

    def delete_attachment(self, attachment_id: int) -> None:
        """
        Διαγράφει ένα αρχείο από το φυσικό μέσο αποθήκευσης και αφαιρεί τα μεταδεδομένα του από τη βάση.
        """
        # 1. Ανάκτηση των μεταδεδομένων του αρχείου
        attachment = self.db_port.get_attachment_by_id(attachment_id)
        if not attachment:
            raise AttachmentNotFoundError(attachment_id)

        # 2. Φυσική διαγραφή του αρχείου από το δίσκο μέσω του Storage Port
        try:
            self.storage_port.delete(attachment.file_path)
        except Exception as e:
            # Καταγραφή σφάλματος (logging) - συνεχίζουμε τη διαγραφή από τη βάση
            # για να μη μείνουν ορφανά ή απροσπέλαστα δεδομένα
            print(
                f"Προειδοποίηση: Αποτυχία φυσικής διαγραφής του αρχείου {attachment.file_path}: {e}"
            )

        # 3. Διαγραφή των μεταδεδομένων από τη βάση δεδομένων
        self.db_port.delete_attachment(attachment_id)