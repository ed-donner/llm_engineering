
# Step 1: Create your prompts

system_prompt = "you are an helping assistant"

user_prompt = """
what is python?
how to use it?
"""

# Step 2: Make the messages list

messages = [
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": user_prompt}
]

# Step 3: Call OpenAI
response = openai.chat.completions.create(
    model="openai/gpt-oss-120b",
    reasoning_effort="low",
    messages=messages
)

# Step 4: Print the result
print(response.choices[0].message.content)
