import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

ai = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("GROQ_API_KEY"))

def ask_llm(prompt: str) -> str:
    reply = ai.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=[{"role": "user", "content": prompt}],
    )
    return reply.choices[0].message.content