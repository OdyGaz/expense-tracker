from typing import Dict, List, Optional
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from src.adapters.db.models import AttachmentORM, ExpenseORM
from src.domain.models import Attachment, Expense
from src.use_cases.ports.db_port import ExpenseRepositoryPort


class SQLAlchemyExpenseRepository(ExpenseRepositoryPort):
    """
    Η συγκεκριμένη υλοποίηση (Adapter) του ExpenseRepositoryPort
    χρησιμοποιώντας το SQLAlchemy ORM για τη διαχείριση της SQLite.
    """

    def __init__(self, session: Session) -> None:
        """
        Αρχικοποίηση με έγχυση (injection) του ενεργού Session της βάσης.
        """
        self.session = session

    def save(self, expense: Expense) -> Expense:
        """
        Αποθηκεύει ένα έξοδο. Αν υπάρχει ήδη (έχει ID), κάνει merge,
        αλλιώς δημιουργεί νέα εγγραφή.
        """
        # Μετατροπή της Domain οντότητας σε ORM Model
        orm_expense = ExpenseORM.from_domain(expense)

        if orm_expense.id is not None:
            # Αν υπάρχει ήδη ID, συγχωνεύουμε τις αλλαγές (update)
            orm_expense = self.session.merge(orm_expense)
        else:
            # Αν δεν υπάρχει, προσθέτουμε νέα εγγραφή (insert)
            self.session.add(orm_expense)

        self.session.commit()
        self.session.refresh(orm_expense)

        # Επιστροφή της ενημερωμένης οντότητας Domain
        return orm_expense.to_domain()

    def get_by_id(self, expense_id: int) -> Optional[Expense]:
        """
        Ανακτά ένα έξοδο με βάση το ID του χρησιμοποιώντας το συντακτικό 2.0 select.
        """
        statement = select(ExpenseORM).where(ExpenseORM.id == expense_id)
        orm_expense = self.session.scalar(statement)

        if not orm_expense:
            return None

        return orm_expense.to_domain()

    def get_all(self) -> List[Expense]:
        """
        Επιστρέφει όλα τα έξοδα ταξινομημένα φθίνουσα με βάση την ημερομηνία.
        """
        statement = select(ExpenseORM).order_by(ExpenseORM.created_at.desc())
        orm_expenses = self.session.scalars(statement).all()

        return [expense.to_domain() for expense in orm_expenses]

    def delete(self, expense_id: int) -> None:
        """
        Διαγράφει ένα έξοδο. Λόγω του cascade="all, delete-orphan",
        θα διαγραφούν αυτόματα και οι σχετικές εγγραφές attachments στη βάση.
        """
        statement = select(ExpenseORM).where(ExpenseORM.id == expense_id)
        orm_expense = self.session.scalar(statement)

        if orm_expense:
            self.session.delete(orm_expense)
            self.session.commit()

    def get_category_totals(self) -> Dict[str, float]:
        """
        Εκτελεί ένα ομαδοποιημένο query (Group By) για τον υπολογισμό
        των αθροισμάτων ανά κατηγορία.
        """
        # SELECT category, SUM(amount) FROM expenses GROUP BY category
        statement = select(
            ExpenseORM.category, func.sum(ExpenseORM.amount)
        ).group_by(ExpenseORM.category)

        results = self.session.execute(statement).all()

        # Μετατροπή των αποτελεσμάτων σε λεξικό Python (Dict)
        return {row[0]: float(row[1]) for row in results if row[1] is not None}

    def save_attachment(self, attachment: Attachment) -> Attachment:
        """
        Αποθηκεύει τα μεταδεδομένα ενός αρχείου στη βάση.
        """
        orm_attachment = AttachmentORM.from_domain(attachment)

        if orm_attachment.id is not None:
            orm_attachment = self.session.merge(orm_attachment)
        else:
            self.session.add(orm_attachment)

        self.session.commit()
        self.session.refresh(orm_attachment)

        return orm_attachment.to_domain()

    def get_attachment_by_id(self, attachment_id: int) -> Optional[Attachment]:
        """
        Ανακτά τα μεταδεδομένα ενός αρχείου από τη βάση.
        """
        statement = select(AttachmentORM).where(AttachmentORM.id == attachment_id)
        orm_attachment = self.session.scalar(statement)

        if not orm_attachment:
            return None

        return orm_attachment.to_domain()

    def delete_attachment(self, attachment_id: int) -> None:
        """
        Διαγράφει τα μεταδεδομένα ενός αρχείου από τη βάση.
        """
        statement = select(AttachmentORM).where(AttachmentORM.id == attachment_id)
        orm_attachment = self.session.scalar(statement)

        if orm_attachment:
            self.session.delete(orm_attachment)
            self.session.commit()