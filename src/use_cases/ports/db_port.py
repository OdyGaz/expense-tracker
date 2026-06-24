from abc import ABC, abstractmethod
from typing import Dict, List, Optional
from src.domain.models import Attachment, Expense


class ExpenseRepositoryPort(ABC):
    """
    Αφηρημένη κλάση (Interface/Port) που καθορίζει τις απαραίτητες μεθόδους
    για την ανάκτηση και αποθήκευση δεδομένων (εξόδων και αρχείων) στη βάση δεδομένων.
    """

    @abstractmethod
    def save(self, expense: Expense) -> Expense:
        """
        Αποθηκεύει μια οντότητα Expense στη βάση δεδομένων (δημιουργία νέου ή ενημέρωση υπάρχοντος).
        Επιστρέφει την οντότητα με συμπληρωμένο το ID που παρήγαγε η βάση δεδομένων.
        """
        pass

    @abstractmethod
    def get_by_id(self, expense_id: int) -> Optional[Expense]:
        """
        Αναζητά και επιστρέφει ένα έξοδο με βάση το ID του.
        Επιστρέφει None αν το έξοδο δεν βρεθεί.
        """
        pass

    @abstractmethod
    def get_all(self) -> List[Expense]:
        """
        Επιστρέφει όλα τα καταγεγραμμένα έξοδα από τη βάση δεδομένων,
        ταξινομημένα με φθίνουσα σειρά ημερομηνίας (πιο πρόσφατα πρώτα).
        """
        pass

    @abstractmethod
    def delete(self, expense_id: int) -> None:
        """
        Διαγράφει οριστικά ένα έξοδο από τη βάση δεδομένων με βάση το ID του.
        """
        pass

    @abstractmethod
    def get_category_totals(self) -> Dict[str, float]:
        """
        Υπολογίζει τα αθροίσματα των εξόδων ανά κατηγορία.
        Επιστρέφει ένα λεξικό (dictionary) με κλειδί το όνομα της κατηγορίας
        και τιμή το συνολικό ποσό εξόδων (π.χ. {"Καφές": 12.50, "Super Market": 150.00}).
        """
        pass

    @abstractmethod
    def save_attachment(self, attachment: Attachment) -> Attachment:
        """
        Αποθηκεύει τα μεταδεδομένα ενός αρχείου στη βάση δεδομένων και τα συνδέει με ένα έξοδο.
        Επιστρέφει το Attachment με συμπληρωμένο το ID που παρήγαγε η βάση δεδομένων.
        """
        pass

    @abstractmethod
    def get_attachment_by_id(self, attachment_id: int) -> Optional[Attachment]:
        """
        Αναζητά και επιστρέφει τα μεταδεδομένα ενός αρχείου με βάση το ID του.
        Επιστρέφει None αν το αρχείο δεν βρεθεί.
        """
        pass

    @abstractmethod
    def delete_attachment(self, attachment_id: int) -> None:
        """
        Διαγράφει οριστικά τα μεταδεδομένα ενός αρχείου από τη βάση δεδομένων.
        """
        pass