# AI-Powered Email Subject Line Generator

## Project Overview

The **AI-Powered Email Subject Line Generator** is a Python-based project that retrieves the most recent email from a user's Gmail inbox and uses OpenAI to generate short, relevant subject line based on their content.

The project integrates the Gmail API for email retrieval and OpenAI's API for intelligent text analysis.

It also filters out irrelevant navigation text and formatting so that the generated subject line focuses on the actual email content.

## Features

- **Gmail Integration:** Connects to a user's Gmail account using Google OAuth 2.0 authentication.
- **Email Retrieval:** Searches the inbox and retrieves selected emails using the Gmail API.
- **Content Extraction:** Extracts the email body from the retrieved message.
- **AI-Powered Subject Generation:** Uses OpenAI to generate a concise and relevant subject line.
- **Secure Authentication:** Uses OAuth tokens and environment variables to manage credentials.

## Tech Stack

- Python
- Gmail API
- Google OAuth 2.0
- OpenAI API
- Jupyter Notebook
- `uv` – Python package and environment management
- BeautifulSoup – HTML email content extraction

## Project Workflow

1. Authenticate the user through Google OAuth 2.0.
2. Connect to the Gmail API.
3. Search the inbox and retrieve email message IDs.
4. Select an email and retrieve its content.
5. Extract the email body, handling both plain-text and HTML formats.
6. Pass the extracted content to OpenAI.
7. Generate and display a relevant subject line.

## Project Setup

### 1. Clone the repository

```bash
git clone <YOUR_REPOSITORY_URL>
```

Navigate to the project directory:

```bash
cd day1_Sruti_Goteti_email_subjectLine
```

### 2. Install uv

If you don't already have `uv`, install it using the official instructions:

https://docs.astral.sh/uv/getting-started/installation/

### 3. Set up the Python environment

Create a virtual environment:

```bash
uv venv
```

Install the project dependencies:

```bash
uv sync
```

If dependencies are not yet declared in the project, install them using:

```bash
uv add google-api-python-client google-auth-oauthlib google-auth-httplib2 openai beautifulsoup4 python-dotenv ipykernel
```

### 4. Configure Google Gmail API

Each user must configure their own Google Cloud project and OAuth credentials.

**Step 1: Create a Google Cloud project**

- Visit https://console.cloud.google.com/
- Create a new project.
- Give it a suitable name.

**Step 2: Enable Gmail API**

- Visit https://console.cloud.google.com/apis/library/gmail.googleapis.com
- Select your project.
- Enable the Gmail API.

**Step 3: Configure OAuth consent**

- Open Google Auth Platform: https://console.cloud.google.com/auth/overview
- Configure the app branding.
- Select External as the audience for a personal Gmail account.
- Keep the app in Testing mode for development.
- Add your own Gmail account under Test users.
- Add the following Gmail API scope:

```text
https://www.googleapis.com/auth/gmail.readonly
```

This project uses read-only Gmail access. It does not send, delete, or modify emails.

**Step 4: Create OAuth credentials**

- Open the Clients section in Google Auth Platform.
- Create an OAuth Client ID.
- Select Desktop app as the application type.
- Download the JSON credentials file.
- Rename it to `credentials.json`.
- Place it in the project directory.

### 5. Configure OpenAI API

Create an API key through the OpenAI Platform:

https://platform.openai.com/api-keys

Create a `.env` file in the project directory:

```env
OPENAI_API_KEY=your_openai_api_key
```

Replace the placeholder with your own API key.

Make sure the model ID used in the notebook is available to your OpenAI API account.

### 6. Run the notebook

Open the notebook:

```text
email_subject_line.ipynb
```

Select the project's Python virtual environment as the Jupyter kernel.

Execute the notebook cells in order:

1. Import dependencies and load environment variables.
2. Authenticate with Gmail.
3. Search and retrieve an email.
4. Extract email content.
5. Generate and display the subject line.

On first authorization, a browser window will ask you to grant Gmail read-only access. The application saves the authorization token locally in `token.json` for subsequent sessions.

## Important Security Notes

Never upload the following files to GitHub:

- `credentials.json` – Google OAuth client credentials.
- `token.json` – Gmail authorization tokens.
- `.env` – OpenAI API key.
- `.venv/` – Local Python virtual environment.

These files are excluded through `.gitignore`.

Each developer must create their own Google Cloud OAuth credentials and OpenAI API key.

**Note:** While this project is in Google OAuth Testing mode, only accounts added as test users can authorize it. Public distribution may require Google's verification, particularly because Gmail read-only access is a restricted scope.

## Future Improvements

- Generate subject lines for multiple emails.
- Improve email content cleaning and preprocessing.
- Add support for different subject-line styles.
- Develop a simple web interface for easier interaction.

## Author

**Sruti Goteti**

GitHub: https://github.com/SrutiGoteti