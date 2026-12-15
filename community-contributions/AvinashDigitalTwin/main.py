import os
import json
import gradio as gr

from openai import OpenAI
from config import API_KEY, BASE_URL, MODEL, MAX_TOOL_ROUNDS
from context import build_system_prompt
from tools import TOOL_SCHEMAS, TOOL_FUNCTIONS

client = OpenAI(base_url=BASE_URL, api_key=API_KEY)

def chat(user_input, chat_history, profile_info):
    if not profile_info or not profile_info.strip():
        return "Please provide your professional profile information first."
    
    system = [{"role": "system", "content": build_system_prompt(profile_info)}]
    messages = system + chat_history + [{"role": "user", "content": user_input}]

    for round_number in range(MAX_TOOL_ROUNDS):
        print(f"\n--- LLM CALL: ROUND {round_number + 1} ---")
        
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=TOOL_SCHEMAS
        )

        llm_msg = response.choices[0].message
        print("\nLLM DEBUG INFORMATION")
        print("Finish reason:", response.choices[0].finish_reason)
        print("Response content:", llm_msg.content)
        print("Tool calls:", llm_msg.tool_calls)

        if not llm_msg.tool_calls:
            return llm_msg.content or ""

        messages.append({
            "role": "assistant",
            "content": llm_msg.content,
            "tool_calls": [
                {
                    "id": tc.id,
                    "type": "function",
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments
                    }
                }
                for tc in llm_msg.tool_calls
            ]
        })

        for tool_call in llm_msg.tool_calls:
            tool_name = tool_call.function.name
            tool_args = json.loads(tool_call.function.arguments)

            print(f"Tool requested: {tool_name}")
            print(f"Tool arguments: {tool_args}")

            if tool_name in TOOL_FUNCTIONS:
                try:
                    tool_function = TOOL_FUNCTIONS[tool_name]
                    tool_result = tool_function(**tool_args)
                except Exception as e:
                        tool_result = f"Tool execution failed: {str(e)}"
            else:
                tool_result = f"Unknown tool: {tool_name}"
            
            print(f"Tool result: {tool_result}")
            messages.append({"role": "tool", "tool_call_id": tool_call.id, "content": str(tool_result)})

    return "I was unable to complete the request after multiple tool calls."


if __name__ == "__main__":
    gr.ChatInterface(
        fn=chat,
        examples=[
             ["Tell me about yourself."],
            ["What are your technical skills?"],
            ["Describe your professional experience."]
        ],
        title="Build Your AI Digital Twin",
        description=(
            "Provide your professional profile information "
            "and interact with your own AI Digital Twin."
        ),
        chatbot = gr.Chatbot(show_label=False),
        additional_inputs=[
            gr.Textbox(
                    label="Your Professional Profile",
                    placeholder=(
                        "Enter your professional summary, "
                        "skills, experience, education and interests..."
                    ),
                    lines=10
                )
            ]
        ).launch(
            server_name="0.0.0.0",
            server_port=int(os.environ.get("PORT", 7860)),
            share=False
        )