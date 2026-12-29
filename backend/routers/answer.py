from fastapi import APIRouter, HTTPException
import re

from schemas import (
    AnswerRequest,
    AnswerResponse,
    ProjectBrief
)

from database.database import get_brief, update_brief


router = APIRouter()


# --------------------------------
# INTERPRET CLIENT ANSWER
# --------------------------------

def interpret_client_answer(answer: str) -> str:
    """
    Interpret the client's latest answer.

    Returns:
        yes     -> Requirement confirmed.
        no      -> Requirement rejected.
        unclear -> Further clarification required.
    """

    text = answer.strip().lower()

    # Normalize curly apostrophes
    text = text.replace("’", "'").replace("‘", "'")

    # Normalize whitespace
    text = re.sub(r"\s+", " ", text)

    if not text:
        return "unclear"

    # --------------------------------
    # 1. UNCERTAIN RESPONSES
    # --------------------------------

    uncertain_patterns = [
        r"\bnot sure\b",
        r"\bmaybe\b",
        r"\bperhaps\b",
        r"\bhaven't decided\b",
        r"\bhave not decided\b",
        r"\bnot decided\b",
        r"\buncertain\b",
        r"\bwe will decide later\b",
        r"\bwe'll decide later\b"
    ]

    if any(re.search(p, text) for p in uncertain_patterns):
        return "unclear"

    # --------------------------------
    # 2. NEGATIVE RESPONSES
    # --------------------------------

    negative_patterns = [
        r"^\s*(no|nope|nah)\b",
        r"\bnot required\b",
        r"\bnot needed\b",
        r"\bnot necessary\b",
        r"\bdo not need\b",
        r"\bdon't need\b",
        r"\bdo not want\b",
        r"\bdon't want\b",
        r"\bdo not require\b",
        r"\bdon't require\b",
        r"\bwill not use\b",
        r"\bwon't use\b",
        r"\bdo not use\b",
        r"\bdon't use\b",
        r"\bshould not be included\b",
        r"\bshouldn't be included\b",
        r"\bexclude\b",
        r"\bskip\b",
        r"\bwithout online payments\b",
        r"\bno online payments\b",
        r"\bnot at all\b"
    ]

    if any(re.search(p, text) for p in negative_patterns):
        return "no"

    # --------------------------------
    # 3. POSITIVE RESPONSES
    # --------------------------------

    positive_patterns = [
        r"^\s*(yes|yeah|yep|sure|correct|absolutely|definitely)\b",
        r"\bwe need\b",
        r"\bwe want\b",
        r"\bwe require\b",
        r"\bwe would like\b",
        r"\bplease include\b",
        r"\binclude it\b",
        r"\bit is required\b",
        r"\bmust have\b",
        r"\bshould include\b",
        r"\bgo ahead\b",
        r"\bplease add\b",
        r"\bimplement it\b"
    ]

    if any(re.search(p, text) for p in positive_patterns):
        return "yes"

    # --------------------------------
    # 4. POSITIVE SELECTIONS / CHOICES
    # --------------------------------

    selection_patterns = [
        r"\b(?:use|choose|select|integrate|prefer|implement)\s+[a-z0-9]",
        r"\bgo with\s+[a-z0-9]",
        r"\bwe have selected\s+[a-z0-9]",
        r"\bwe will use\s+[a-z0-9]",
        r"\b[a-z0-9]+\s+instead of\s+[a-z0-9]+",
        r"\bwe prefer\s+[a-z0-9]"
    ]

    if any(re.search(p, text) for p in selection_patterns):
        return "yes"

    return "unclear"


# --------------------------------
# ANSWER API
# --------------------------------

@router.post(
    "/answer",
    response_model=AnswerResponse
)
def answer_question(request: AnswerRequest):

    # 1. Validate answer

    answer_text = request.answer.strip()

    if not answer_text:
        raise HTTPException(
            status_code=422,
            detail="Answer cannot be empty."
        )

    # 2. Retrieve project brief

    try:
        document = get_brief(request.brief_id)

    except Exception as e:
        print("DATABASE RETRIEVAL ERROR:", repr(e))

        raise HTTPException(
            status_code=503,
            detail="Unable to retrieve project brief."
        )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Project brief not found."
        )

    # 3. Remove MongoDB internal fields

    brief_data = {
        key: value
        for key, value in document.items()
        if key not in ["_id", "created_at"]
    }

    # 4. Validate stored project brief

    try:
        brief = ProjectBrief.model_validate(brief_data)

    except Exception as e:
        print("BRIEF VALIDATION ERROR:", repr(e))

        raise HTTPException(
            status_code=500,
            detail="Stored project brief has an invalid structure."
        )

    # 5. Find clarification question

    question = next(
        (
            q for q in brief.questions
            if q.id == request.question_id
        ),
        None
    )

    if question is None:
        raise HTTPException(
            status_code=404,
            detail="Question not found."
        )

    # 6. Find linked requirement

    requirement = next(
        (
            r for r in brief.requirements
            if r.id == question.linked_requirement_id
        ),
        None
    )

    if requirement is None:
        raise HTTPException(
            status_code=500,
            detail="Linked requirement not found."
        )

    # 7. Interpret latest answer

    interpretation = interpret_client_answer(answer_text)

    # 8. Update clarification question

    # Repeated answers are allowed.
    # Latest answer replaces previous answer.

    question.answered = True
    question.answer_text = answer_text

    # 9. Update linked requirement

    requirement.evidence = None

    if interpretation == "yes":

        requirement.status = "confirmed"

        requirement.reason = (
            "Client explicitly confirmed this requirement. "
            f"Latest client response: {answer_text}"
        )

        message = "Requirement confirmed successfully."

    elif interpretation == "no":

        requirement.status = "rejected"

        requirement.reason = (
            "Client explicitly rejected this requirement. "
            f"Latest client response: {answer_text}"
        )

        message = "Requirement rejected successfully."

    else:

        requirement.status = "needs_confirmation"

        requirement.reason = (
            "Client provided an answer, but its meaning "
            "is not sufficiently clear. Further clarification "
            "is required. "
            f"Latest client response: {answer_text}"
        )

        message = (
            "Answer saved. Further clarification is required."
        )

    # 10. Save updated brief in MongoDB

    updated_data = brief.model_dump()

    try:
        success = update_brief(
            request.brief_id,
            updated_data
        )

    except Exception as e:
        print("DATABASE UPDATE ERROR:", repr(e))

        raise HTTPException(
            status_code=503,
            detail="Unable to save the updated answer."
        )

    if not success:
        raise HTTPException(
            status_code=500,
            detail="Failed to update project brief."
        )

    # 11. Return updated requirement

    return AnswerResponse(
        message=message,
        updated_requirement=requirement
    )