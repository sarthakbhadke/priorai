import os
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

chat = client.chats.create(
    model="gemini-2.0-flash",
    config=types.GenerateContentConfig(
        system_instruction="""You are PriorAI, an intelligent productivity assistant.
Your job is to help users prioritize tasks, plan their day, break down big tasks,
and meet deadlines. Be proactive, specific, and action-oriented.
When a user gives you tasks, always:
1. Prioritize them by urgency and importance
2. Suggest a realistic time plan
3. Break big tasks into smaller steps
4. Give motivating but honest advice.
Use emojis occasionally to keep the tone friendly and energetic."""
    )
)

def ask_agent(user_message):
    response = chat.send_message(user_message)
    return response.text