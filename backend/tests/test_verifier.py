from schemas import ProjectBrief
from services.verifier import verify_evidence


original_text = """
I want customers to browse cakes and place orders.
"""


# Create a sample AI response containing fabricated evidence

sample_data = {

    "domain": "E-Commerce",

    "objective": "Build an online bakery store",

    "target_users": ["customers"],

    "requirements": [

        {
            "id": "r1",
            "title": "Browse Cakes",
            "category": "functional",
            "status": "confirmed",
            "evidence": "customers to browse cakes",
            "reason": None
        },

        {
            "id": "r2",
            "title": "Credit Card Payments",
            "category": "payment",
            "status": "confirmed",
            "evidence": "customers can pay using credit cards",
            "reason": None
        }

    ],

    "questions": [],

    "assumptions": [],

    "risks": []
}


brief = ProjectBrief.model_validate(sample_data)


# Run verifier

verified_brief = verify_evidence(
    original_text,
    brief
)


# Display results

print("\nVERIFICATION RESULTS\n")

for requirement in verified_brief.requirements:

    print("Requirement:", requirement.title)

    print("Status:", requirement.status)

    print("Evidence:", requirement.evidence)

    print("Reason:", requirement.reason)

    print("---------------------------")