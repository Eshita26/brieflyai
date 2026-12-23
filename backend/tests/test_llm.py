from services.llm_service import analyze_project


sample_request = """
I want an online store for my home bakery where
customers can browse cakes, customize flavors and
messages on the cake, and place orders for weekend
delivery.

It would be nice if they could pay online and
track their order, and I need a simple way to
pause orders when I'm fully booked.
"""


try:

    print("Analyzing project...\n")

    brief = analyze_project(sample_request)

    print("ANALYSIS SUCCESSFUL!\n")

    print(brief.model_dump_json(indent=4))

    print("\nPROJECT DOMAIN:")
    print(brief.domain)

    print("\nREQUIREMENTS:")

    for requirement in brief.requirements:

        print(
            requirement.id,
            requirement.title,
            requirement.status
        )

    print("\nCLIENT QUESTIONS:")

    for question in brief.questions:

        print(
            question.priority,
            question.question
        )


except Exception as e:

    print("ERROR:", e)