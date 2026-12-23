from schemas import ProjectBrief


def verify_evidence(
    original_text: str,
    brief: ProjectBrief
) -> ProjectBrief:

    """
    Verify evidence for every confirmed requirement.

    If evidence is not found in the original client request,
    downgrade the requirement to needs_confirmation.
    """

    for requirement in brief.requirements:

        if requirement.status == "confirmed":

            evidence = requirement.evidence

            # Check whether evidence exists
            if not evidence:

                requirement.status = "needs_confirmation"

                requirement.reason = (
                    "No evidence was provided by the AI. "
                    "This requirement needs client confirmation."
                )

                continue

            # Exact substring verification
            if evidence not in original_text:

                requirement.status = "needs_confirmation"

                requirement.evidence = None

                requirement.reason = (
                    "The provided evidence could not be "
                    "verified against the original client request."
                )

    return brief