from fastapi import APIRouter, HTTPException

from schemas import AnalyzeResponse, ProjectBrief

from database.database import get_brief, get_all_briefs


router = APIRouter()


# GET PROJECT HISTORY

@router.get("/briefs")
def project_history():

    try:
        return get_all_briefs()

    except Exception as e:

        print("HISTORY ERROR:", str(e))

        raise HTTPException(
            status_code=503,
            detail="Unable to retrieve project history."
        )


# GET INDIVIDUAL PROJECT BRIEF

@router.get(
    "/briefs/{brief_id}",
    response_model=AnalyzeResponse
)
def get_project_brief(brief_id: str):

    try:

        document = get_brief(brief_id)

        if document is None:
            raise HTTPException(
                status_code=404,
                detail="Project brief not found."
            )

        brief_data = {
            key: value
            for key, value in document.items()
            if key not in ["_id", "created_at"]
        }

        brief = ProjectBrief.model_validate(brief_data)

        return AnalyzeResponse(
            brief_id=brief_id,
            brief=brief
        )

    except HTTPException:
        raise

    except Exception as e:

        print("BRIEF RETRIEVAL ERROR:", str(e))

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve project brief."
        )