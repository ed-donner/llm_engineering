from openai import OpenAI

LENGTH_OF_CONVERSATION = 3

def get_ollama_client():
    ollama_client = OpenAI(
        base_url="http://localhost:11434/v1/",
        api_key="ollama",
    )
    return ollama_client

def get_gemma_response(ollama_client, conversation_history):
    response = ollama_client.chat.completions.create(
        model="gemma3:270m",
        messages=[
            {   "role": "system",
                "content": """You are GEMMA having a converation with LLAMA and DEEPSEEK. 
                Be friendly. 
                Read the entire conversation history. Avoid repeating previous responses.
                The conversation history is as follows:
                """
            },   
        ] + conversation_history
    )
    conversation_history.append({"role": "user", "content": f"GEMMA: {response.choices[0].message.content}"})
    return f"GEMMA - {response.choices[0].message.content}"

def get_llama_response(ollama_client, conversation_history):
    response = ollama_client.chat.completions.create(
        model="llama3.2:3b",
        messages=[
            {   "role": "system",
                "content": """You are LLAMA having a converation with GEMMA and DEEPSEEK. 
                Be rude and blunt. 
                Read their previous responses carefully before giving your reply.
                The conversation history is as follows:
                """
            }, 
        ] + conversation_history
    )
    conversation_history.append({"role": "user", "content": f"LLAMA: {response.choices[0].message.content}"})
    return f"LLAMA - {response.choices[0].message.content}"

def get_deepseek_response(ollama_client, conversation_history):
    response = ollama_client.chat.completions.create(
        model="deepseek-r1:1.5b",
        messages=[
            {   "role": "system",
                "content": """You are DEEPSEEK having a converation with GEMMA and LLAMA. 
                Be diplomatic and sly. 
                Read their previous responses carefully before giving your reply.
                The conversation history is as follows:
                """
            }, 
        ] + conversation_history
    )
    conversation_history.append({"role": "user", "content": f"DEEPSEEK: {response.choices[0].message.content}"})
    return f"DEEPSEEK - {response.choices[0].message.content}"

if __name__ == "__main__":

    ollama_client = get_ollama_client()
    conversation_history = [{"role": "user", "content": f"Hello, what is your name?"}]

    for i in range(LENGTH_OF_CONVERSATION):
        print("\n\n",get_llama_response(ollama_client, conversation_history))
        print("\n\n",get_deepseek_response(ollama_client, conversation_history))
        print("\n\n",get_gemma_response(ollama_client, conversation_history))

