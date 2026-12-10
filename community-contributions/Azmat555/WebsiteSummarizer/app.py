# ============================================================
# IMPORTS
# ============================================================

import os
import streamlit as st

from dotenv import load_dotenv
from openai import OpenAI
from scraper import fetch_website_contents

# ============================================================
# STREAMLIT PAGE CONFIGURATION
# ============================================================

st.set_page_config(page_title="AI Website Summarizer", page_icon="🤖", layout="wide")


# ============================================================
# LOAD ENVIRONMENT VARIABLES
# ============================================================

load_dotenv(override=True)

api_key = os.getenv("GEMINI_API_KEY")
app_password = os.getenv("APP_PASSWORD")


# ============================================================
# CHECK API KEY
# ============================================================

if not api_key:
    raise ValueError(
        "No GEMINI_API_KEY was found. " "Please add GEMINI_API_KEY to your .env file."
    )

if not app_password:
    raise ValueError("APP_PASSWORD is missing.")

# ============================================================
# AUTHENTICATION
# ============================================================


def login():
    st.title("🔒 AI Website Summarizer")

    st.subheader("Authentication Required")

    password = st.text_input(
        "Enter Password",
        type="password",
    )

    if st.button("🔓 Unlock"):
        if password == app_password:
            st.session_state["authenticated"] = True
            st.rerun()
        else:
            st.error("❌ Incorrect password.")


if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False


if not st.session_state["authenticated"]:
    login()
    st.stop()
# ============================================================
# CREATE OPENAI CLIENT
# ============================================================

# We are using the OpenAI Python SDK.
# Gemini provides an OpenAI-compatible API.

openai = OpenAI(
    api_key=api_key, base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)


# ============================================================
# TEST MESSAGE
# ============================================================

# This keeps the same basic test from your course.

message = "Hello, GPT! This is my first ever message to you! Hi!"

messages = [{"role": "user", "content": message}]


# ============================================================
# TEST THE API CONNECTION
# ============================================================


def test_api_connection():

    response = openai.chat.completions.create(
        model="gemini-3.6-flash", messages=messages
    )

    return response.choices[0].message.content


# ============================================================
# SYSTEM PROMPT
# ============================================================

system_prompt = """
You are a snarky assistant that analyzes the contents of a website,

and provides a short, snarky, humorous summary, ignoring text that

might be navigation related.

Respond in markdown.

Do not wrap the markdown in a code block - respond just with the markdown.
"""


# ============================================================
# USER PROMPT
# ============================================================

user_prompt_prefix = """
Here are the contents of a website.

Provide a short summary of this website.

If it includes news or announcements, then summarize these too.
"""


# ============================================================
# CREATE MESSAGES
# ============================================================

# This creates the exact structure required by
# openai.chat.completions.create()


def messages_for(website):

    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt_prefix + website},
    ]


# ============================================================
# SUMMARIZE WEBSITE
# ============================================================


def summarize(url):

    # Fetch website content
    website = fetch_website_contents(url)

    # Send website content to Gemini
    response = openai.chat.completions.create(
        model="gemini-3.6-flash", messages=messages_for(website)
    )

    # Return AI generated summary
    return website, response.choices[0].message.content


# ============================================================
# STREAMLIT UI
# ============================================================

st.title("🤖 AI Website Summarizer")

st.write(
    "Enter any website URL and let Gemini analyze and summarize " "the website content."
)

st.divider()


# ============================================================
# URL INPUT
# ============================================================

url = st.text_input("🌐 Enter Website URL", placeholder="https://example.com")


# ============================================================
# ANALYZE BUTTON
# ============================================================

st.markdown(
    """
<style>
div.stButton > button {
    background-color: #e5e7eb;
    color: #111827;
    border: 1px solid #d1d5db;
    border-radius: 6px;
}

div.stButton > button:hover {
    background-color: #d1d5db;
    color: #111827;
}
</style>
""",
    unsafe_allow_html=True,
)
if st.button("🚀 Analyze Website"):

    if not url:

        st.warning("Please enter a website URL.")

    else:

        try:

            # ------------------------------------------------
            # API TEST
            # ------------------------------------------------

            with st.spinner("Connecting to Gemini..."):

                test_response = test_api_connection()

            # ------------------------------------------------
            # API TEST RESULT
            # ------------------------------------------------

            st.subheader("🔌 API Test Response")

            st.success("Gemini API connection successful.")

            with st.expander("View API Test Response"):

                st.write(test_response)

            # ------------------------------------------------
            # WEBSITE CONTENT
            # ------------------------------------------------

            with st.spinner("Fetching website content..."):

                website, summary = summarize(url)

            # ------------------------------------------------
            # WEBSITE CONTENT
            # ------------------------------------------------

            st.subheader("🌐 Website Content")

            with st.expander("View Scraped Website Content", expanded=True):

                st.text(website)

            # ------------------------------------------------
            # CREATE MESSAGES
            # ------------------------------------------------

            generated_messages = messages_for(website)

            # ------------------------------------------------
            # MESSAGES GENERATED FOR WEBSITE
            # ------------------------------------------------

            st.subheader("💬 Messages Generated for the Website")

            with st.expander("View Generated Messages"):

                st.json(generated_messages)

            # ============================================================
            # WEBSITE SUMMARY
            # ============================================================

            st.subheader("✨ Website Summary")

            # Store summary in session state
            st.session_state["summary"] = summary

            # Summary box with border
            st.markdown(
                """
                  <style>
                .summary-box {
                border: 1px solid #555;
                 border-radius: 10px;
               padding: 24px;
                   margin-top: 10px;
               background-color: #111318;
             line-height: 1.7;
             }
               </style>
                 """,
                unsafe_allow_html=True,
            )

            # Summary content
            st.markdown(
                f"""
                 <div class="summary-box">
                       {summary}
                 </div>
                  """,
                unsafe_allow_html=True,
            )

            # Copy button
            st.components.v1.html(
                f"""
                     <script>
                    function copySummary() {{
                     const summary = `{summary.replace("`", "\\`")}`;

                     navigator.clipboard.writeText(summary).then(function() {{
                      document.getElementById("copy-status").innerText =
                        "✅ Summary copied!";
                      }});
                   }}
                  </script>

                  <button
                    onclick="copySummary()"
                     style="
                      margin-top: 12px;
                    padding: 8px 18px;
                         border-radius: 6px;
                      border: 1px solid #666;
                     background: #262730;
                        color: white;
                     cursor: pointer;
                     font-size: 14px;
                  "
                  >
                   📋 Copy Summary
                  </button>

                   <span
                   id="copy-status"
                        style="margin-left: 10px; color: #4CAF50;"
                      ></span>
                           """,
                height=60,
            )

            # ------------------------------------------------
            # SUCCESS MESSAGE
            # ------------------------------------------------

            st.success("Website analysis completed successfully.")

        except Exception as error:

            st.error(f"Something went wrong: {str(error)}")


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption("Built with Python • Streamlit • BeautifulSoup • " "OpenAI SDK • Gemini API")
