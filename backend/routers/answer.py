from fastapi import APIRouter, HTTPException

from schemas import (
    AnswerRequest,
    AnswerResponse,
    ProjectBrief
)

from database.database import get_brief, update_brief


router = APIRouter()


def interpret_client_answer(answer: str) -> str:
    """
    Interpret a client's answer.

    Returns:
        yes       -> Client confirms the requirement.
        no        -> Client rejects the requirement.
        unclear   -> Client's answer is ambiguous.
    """

    normalized = answer.strip().lower()

    yes_phrases = [
        "yes",
        "yeah",
        "yep",
        "sure",
        "correct",
        "absolutely",
        "definitely",
        "we do",
        "we want",
        "we need",
        "we would like",
        "please include",
        "include it",
        "required",
        "it is required",
        "go ahead"
    ]

    no_phrases = [
        "no",
        "nope",
        "not required",
        "not needed",
        "don't need",
        "do not need",
        "dont need",
        "we don't want",
        "we do not want",
        "we don't require",
        "we do not require",
        "exclude it",
        "skip it",
        "not necessary"
    ]

    # Check explicit negative answers first
    if any(
        normalized == phrase or normalized.startswith(phrase + " ")
        or normalized.startswith(phrase + ",")
        for phrase in no_phrases
    ):
        return "no"

    # Check explicit positive answers
    if any(
        normalized == phrase or normalized.startswith(phrase + " ")
        or normalized.startswith(phrase + ",")
        for phrase in yes_phrases
    ):
        return "yes"

    return "unclear"


@router.post("/answer", response_model=AnswerResponse)
def answer_question(request: AnswerRequest):

    # 1. Retrieve project brief
    document = get_brief(request.brief_id)

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Project brief not found."
        )

    # 2. Remove MongoDB internal ID
    brief_data = {
        key: value
        for key, value in document.items()
        if key != "_id"
    }

    brief = ProjectBrief.model_validate(brief_data)

    # 3. Find clarification question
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

    # 4. Prevent duplicate answers
    if question.answered:
        raise HTTPException(
            status_code=400,
            detail="This question has already been answered."
        )

    # 5. Find linked requirement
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

    # 6. Save client answer
    question.answered = True
    question.answer_text = request.answer.strip()

    # 7. Interpret client answer
    interpretation = interpret_client_answer(request.answer)

    if interpretation == "yes":

        requirement.status = "confirmed"
        requirement.evidence = None

        requirement.reason = (
            "Client explicitly confirmed this requirement. "
            f"Client response: {request.answer.strip()}"
        )

    elif interpretation == "no":

        requirement.status = "confirmed"
        requirement.evidence = None

        requirement.title = (
            requirement.title
            if "(not required)" in requirement.title.lower()
            else requirement.title + " (not required)"
        )

        requirement.reason = (
            "Client explicitly stated that this requirement "
            "is not needed. "
            f"Client response: {request.answer.strip()}"
        )

    else:

        requirement.status = "needs_confirmation"
        requirement.evidence = None

        requirement.reason = (
            "Client provided an answer, but its meaning "
            "is not sufficiently clear to confirm or reject "
            "the requirement. "
            f"Client response: {request.answer.strip()}"
        )

    # 8. Save updated brief in MongoDB
    updated_data = brief.model_dump()

    success = update_brief(
        request.brief_id,
        updated_data
    )

    if not success:
        raise HTTPException(
            status_code=500,
            detail="Failed to update project brief."
        )

    # 9. Return updated requirement
    return AnswerResponse(
        message="Client answer saved and requirement updated successfully.",
        updated_requirement=requirement
    )