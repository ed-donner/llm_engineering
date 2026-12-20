import gradio as gr
from dotenv import load_dotenv

from answer import answer_question

load_dotenv(override=True)


def format_context(context):
    result = "## Retrieved Railway Context\n\n"

    for doc in context:
        name = doc.metadata.get("name", "Unknown")
        file_id = doc.metadata.get("source")
        section = doc.metadata.get("section", "")
        subsection = doc.metadata.get("subsection", "")

        url = f"https://drive.google.com/open?id={file_id}"

        result += f"**Source:** [{name}]({url})\n\n"
        result += f"**Section:** {section}\n\n"

        if subsection:
            result += f"**Subsection:** {subsection}\n\n"

        result += doc.page_content + "\n\n"
        result += "---\n\n"

    return result


def chat(history):
    last_message = history[-1]["content"]
    prior = history[:-1]

    answer, context = answer_question(last_message, prior)

    history.append({
        "role": "assistant",
        "content": answer
    })

    return history, format_context(context)


def main():

    def put_message_in_chatbot(message, history):
        return "", history + [
            {"role": "user", "content": message}
        ]

    theme = gr.themes.Soft(
        font=["Inter", "system-ui", "sans-serif"]
    )

    with gr.Blocks(title="RailMemory", theme=theme) as ui:

        gr.Markdown(
            "# 🚆 RailMemory\n"
            "AI-powered railway knowledge assistant.\n\n"
            "Ask questions about bookings, cancellations, refunds, "
            "onboard services and technical documentation.\n\n"
            "*Powered by fictional BharatRail documentation "
            "retrieved from Google Drive.*"
        )

        with gr.Row():

            with gr.Column(scale=1):

                chatbot = gr.Chatbot(
                    label="Conversation",
                    height=600,
                    type="messages",
                    show_copy_button=True,
                )

                message = gr.Textbox(
                    placeholder="Example: What is the cancellation charge for Sleeper Class?",
                    show_label=False,
                )

            with gr.Column(scale=1):

                context_markdown = gr.Markdown(
                    value="Retrieved railway context will appear here.",
                    container=True,
                    height=600,
                )

        message.submit(
            put_message_in_chatbot,
            inputs=[message, chatbot],
            outputs=[message, chatbot],
        ).then(
            chat,
            inputs=chatbot,
            outputs=[chatbot, context_markdown]
        )

    ui.launch(inbrowser=True)


if __name__ == "__main__":
    main()