from datetime import datetime
from typing import List, Optional
from sqlalchemy import Float, ForeignKey, String, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.adapters.db.session import Base
from src.domain.models import Attachment, Expense


class AttachmentORM(Base):
    """
    ORM Μοντέλο για τον πίνακα 'attachments' στη βάση δεδομένων.
    Αντιπροσωπεύει τα επισυναπτόμενα αρχεία των εξόδων.
    """

    __tablename__ = "attachments"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    file_path: Mapped[str] = mapped_column(String(512), nullable=False)
    mime_type: Mapped[str] = mapped_column(String(100), nullable=False)

    # Ξένο κλειδί (Foreign Key) που συνδέει το αρχείο με έναν πίνακα εξόδων.
    # Το ondelete="CASCADE" διαγράφει αυτόματα τα αρχεία από τη βάση αν διαγραφεί το έξοδο.
    expense_id: Mapped[int] = mapped_column(
        ForeignKey("expenses.id", ondelete="CASCADE"), nullable=False
    )

    # Σχέση (Relationship) με το ORM μοντέλο του εξόδου
    expense: Mapped["ExpenseORM"] = relationship(back_populates="attachments")

    def to_domain(self) -> Attachment:
        """
        Μετατρέπει το ORM μοντέλο της βάσης δεδομένων στην καθαρή οντότητα Domain 'Attachment'.
        """
        return Attachment(
            id=self.id,
            filename=self.filename,
            file_path=self.file_path,
            mime_type=self.mime_type,
            expense_id=self.expense_id,
        )

    @classmethod
    def from_domain(cls, attachment: Attachment) -> "AttachmentORM":
        """
        Δημιουργεί ένα ORM αντικείμενο βάσης από την καθαρή οντότητα Domain 'Attachment'.
        """
        return cls(
            id=attachment.id,
            filename=attachment.filename,
            file_path=attachment.file_path,
            mime_type=attachment.mime_type,
            expense_id=attachment.expense_id,
        )


class ExpenseORM(Base):
    """
    ORM Μοντέλο για τον πίνακα 'expenses' στη βάση δεδομένων.
    Αντιπροσωπεύει τα καταγεγραμμένα έξοδα.
    """

    __tablename__ = "expenses"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    amount: Mapped[float] = mapped_column(Float, nullable=False)
    category: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now, nullable=False
    )

    # Σχέση One-to-Many με τα attachments.
    # Το cascade="all, delete-orphan" εξασφαλίζει ότι αν διαγραφεί ένα έξοδο,
    # θα διαγραφούν αυτόματα και οι σχετικές εγγραφές αρχείων στη βάση δεδομένων.
    attachments: Mapped[List[AttachmentORM]] = relationship(
        back_populates="expense", cascade="all, delete-orphan", lazy="selectin"
    )

    def to_domain(self) -> Expense:
        """
        Μετατρέπει το ORM μοντέλο της βάσης δεδομένων στην καθαρή οντότητα Domain 'Expense'.
        """
        return Expense(
            id=self.id,
            amount=self.amount,
            category=self.category,
            description=self.description,
            created_at=self.created_at,
            attachments=[att.to_domain() for att in self.attachments],
        )

    @classmethod
    def from_domain(cls, expense: Expense) -> "ExpenseORM":
        """
        Δημιουργεί ένα ORM αντικείμενο βάσης από την καθαρή οντότητα Domain 'Expense'.
        """
        return cls(
            id=expense.id,
            amount=expense.amount,
            category=expense.category,
            description=expense.description,
            created_at=expense.created_at,
            attachments=[AttachmentORM.from_domain(att) for att in expense.attachments],
        )