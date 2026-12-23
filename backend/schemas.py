from pydantic import BaseModel, Field
from typing import Optional, List, Literal


# --------------------------------
# ENUM-LIKE TYPES
# --------------------------------

RequirementStatus = Literal[
    "confirmed",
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
# PROJECT BRIEF MODEL
# --------------------------------

class ProjectBrief(BaseModel):

    domain: str

    objective: str

    target_users: List[str]

    requirements: List[Requirement]

    questions: List[ClientQuestion]

    assumptions: List[str] = Field(default_factory=list)

    risks: List[str] = Field(default_factory=list)


# --------------------------------
# ANALYZE REQUEST
# --------------------------------

class AnalyzeRequest(BaseModel):

    project_description: str = Field(
        min_length=20,
        description="Raw project request provided by the client"
    )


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

    brief_id: str

    question_id: str

    answer: str = Field(min_length=1)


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