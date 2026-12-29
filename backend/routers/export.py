from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from io import BytesIO

from database.database import get_brief
from schemas import ProjectBrief
from pdf.pdf_generator import generate_pdf


router = APIRouter()


@router.get("/export/{brief_id}")
def export_project_brief(brief_id: str):

    try:

        # 1. Retrieve brief from MongoDB
        document = get_brief(brief_id)

        if document is None:

            raise HTTPException(
                status_code=404,
                detail="Project brief not found."
            )

        # 2. Remove MongoDB metadata
        brief_data = {
            key: value
            for key, value in document.items()
            if key not in ["_id", "created_at"]
        }

        # 3. Validate project brief
        brief = ProjectBrief.model_validate(brief_data)

        # 4. Generate PDF
        pdf_bytes = generate_pdf(brief)

        # 5. Return downloadable PDF
        return StreamingResponse(
            BytesIO(pdf_bytes),
            media_type="application/pdf",
            headers={
                "Content-Disposition":
                    f'attachment; filename="BrieflyAI_{brief_id}.pdf"'
            }
        )

    except HTTPException:
        raise

    except Exception as e:

        print("PDF EXPORT ERROR:", repr(e))

        raise HTTPException(
            status_code=500,
            detail="Failed to generate project brief PDF."
        )