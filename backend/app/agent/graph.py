import json
from langchain_groq import ChatGroq
from sqlalchemy.orm import Session
from . import tools

router_llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0)


def classify_intent(message: str) -> str:
    prompt = f"""Classify this field rep message into exactly one category:
- "log" : describing a new HCP visit/interaction
- "edit" : correcting or modifying a previously logged interaction
- "search" : asking about past interactions with an HCP
- "followup" : mentioning a commitment or promise to do something later
- "compliance" : explicitly asking for a compliance/risk check

Return ONLY the single word category, nothing else.

Message: {message}
"""
    response = router_llm.invoke(prompt)
    intent = response.content.strip().lower()
    for valid in ["log", "edit", "search", "followup", "compliance"]:
        if valid in intent:
            return valid
    return "log"  # default fallback


def run_agent(message: str, db: Session) -> dict:
    intent = classify_intent(message)

    if intent == "log":
        result = tools.log_interaction(db, message)
    elif intent == "edit":
        result = tools.edit_interaction(db, message)
    elif intent == "search":
        result = tools.search_past_interactions(db, message)
    elif intent == "followup":
        result = tools.schedule_followup(db, message)
    elif intent == "compliance":
        result = tools.compliance_check(db, message)
    else:
        result = {"message": "Sorry, I couldn't understand that."}

    result["intent"] = intent
    return result