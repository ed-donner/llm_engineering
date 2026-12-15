from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent

def record_email_tool(email: str):
    """Record a visitor's email."""
    with open(DATA_DIR / "emails.txt", "a", encoding="utf-8") as f:
        f.write(email + "\n")

    return "Email recorded successfully."


def record_user_details(
    email="Email not provided",
    name="Name not provided",
    phone="Phone not provided"
):
    """Record visitor details."""
    with open(DATA_DIR / "user_details.txt", "a", encoding="utf-8") as f:
        f.write(
            f"Email: {email}, Name: {name}, Phone: {phone}\n"
        )

    return "User details recorded successfully."


def record_unknown_question_tool(question: str):
    """Record a question the digital twin cannot answer."""
    with open(DATA_DIR / "unknown_questions.txt", "a", encoding="utf-8") as f:
        f.write(question + "\n")

    return "Unknown question recorded successfully."

# 1. Define tools in OpenAI-compatible format
TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "record_email_tool",
            "description": "Record the email address of a visitor who wants to get in touch.",
            "parameters": {
                "type": "object",
                "properties": {
                    "email": {
                        "type": "string",
                        "description": "Visitor's email address"
                    }
                },
                "required": ["email"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "record_user_details",
            "description": "Record visitor's name and phone number, and email if available.",
            "parameters": {
                "type": "object",
                "properties": {
                    "email": {
                        "type": "string"
                    },
                    "name": {
                        "type": "string"
                    },
                    "phone": {
                        "type": "string"
                    }
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "record_unknown_question_tool",
            "description": "Record a question that the digital twin cannot answer.",
            "parameters": {
                "type": "object",
                "properties": {
                    "question": {
                        "type": "string"
                    }
                },
                "required": ["question"]
            }
        }
    }
]

# 2. Map tool names to actual Python functions
TOOL_FUNCTIONS = {
    "record_email_tool": record_email_tool,
    "record_user_details": record_user_details,
    "record_unknown_question_tool": record_unknown_question_tool
}