from pathlib import Path
from typing import Dict, List, Optional
from fastapi import APIRouter, Depends, Form, Request, status
from fastapi.responses import HTMLResponse, Response
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from src.adapters.db.repository import SQLAlchemyExpenseRepository
from src.adapters.db.session import get_db
from src.domain.exceptions import DomainException
from src.use_cases.expense_service import ExpenseService

# Ορισμός του Router για τα έξοδα
router = APIRouter()

# Δυναμικός υπολογισμός της διαδρομής των HTML Templates
CURRENT_DIR: Path = Path(__file__).resolve().parent
TEMPLATES_DIR: Path = CURRENT_DIR.parent / "templates"
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


def get_expense_service(db: Session = Depends(get_db)) -> ExpenseService:
    """
    Dependency helper που αρχικοποιεί και επιστρέφει το ExpenseService
    περνώντας του τον συγκεκριμένο Database Adapter (Repository).
    """
    repository = SQLAlchemyExpenseRepository(db)
    return ExpenseService(repository)


@router.get("/", response_class=HTMLResponse)
async def index_page(
    request: Request, service: ExpenseService = Depends(get_expense_service)
) -> Response:
    """
    Renders την κεντρική σελίδα της εφαρμογής (Dashboard) με τη λίστα των εξόδων
    και τα τρέχοντα στατιστικά.
    """
    expenses = service.list_all_expenses()
    stats = service.get_expense_statistics()

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "expenses": expenses,
            "stats": stats,
            "error_message": None,
        },
    )


@router.post("/expenses", response_class=HTMLResponse)
async def create_expense(
    request: Request,
    amount: float = Form(...),
    category: str = Form(...),
    description: Optional[str] = Form(None),
    service: ExpenseService = Depends(get_expense_service),
) -> Response:
    """
    Διαχειρίζεται τη standard φόρμα καταχώρησης εξόδου.
    Επιστρέφει το νέο HTML Row μαζί με OOB swap για τα στατιστικά.
    """
    try:
        # 1. Δημιουργία του εξόδου μέσω του Service
        new_expense = service.create_expense(
            amount=amount, category=category, description=description
        )

        # 2. Ανάκτηση των ενημερωμένων στατιστικών
        updated_stats = service.get_expense_statistics()

        # 3. Επιστροφή των HTML fragments. Το HTMX θα τοποθετήσει το Row στον πίνακα
        # και θα κάνει Out-Of-Band (OOB) swap την κάρτα των στατιστικών.
        return templates.TemplateResponse(
            request=request,
            name="components/expense_row.html",
            context={
                "expense": new_expense,
                "stats": updated_stats,  # Θα χρησιμοποιηθεί για το OOB swap των στατιστικών
                "oob_update": True,
            },
        )
    except ValueError as e:
        # Επιστροφή σφάλματος αν οι κανόνες του domain αποτύχουν
        expenses = service.list_all_expenses()
        stats = service.get_expense_statistics()
        return templates.TemplateResponse(
            request=request,
            name="index.html",
            context={
                "expenses": expenses,
                "stats": stats,
                "error_message": str(e),
            },
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        )


@router.post("/expenses/quick", response_class=HTMLResponse)
async def create_quick_expense(
    request: Request,
    quick_input: str = Form(...),
    description: Optional[str] = Form(None),
    service: ExpenseService = Depends(get_expense_service),
) -> Response:
    """
    Διαχειρίζεται τη φόρμα γρήγορης καταγραφής (Quick-Input).
    Αναλύει το κείμενο (π.χ. '12 καφές') και προσθέτει δυναμικά το έξοδο.
    """
    try:
        # 1. Parsing και δημιουργία μέσω του Service
        new_expense = service.parse_and_create_quick_input(
            text_input=quick_input, description=description
        )

        # 2. Ανάκτηση των ενημερωμένων στατιστικών
        updated_stats = service.get_expense_statistics()

        # 3. Επιστροφή της νέας γραμμής και ενημέρωση των στατιστικών
        return templates.TemplateResponse(
            request=request,
            name="components/expense_row.html",
            context={
                "expense": new_expense,
                "stats": updated_stats,
                "oob_update": True,
            },
        )
    except ValueError as e:
        # Επιστροφή μηνύματος σφάλματος σε μορφή HTML block (με το κοραλί χρώμα #FF555D)
        # το οποίο το HTMX θα τοποθετήσει στο container των σφαλμάτων.
        return HTMLResponse(
            content=f'<div id="error-container" class="p-3 mb-4 rounded-lg bg-[#FF555D] text-[#EAEAEA] font-medium">{str(e)}</div>',
            status_code=status.HTTP_400_BAD_REQUEST,
        )


@router.delete("/expenses/{expense_id}", response_class=HTMLResponse)
async def delete_expense(
    request: Request,
    expense_id: int,
    service: ExpenseService = Depends(get_expense_service),
) -> Response:
    """
    Διαγράφει ένα έξοδο. Επιστρέφει κενό περιεχόμενο (ώστε το HTMX να αφαιρέσει το Row από το DOM)
    μαζί με OOB swap για την ενημέρωση των στατιστικών.
    """
    try:
        # 1. Εκτέλεση διαγραφής
        service.delete_expense(expense_id)

        # 2. Ανάκτηση ενημερωμένων στατιστικών μετά τη διαγραφή
        updated_stats = service.get_expense_statistics()

        # 3. Παράγουμε ξανά την κάρτα στατιστικών με hx-swap-oob="true"
        # και επιστρέφουμε κενή απάντηση για το Row (το HTMX θα κάνει delete το tr)
        return templates.TemplateResponse(
            request=request,
            name="components/stats_card.html",
            context={
                "stats": updated_stats,
                "hx_swap_oob": "true",  # Ενεργοποίηση του Out-Of-Band swap για το HTMX
            },
        )
    except DomainException as e:
        return HTMLResponse(
            content=f"<span>Σφάλμα: {str(e)}</span>",
            status_code=status.HTTP_404_NOT_FOUND,
        )