from typing import List, Optional
from pydantic import BaseModel, Field

from src.domain.models import Attachment as DomainAttachment


# Χρησιμοποιούμε το Pydantic για να ορίσουμε πώς θα φαίνονται τα δεδομένα
# όταν τα επιστρέφουμε στο frontend (ως JSON ή για validation).
# Εδώ, ορίζουμε το schema για την λίστα των εξόδων, συμπεριλαμβάνοντας
# τα συσχετιζόμενα attachments.

class AttachmentSchema(BaseModel):
    """Schema για τα επισυναπτόμενα αρχεία."""
    id: Optional[int] = None
    filename: str
    file_path: str
    mime_type: str
    expense_id: Optional[int] = None


class ExpenseSchema(BaseModel):
    """Schema για την κύρια οντότητα εξόδου."""
    id: Optional[int] = None
    amount: float = Field(..., gt=0)  # Το ποσό πρέπει να είναι θετικό
    category: str = Field(..., min_length=1)  # Η κατηγορία δεν πρέπει να είναι κενή
    description: Optional[str] = None
    created_at: Optional[datetime] = None # Το created_at θα οριστεί από το backend
    attachments: List[AttachmentSchema] = [] # Λίστα με τα attachments

    # Αυτό είναι χρήσιμο για την αυτόματη παραγωγή της τεκμηρίωσης του API
    # και για την επικύρωση των εισερχόμενων δεδομένων.
    class Config:
        # Σε Pydantic v2, η ρύθμιση 'orm_mode' έχει αντικατασταθεί από 'from_attributes'.
        # Το 'from_attributes=True' λέει στο Pydantic να μπορεί να διαβάσει από
        # ORM αντικείμενα (όπως τα SQLAlchemy models).
        from_attributes = True