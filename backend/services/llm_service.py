import os
import json

from groq import Groq
from dotenv import load_dotenv

from prompts import SYSTEM_PROMPT
from schemas import ProjectBrief


# Load environment variables
load_dotenv()


# Groq configuration
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "llama-3.3-70b-versatile"
)


def analyze_project(project_description: str) -> ProjectBrief:

    """
    Analyze a client's project description using Groq
    and return a validated ProjectBrief.
    """

    # Check API key
    if not GROQ_API_KEY:
        raise RuntimeError(
            "GROQ_API_KEY is missing. Check your .env file."
        )

    # Initialize Groq client
    client = Groq(api_key=GROQ_API_KEY)

    try:

        # Send request to Groq
        response = client.chat.completions.create(

            model=GROQ_MODEL,

            messages=[
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                },

                {
                    "role": "user",
                    "content": (
                        "Analyze the following client request. "
                        "Use it as the sole source of evidence. "
                        "Preserve exact quotations.\n\n"
                        "CLIENT REQUEST:\n"
                        + project_description
                    )
                }
            ],

            response_format={
                "type": "json_object"
            },

            temperature=0.2,

            max_tokens=4000
        )

        # Extract AI response
        ai_response = response.choices[0].message.content

        if not ai_response:
            raise ValueError("Groq returned an empty response.")

        # Convert JSON string into Python dictionary
        parsed_response = json.loads(ai_response)

        # Validate using Pydantic
        project_brief = ProjectBrief.model_validate(
            parsed_response
        )

        return project_brief

    except json.JSONDecodeError as e:

        raise ValueError(
            f"AI returned invalid JSON: {str(e)}"
        ) from e

    except Exception as e:

        raise RuntimeError(
            f"Project analysis failed: {str(e)}"
        ) from e