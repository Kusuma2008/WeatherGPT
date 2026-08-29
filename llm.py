import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    raise ValueError("OPENAI_API_KEY is missing from .env")

client = OpenAI(api_key=api_key)


def generate_answer(question, weather_data):

    prompt = f"""
You are WeatherGPT, an AI weather assistant.

The user asked:

{question}

Here is the latest weather data retrieved from the weather API:

{weather_data}

Answer the user's question using ONLY the provided weather data.

If the requested information is not available in the data,
clearly say that it is not available.

Do not invent weather information.

Give a simple, useful answer to the user.
"""

    response = client.responses.create(
        model="gpt-5",
        input=prompt
    )

    return response.output_text