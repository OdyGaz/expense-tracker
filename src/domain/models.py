from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional


@dataclass
class Attachment:
    """
    Αντιπροσωπεύει ένα επισυναπτόμενο αρχείο (π.χ. απόδειξη, τιμολόγιο σε PDF)
    το οποίο σχετίζεται με μια συγκεκριμένη εγγραφή εξόδου.
    """

    filename: str  # Το αρχικό όνομα του αρχείου (π.χ. "receipt.jpg")
    file_path: str  # Η διαδρομή αποθήκευσης στο δίσκο (π.χ. "uploads/abc-receipt.jpg")
    mime_type: str  # Ο τύπος αρχείου (π.χ. "image/jpeg", "application/pdf")
    id: Optional[int] = None  # Το αναγνωριστικό στη βάση (None αν δεν έχει αποθηκευτεί)
    expense_id: Optional[int] = None  # Σύνδεση με το ID του εξόδου


@dataclass
class Expense:
    """
    Αντιπροσωπεύει την κύρια οντότητα ενός εξόδου στον επιχειρηματικό πυρήνα της εφαρμογής.
    """

    amount: float  # Το χρηματικό ποσό του εξόδου
    category: str  # Η κατηγορία (π.χ. "Super Market", "Καύσιμα", "Καφές")
    description: Optional[str] = None  # Προαιρετική σύντομη περιγραφή του εξόδου
    created_at: datetime = field(default_factory=datetime.now)  # Ημερομηνία & ώρα
    id: Optional[int] = None  # Το αναγνωριστικό στη βάση (None αν δεν έχει αποθηκευτεί)
    attachments: List[Attachment] = field(default_factory=list)  # Λίστα με επισυναπτόμενα αρχεία

    def __post_init__(self) -> None:
        """
        Εκτελεί βασικούς ελέγχους εγκυρότητας (Domain Validation) μετά την αρχικοποίηση της οντότητας.
        """
        # Κανόνας: Το ποσό πρέπει να είναι θετικός αριθμός
        if self.amount <= 0:
            raise ValueError(
                "Το ποσό του εξόδου πρέπει να είναι μεγαλύτερο από μηδέν."
            )

        # Κανόνας: Η κατηγορία δεν μπορεί να είναι κενή ή να αποτελείται μόνο από κενά
        self.category = self.category.strip()
        if not self.category:
            raise ValueError("Η κατηγορία του εξόδου δεν μπορεί να είναι κενή.")

    def add_attachment(self, attachment: Attachment) -> None:
        """
        Συνδέει και προσθέτει ένα επισυναπτόμενο αρχείο στο τρέχον έξοδο.
        """
        if self.id is not None:
            attachment.expense_id = self.id
        self.attachments.append(attachment)