import gradio as gr
import openai
import sqlite3
import json

# Define the tool functions
get_ticket_price_function = {
    "name": "get_ticket_price",
    "description": "Get the price of a return ticket to the destination city.",
    "parameters": {
        "type": "object",
        "properties": {
            "destination_city": {
                "type": "string",
                "description": "The city that the customer wants to travel to",
            },
        },
        "required": ["destination_city"],
        "additionalProperties": False
    }
}

tools = [{"type": "function", "function": get_ticket_price_function}]

system_message = "You are a helpful assistant for an Airline called FlightAI. Give short, courteous answers, no more than 1 sentence. Always be accurate. If you don't know the answer, say so."

set_ticket_price_function = {
    "name": "set_ticket_price",
    "description": "Set the price of a return ticket to the destination city.",
    "parameters": {
        "type": "object",
        "properties": {
            "destination_city": {
                "type": "string",
                "description": "The city that the customer wants to travel to",
            },
            "price": {
                "type": "number",
                "description": "The price of the ticket",
            },
        },
        "required": ["destination_city", "price"],
        "additionalProperties": False
    }
}

tools.append({"type": "function", "function": set_ticket_price_function})

# Database setup
DB = "prices.db"

def setup_database():
    with sqlite3.connect(DB) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS prices (
                city TEXT PRIMARY KEY,
                price REAL NOT NULL
            )
        """)
        conn.commit()

# Initialize the client
client = openai.OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")

def chat(message, history):
    history = [{"role": h["role"], "content": h["content"]} for h in history]
    messages = [{"role": "system", "content": system_message}, *history, {"role": "user", "content": message}]

    response = client.chat.completions.create(
        model="gpt-oss:latest",
        messages=messages,
        tools=tools
    )

    while response.choices[0].finish_reason=="tool_calls":
        message = response.choices[0].message
        response = handle_tool_call(message)
        messages.append(message)
        messages.append(response)
        response = client.chat.completions.create(model="gpt-oss:latest", reasoning_effort="none", messages=messages)
    return response.choices[0].message.content

def handle_tool_call(message):
    tool_call = message.tool_calls[0]
    if tool_call.function.name == "get_ticket_price":
        arguments = json.loads(tool_call.function.arguments)
        city = arguments.get('destination_city')
        price_details = get_ticket_price(city)
        response = {
            "role": "tool",
            "content": price_details,
            "tool_call_id": tool_call.id
        }
        return response
    elif tool_call.function.name == "set_ticket_price":
        arguments = json.loads(tool_call.function.arguments)
        city = arguments.get('destination_city')
        price = arguments.get('price')
        set_ticket_price(city, price)
        response = {
            "role": "tool",
            "content": f"Ticket price for {city} has been set to {price}",
            "tool_call_id": tool_call.id
        }
        return response

def get_ticket_price(city):
    with sqlite3.connect(DB) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT price FROM prices WHERE city = ?", (city,))
        result = cursor.fetchone()
        return result[0] if result else "Ticket price not found for this city"

def set_ticket_price(city, price):
    with sqlite3.connect(DB) as conn:
        cursor = conn.cursor()
        cursor.execute("INSERT OR REPLACE INTO prices (city, price) VALUES (?, ?)", (city, price))
        conn.commit()

if __name__ == "__main__":
    setup_database()
    gr.ChatInterface(fn=chat, title="Airline AI Assistant", type="messages").launch(inbrowser=True)