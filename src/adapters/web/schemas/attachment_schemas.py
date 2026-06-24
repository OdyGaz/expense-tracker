from typing import Optional
from pydantic import BaseModel, Field

class AttachmentSchema(BaseModel):
    """Schema για τα επισυναπτόμενα αρχεία (χρησιμοποιείται και στο ExpenseSchema)."""
    id: Optional[int] = None
    filename: str = Field(..., min_length=1) # Όνομα αρχείου είναι υποχρεωτικό
    file_path: str = Field(..., min_length=1) # Path είναι υποχρεωτικό
    mime_type: str = Field(..., min_length=1) # MIME type είναι υποχρεωτικό
    expense_id: Optional[int] = None

    class Config:
        from_attributes = True # Για να δουλεύει με ORM μοντέλα