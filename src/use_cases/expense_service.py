import re
from datetime import datetime
from typing import Dict, List, Optional

from src.domain.exceptions import ExpenseNotFoundError
from src.domain.models import Attachment, Expense
from src.use_cases.ports.db_port import ExpenseRepositoryPort


class ExpenseService:
    """
    Service που περιέχει την επιχειρηματική λογική για τη διαχείριση των εξόδων.
    Είναι πλήρως αποσυνδεδεμένο από συγκεκριμένες βάσεις δεδομένων, χρησιμοποιώντας το db_port.
    """

    def __init__(self, db_port: ExpenseRepositoryPort) -> None:
        """
        Αρχικοποίηση με Dependency Injection του Database Port.
        """
        self.db_port = db_port

    def create_expense(
        self,
        amount: float,
        category: str,
        description: Optional[str] = None,
        attachments: Optional[List[Attachment]] = None,
    ) -> Expense:
        """
        Δημιουργεί και αποθηκεύει ένα νέο έξοδο στο σύστημα.
        """
        expense = Expense(
            amount=amount,
            category=category,
            description=description,
            attachments=attachments or [],
            created_at=datetime.now(),
        )
        return self.db_port.save(expense)

    def parse_and_create_quick_input(
        self, text_input: str, description: Optional[str] = None
    ) -> Expense:
        """
        Αναλύει ένα κείμενο γρήγορης εισαγωγής (π.χ. '15.40 βενζίνη') και
        δημιουργεί αυτόματα την εγγραφή εξόδου.
        """
        clean_text = text_input.strip()
        if not clean_text:
            raise ValueError("Το πεδίο γρήγορης εισαγωγής δεν μπορεί να είναι κενό.")

        # Regular Expression για τον εντοπισμό αριθμού στην αρχή του κειμένου
        # π.χ. "12.50 καφές" -> Ομάδα 1: "12.50", Ομάδα 2: "καφές"
        match = re.match(r"^([\d]+[.,]?[\d]*)\s*(.*)$", clean_text)

        if not match:
            raise ValueError(
                "Μη έγκυρη μορφή. Παρακαλώ ξεκινήστε με ένα ποσό (π.χ. '12 καφές')."
            )

        amount_str = match.group(1).replace(",", ".")  # Μετατροπή υποδιαστολής
        category_str = match.group(2).strip()

        try:
            amount = float(amount_str)
        except ValueError:
            raise ValueError("Το ποσό που εισήχθη δεν είναι έγκυρος αριθμός.")

        # Αν ο χρήστης έγραψε μόνο το ποσό, βάζουμε μια γενική κατηγορία
        if not category_str:
            category_str = "Διάφορα"

        return self.create_expense(
            amount=amount, category=category_str, description=description
        )

    def get_expense_by_id(self, expense_id: int) -> Expense:
        """
        Ανακτά ένα έξοδο με βάση το ID του. Αν δεν βρεθεί, εγείρει σφάλμα.
        """
        expense = self.db_port.get_by_id(expense_id)
        if not expense:
            raise ExpenseNotFoundError(expense_id)
        return expense

    def list_all_expenses(self) -> List[Expense]:
        """
        Επιστρέφει τη λίστα με όλα τα καταγεγραμμένα έξοδα.
        """
        return self.db_port.get_all()

    def delete_expense(self, expense_id: int) -> None:
        """
        Διαγράφει ένα έξοδο. Ελέγχει πρώτα αν αυτό υπάρχει.
        """
        # Έλεγχος αν το έξοδο υπάρχει, αλλιώς θα εγερθεί ExpenseNotFoundError
        self.get_expense_by_id(expense_id)
        self.db_port.delete(expense_id)

    def get_expense_statistics(self) -> Dict[str, float]:
        """
        Επιστρέφει στατιστικά στοιχεία εξόδων (π.χ. σύνολα ανά κατηγορία).
        """
        return self.db_port.get_category_totals()