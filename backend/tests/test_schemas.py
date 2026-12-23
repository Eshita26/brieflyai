from schemas import (
    Requirement,
    ProjectBrief,
    AnalyzeRequest
)

# Test 1: Valid requirement

requirement = Requirement(
    id="r1",
    title="Product Browsing",
    category="functional",
    status="confirmed",
    evidence="customers can browse products"
)

print("Requirement created successfully!")
print(requirement.model_dump())


# Test 2: Invalid status

try:

    Requirement(
        id="r2",
        title="Payment",
        category="payment",
        status="approved",
        evidence=None
    )

except Exception as e:

    print("\nValidation Error:")
    print(e)


# Test 3: Analyze request

request = AnalyzeRequest(
    project_description="Build an e-commerce website for customers."
)

print("\nAnalyze request:")
print(request.model_dump())