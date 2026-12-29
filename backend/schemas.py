from pydantic import (
    BaseModel,
    Field,
    model_validator,
    field_validator
)
from typing import Optional, List, Literal


# --------------------------------
# ENUM-LIKE TYPES
# --------------------------------

RequirementStatus = Literal[
    "confirmed",
    "rejected",
    "needs_confirmation",
    "missing"
]

QuestionPriority = Literal[
    "critical",
    "important",
    "optional"
]

RequirementCategory = Literal[
    "functional",
    "non_functional",
    "platform",
    "auth",
    "payment",
    "admin",
    "integration",
    "timeline"
]


# --------------------------------
# REQUIREMENT MODEL
# --------------------------------

class Requirement(BaseModel):
    id: str
    title: str
    category: RequirementCategory
    status: RequirementStatus
    evidence: Optional[str] = None
    reason: Optional[str] = None


# --------------------------------
# CLIENT QUESTION MODEL
# --------------------------------

class ClientQuestion(BaseModel):
    id: str
    linked_requirement_id: str
    question: str
    priority: QuestionPriority
    why_it_matters: str
    answered: bool = False
    answer_text: Optional[str] = None


# --------------------------------
# ASSUMPTION MODEL
# --------------------------------

class Assumption(BaseModel):
    id: str
    text: str
    basis: str


# --------------------------------
# RISK MODEL
# --------------------------------

class Risk(BaseModel):
    id: str
    title: str
    impact: str
    severity: Literal["Low", "Medium", "High"]


# --------------------------------
# PROJECT BRIEF MODEL
# --------------------------------

class ProjectBrief(BaseModel):

    domain: str
    objective: str
    target_users: List[str]

    requirements: List[Requirement]
    questions: List[ClientQuestion]

    assumptions: List[Assumption] = Field(default_factory=list)
    risks: List[Risk] = Field(default_factory=list)

    # Support older briefs containing string assumptions/risks.
    @model_validator(mode="before")
    @classmethod
    def convert_legacy_items(cls, data):

        if not isinstance(data, dict):
            return data

        data = data.copy()

        converted_assumptions = []

        for index, item in enumerate(
            data.get("assumptions", []),
            start=1
        ):

            if isinstance(item, str):

                converted_assumptions.append({
                    "id": f"A{index}",
                    "text": item,
                    "basis": "Recorded in an earlier brief."
                })

            else:
                converted_assumptions.append(item)

        converted_risks = []

        for index, item in enumerate(
            data.get("risks", []),
            start=1
        ):

            if isinstance(item, str):

                converted_risks.append({
                    "id": f"R{index}",
                    "title": item,
                    "impact": "Potential impact requires further assessment.",
                    "severity": "Medium"
                })

            else:
                converted_risks.append(item)

        data["assumptions"] = converted_assumptions
        data["risks"] = converted_risks

        return data


# --------------------------------
# ANALYZE REQUEST
# --------------------------------

class AnalyzeRequest(BaseModel):

    project_description: str = Field(
        min_length=20,
        description="Raw project request provided by the client"
    )

    @field_validator("project_description")
    @classmethod
    def validate_description(cls, value):

        value = value.strip()

        if len(value) < 20:
            raise ValueError(
                "Project description must contain at least 20 characters."
            )

        return value


# --------------------------------
# ANALYZE RESPONSE
# --------------------------------

class AnalyzeResponse(BaseModel):
    brief_id: str
    brief: ProjectBrief


# --------------------------------
# ANSWER REQUEST
# --------------------------------

class AnswerRequest(BaseModel):

    brief_id: str = Field(min_length=1)
    question_id: str = Field(min_length=1)
    answer: str = Field(min_length=1)

    @field_validator(
        "brief_id",
        "question_id",
        "answer"
    )
    @classmethod
    def validate_non_empty(cls, value):

        value = value.strip()

        if not value:
            raise ValueError(
                "This field cannot be empty or contain only spaces."
            )

        return value


# --------------------------------
# ANSWER RESPONSE
# --------------------------------

class AnswerResponse(BaseModel):
    message: str
    updated_requirement: Optional[Requirement] = None


# --------------------------------
# PDF EXPORT REQUEST
# --------------------------------

class ExportRequest(BaseModel):
    brief_id: str