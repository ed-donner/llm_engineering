from scraper import fetch_website_contents
import gradio as gr
import dotenv
import os
import openai

dotenv.load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found in environment variables")


def call_gemini(url, model):
    client = openai.OpenAI(api_key=GEMINI_API_KEY, base_url="https://generativelanguage.googleapis.com/v1beta/")
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": """ You are a professional company brochure writer.

                Generate a comprehensive and attractive company brochure
                using the company's website content.

                Include:
                1. Company Introduction
                2. About Us
                3. Vision and Mission
                4. Products and Services
                5. Key Features and Benefits
                6. Why Choose Us
                7. Industry Expertise
                8. Contact Information

                Use professional, engaging language.
                Do not invent company information.
                Do not use code blocks."""},
            {"role": "user", "content": f"Generate a company brochure for the following website content: {fetch_website_contents(url)}"}
        ],
        stream=True
    )

    brochure = ""
    for chunk in response:
        content = chunk.choices[0].delta.content

        if content:
            brochure += content
            yield brochure

if __name__ == "__main__":

    message_input = gr.Textbox(label="Enter company website URL", placeholder="https://example.com", lines=10)
    model = gr.Dropdown(label="Select Model", choices=["gemini-3.5-flash-lite", "gemini-3.1-flash-lite","gemini-2.5-flash"], value="gemini-3.5-flash-lite")
    message_output = gr.Markdown(label="Company Brochure")

    view = gr.Interface(fn=call_gemini, inputs=[message_input,model], outputs=[message_output])
    view.launch(inbrowser=True)
