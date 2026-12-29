from fastapi import APIRouter, HTTPException
from uuid import uuid4

from schemas import AnalyzeRequest, AnalyzeResponse

from services.llm_service import analyze_project
from services.verifier import verify_evidence

from database.database import save_brief


router = APIRouter()


# -----------------------------------
# ANALYZE CLIENT REQUEST
# -----------------------------------

@router.post(
    "/analyze",
    response_model=AnalyzeResponse
)
def analyze_client_request(request: AnalyzeRequest):

    try:

        # Step 1: Generate project brief using Groq
        brief = analyze_project(
            request.project_description
        )

        # Step 2: Verify evidence
        verified_brief = verify_evidence(
            request.project_description,
            brief
        )

        # Step 3: Generate unique brief ID
        brief_id = str(uuid4())

        # Step 4: Convert Pydantic model into dictionary
        brief_data = verified_brief.model_dump()

        # Step 5: Save brief in MongoDB
        save_brief(
            brief_id,
            brief_data
        )

        # Step 6: Return response
        return AnalyzeResponse(
            brief_id=brief_id,
            brief=verified_brief
        )

    except Exception as e:

        print("ANALYSIS ERROR:", str(e))

        raise HTTPException(
            status_code=500,
            detail="Failed to analyze project. Please try again."
        )