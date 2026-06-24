class DomainException(Exception):
    """
    Η βασική εξαίρεση (Base Exception) για όλα τα σφάλματα
    που προκύπτουν στο Domain Layer της εφαρμογής.
    """

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(self.message)


class ExpenseNotFoundError(DomainException):
    """
    Προκύπτει όταν ένα έξοδο δεν μπορεί να εντοπιστεί στο σύστημα
    (π.χ. κατά την αναζήτηση, επεξεργασία ή διαγραφή με μη έγκυρο ID).
    """

    def __init__(self, expense_id: int) -> None:
        self.expense_id = expense_id
        super().__init__(f"Το έξοδο με ID {expense_id} δεν βρέθηκε.")


class AttachmentNotFoundError(DomainException):
    """
    Προκύπτει όταν ένα επισυναπτόμενο αρχείο δεν μπορεί να εντοπιστεί στο σύστημα.
    """

    def __init__(self, attachment_id: int) -> None:
        self.attachment_id = attachment_id
        super().__init__(f"Το επισυναπτόμενο αρχείο με ID {attachment_id} δεν βρέθηκε.")