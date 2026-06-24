from pathlib import Path
from fastapi import APIRouter, Depends, File, Request, UploadFile, status
from fastapi.responses import HTMLResponse, Response
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from src.adapters.db.repository import SQLAlchemyExpenseRepository
from src.adapters.db.session import get_db
from src.adapters.storage.local_storage import LocalStorageAdapter
from src.domain.exceptions import DomainException
from src.use_cases.file_service import FileService

# Ορισμός του Router για τα αρχεία
router = APIRouter()

# Δυναμικός υπολογισμός της διαδρομής των HTML Templates
CURRENT_DIR: Path = Path(__file__).resolve().parent
TEMPLATES_DIR: Path = CURRENT_DIR.parent / "templates"
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


def get_file_service(db: Session = Depends(get_db)) -> FileService:
    """
    Dependency helper που συνθέτει και επιστρέφει το FileService,
    περνώντας του τις συγκεκριμένες υλοποιήσεις (Adapters) για Storage και Database.
    """
    storage_adapter = LocalStorageAdapter()
    db_adapter = SQLAlchemyExpenseRepository(db)
    return FileService(storage_port=storage_adapter, db_port=db_adapter)


@router.post("/expenses/{expense_id}/attachments", response_class=HTMLResponse)
async def upload_attachment(
    request: Request,
    expense_id: int,
    file: UploadFile = File(...),
    file_service: FileService = Depends(get_file_service),
) -> Response:
    """
    Endpoint για το ανέβασμα (upload) αποδείξεων και τη σύνδεσή τους με ένα έξοδο.
    Διαβάζει τα bytes του αρχείου ασύγχρονα και επιστρέφει το HTML fragment της προεπισκόπησης.
    """
    try:
        # 1. Ασύγχρονη ανάγνωση των περιεχομένων του αρχείου
        content: bytes = await file.read()
        filename: str = file.filename if file.filename else "unnamed_file"
        mime_type: str = file.content_type if file.content_type else "application/octet-stream"

        # 2. Κλήση της επιχειρηματικής λογικής για αποθήκευση και επικύρωση
        new_attachment = file_service.upload_attachment(
            expense_id=expense_id,
            filename=filename,
            content=content,
            mime_type=mime_type,
        )

        # 3. Επιστροφή μόνο του HTML fragment της προεπισκόπησης (preview card) του αρχείου.
        # Το HTMX θα πάρει αυτό το fragment και θα το προσθέσει στη λίστα αρχείων του εξόδου.
        return templates.TemplateResponse(
            request=request,
            name="components/file_preview.html",
            context={
                "attachment": new_attachment,
            },
        )

    except ValueError as e:
        # Επιστροφή σφάλματος επικύρωσης (π.χ. πολύ μεγάλο αρχείο ή λάθος MIME type)
        return HTMLResponse(
            content=f'<div class="text-[#FF555D] text-sm font-medium mt-1">{str(e)}</div>',
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        )
    except DomainException as e:
        # Επιστροφή σφάλματος αν δεν βρεθεί το έξοδο (HTTP 404)
        return HTMLResponse(
            content=f'<div class="text-[#FF555D] text-sm font-medium mt-1">{str(e)}</div>',
            status_code=status.HTTP_404_NOT_FOUND,
        )
    finally:
        # Κλείσιμο του αρχείου για αποδέσμευση πόρων συστήματος
        await file.close()


@router.delete("/attachments/{attachment_id}", response_class=HTMLResponse)
async def delete_attachment(
    attachment_id: int,
    file_service: FileService = Depends(get_file_service),
) -> Response:
    """
    Endpoint για τη διαγραφή ενός επισυναπτόμενου αρχείου.
    Επιστρέφει κενή απάντηση (HTTP 200) ώστε το HTMX να αφαιρέσει το στοιχείο από την οθόνη.
    """
    try:
        # 1. Εκτέλεση διαγραφής (φυσική διαγραφή από το δίσκο και από τη βάση)
        file_service.delete_attachment(attachment_id)

        # 2. Επιστροφή κενής απάντησης με status 200 OK.
        # Το HTMX, λαμβάνοντας κενό σώμα (empty body), θα διαγράψει αυτόματα
        # την αντίστοιχη κάρτα προεπισκόπησης (preview card) από το DOM.
        return HTMLResponse(content="", status_code=status.HTTP_200_OK)

    except DomainException as e:
        return HTMLResponse(
            content=f'<span class="text-[#FF555D] text-xs">{str(e)}</span>',
            status_code=status.HTTP_404_NOT_FOUND,
        )