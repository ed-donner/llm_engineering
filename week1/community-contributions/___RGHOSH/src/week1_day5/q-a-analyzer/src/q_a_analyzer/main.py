# src/tech_explainer/main.py
import textwrap
from llm_service import get_explanation, APP_NAME

# The exact question from the Week 1 Exercise image
CODE_SNIPPET = """
yield from {book.get("author") for book in books if book.get("author")}
"""

def main():
    print(f"Welcome to {APP_NAME}!")
    print("=" * 50)
    print("Analyzing the following snippet:")
    print(textwrap.indent(CODE_SNIPPET.strip(), '    '))
    print("-" * 50)
    
    explanation = get_explanation(CODE_SNIPPET)
    
    print("\n📝 Explanation:\n")
    print(explanation)
    print("\n" + "=" * 50)

if __name__ == "__main__":
    main()