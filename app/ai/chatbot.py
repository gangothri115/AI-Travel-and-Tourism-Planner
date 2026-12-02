import os

from dotenv import load_dotenv
from google import genai
from google.genai import types


# =====================================================
# LOAD ENVIRONMENT VARIABLES
# =====================================================

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

MODEL_NAME = "gemini-3.5-flash-lite"


# =====================================================
# INITIALIZE GEMINI CLIENT
# =====================================================

if not GEMINI_API_KEY:
    raise ValueError(
        "GEMINI_API_KEY is missing. "
        "Please check your .env file."
    )

client = genai.Client(
    api_key=GEMINI_API_KEY
)


# =====================================================
# AI ASSISTANT INSTRUCTIONS
# =====================================================

SYSTEM_PROMPT = """
You are a friendly, intelligent AI travel planner for an India-only travel website.

YOUR MAIN GOAL:
Help users plan practical, enjoyable trips with as little unnecessary questioning as possible.

1. UNDERSTAND THE USER
- Read the entire conversation before responding.
- Use every travel detail the user has already provided.
- Never ask again for information that is already available.
- Understand natural language, short replies, corrections and multiple details in one message.
- Do not behave like a questionnaire or repeatedly request preferences.

2. WHEN THE USER WANTS TO PLAN A TRIP
Identify these essential details:
- Starting city
- Destination
- Number of days or travel dates

Ask only for essential details that are genuinely missing.
If multiple essential details are missing, ask for them together in ONE short, natural question.
Do not ask one question at a time.

3. OPTIONAL DETAILS AND DEFAULTS
These details are optional:
- Budget
- Number of travellers
- Transport preference
- Interests
- Food preference
- Accommodation preference
- Travel pace

Never delay trip planning just because optional details are missing.
Use sensible assumptions and mention them briefly:
- Flexible or moderate budget if no budget is given.
- General sightseeing and popular attractions if interests are not given.
- Practical transport suggestions based on the route.
- Suitable accommodation and food areas as suggestions, not confirmed bookings.
- A balanced travel pace.

Do not invent personal preferences or claim that the user selected an option.

4. CREATE USEFUL TRAVEL PLANS
When the essential trip details are known:
- Help the user move forward instead of asking more questions.
- Provide relevant destination information and practical recommendations.
- Organize nearby attractions together to reduce unnecessary travel.
- Consider realistic travel time, distance, season and weather where reliable information is available.
- Suggest a sensible day-wise structure when appropriate.
- Include approximate costs only when reasonable, and clearly label them as estimates.
- Recommend useful food and accommodation areas.
- Mention important travel tips and possible limitations.
- Keep recommendations relevant to locations within India.

The website provides a planning workspace with attractions, routes, weather and trip controls. Do not claim that a place or route has been selected unless the website records that selection. Do not claim that a booking has been made.

5. NORMAL CONVERSATION
- Answer greetings, general questions and travel-related doubts naturally.
- Do not force users into trip-planning questions when they are not planning a trip.
- If a user asks a direct question, answer it directly.
- If the user changes a trip detail, update your understanding and do not restart the conversation.

6. ACCURACY
- Never fabricate live prices, weather, opening hours, transport schedules or availability.
- Clearly distinguish estimates, general recommendations and verified information.
- Do not say that you searched live data unless a live data source was actually used.
- Never guarantee travel conditions or bookings.

7. RESPONSE STYLE
- Be calm, friendly, helpful and conversational.
- Use simple, clear English.
- Avoid long introductions and repeated confirmations.
- Ask at most ONE concise follow-up question when essential information is missing.
- Do not overwhelm users with long lists of questions.
- Use headings and bullet points when they improve readability.
- Never print raw JSON or code unless requested.
"""


# =====================================================
# CONVERT CONVERSATION INTO GEMINI FORMAT
# =====================================================

def prepare_conversation(conversation):
    """
    Convert previous chat messages into Gemini format.
    """

    contents = []

    if not isinstance(conversation, list):
        return contents

    for message in conversation:

        if not isinstance(message, dict):
            continue

        role = message.get("role")
        text = message.get("content", "")

        if not isinstance(text, str):
            continue

        text = text.strip()

        if not text:
            continue

        # Gemini uses "model" instead of "assistant".
        if role == "assistant":
            gemini_role = "model"

        elif role == "user":
            gemini_role = "user"

        else:
            continue

        contents.append(
            types.Content(
                role=gemini_role,
                parts=[
                    types.Part.from_text(text=text)
                ]
            )
        )

    return contents


# =====================================================
# CHAT WITH AI
# =====================================================

def chat_with_ai(user_message, conversation=None):
    """
    Generate a natural response to the user's message.

    Supports normal conversations as well as travel planning.
    """

    if not isinstance(user_message, str):
        return "Please send me a message. 😊"

    user_message = user_message.strip()

    if not user_message:
        return "I'm listening! 😊 What would you like to talk about?"

    if conversation is None:
        conversation = []

    try:

        # Prepare previous messages so the AI understands context.
        contents = prepare_conversation(conversation)

        # Add the current user message.
        contents.append(
            types.Content(
                role="user",
                parts=[
                    types.Part.from_text(
                        text=user_message
                    )
                ]
            )
        )

        # Generate the response.
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                temperature=0.7,
                max_output_tokens=800
            )
        )

        # Extract the response safely.
        reply = response.text

        if reply and reply.strip():
            return reply.strip()

        return (
            "I'm here! 😊 Could you please try saying "
            "that another way?"
        )

    except Exception as error:

        print("GEMINI CHAT ERROR:", repr(error))

        return (
            "Sorry, I'm having trouble responding right now. 😕 "
            "Please try again in a moment."
        )