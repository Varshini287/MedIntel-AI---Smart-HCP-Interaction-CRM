import json
from datetime import datetime, timedelta
from langchain_groq import ChatGroq
from sqlalchemy.orm import Session
from .. import models

llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0)


def extract_json(text: str) -> dict:
    """Groq sometimes wraps JSON in markdown fences - strip them."""
    text = text.strip().replace("```json", "").replace("```", "")
    return json.loads(text)


# ---------- TOOL 1: Log Interaction ----------
def log_interaction(db: Session, raw_text: str) -> dict:
    prompt = f"""Extract structured info from this field rep's note about a doctor visit.
Return ONLY valid JSON, no other text, in this exact format:
{{"hcp_name": "...", "topic": "...", "summary": "...", "sentiment": "positive|neutral|negative", "samples_given": ["..."]}}

Note: {raw_text}
"""
    response = llm.invoke(prompt)
    data = extract_json(response.content)

    hcp = db.query(models.HCP).filter(models.HCP.name.ilike(data["hcp_name"])).first()
    if not hcp:
        hcp = models.HCP(name=data["hcp_name"])
        db.add(hcp)
        db.commit()
        db.refresh(hcp)

    interaction = models.Interaction(
        hcp_id=hcp.id,
        topic=data.get("topic"),
        summary=data.get("summary"),
        sentiment=data.get("sentiment", "neutral"),
        samples_given=data.get("samples_given", []),
        channel="chat",
        raw_input=raw_text,
    )
    db.add(interaction)
    db.commit()
    db.refresh(interaction)

    return {
        "tool": "log_interaction",
        "interaction_id": str(interaction.id),
        "hcp_name": data["hcp_name"],
        "summary": interaction.summary,
        "message": f"Logged your visit with {data['hcp_name']} — {data.get('summary')}"
    }


# ---------- TOOL 2: Edit Interaction ----------
def edit_interaction(db: Session, raw_text: str) -> dict:
    # Grab the most recent interaction (in a real UI, the user would specify one)
    interaction = db.query(models.Interaction).order_by(models.Interaction.created_at.desc()).first()
    if not interaction:
        return {"tool": "edit_interaction", "message": "No interaction found to edit."}

    prompt = f"""The existing logged interaction is: {interaction.summary}
The rep wants to correct it with this instruction: "{raw_text}"
Return ONLY valid JSON with only the fields that should change, e.g.:
{{"topic": "...", "summary": "...", "sentiment": "..."}}
"""
    response = llm.invoke(prompt)
    changes = extract_json(response.content)

    before = {"topic": interaction.topic, "summary": interaction.summary, "sentiment": interaction.sentiment}
    for field, value in changes.items():
        if hasattr(interaction, field):
            setattr(interaction, field, value)

    db.commit()
    db.refresh(interaction)

    return {
        "tool": "edit_interaction",
        "interaction_id": str(interaction.id),
        "before": before,
        "after": changes,
        "message": f"Updated the interaction: {changes}"
    }


# ---------- TOOL 3: Search Past Interactions ----------
def search_past_interactions(db: Session, raw_text: str) -> dict:
    prompt = f"""Extract the HCP name being asked about from this query. Return ONLY JSON:
{{"hcp_name": "..."}}
Query: {raw_text}
"""
    response = llm.invoke(prompt)
    data = extract_json(response.content)
    hcp_name = data.get("hcp_name", "")

    hcp = db.query(models.HCP).filter(models.HCP.name.ilike(f"%{hcp_name}%")).first()
    if not hcp:
        return {"tool": "search_past_interactions", "message": f"No records found for {hcp_name}."}

    past = db.query(models.Interaction).filter(models.Interaction.hcp_id == hcp.id).order_by(
        models.Interaction.created_at.desc()).limit(5).all()

    if not past:
        return {"tool": "search_past_interactions", "message": f"No past interactions with {hcp_name}."}

    history_text = "\n".join([f"- {i.interaction_date}: {i.summary}" for i in past])
    summary_prompt = f"Summarize these past visits with {hcp_name} in 2-3 sentences:\n{history_text}"
    summary_response = llm.invoke(summary_prompt)

    return {
        "tool": "search_past_interactions",
        "hcp_name": hcp_name,
        "message": summary_response.content
    }


# ---------- TOOL 4: Schedule Followup ----------
def schedule_followup(db: Session, raw_text: str) -> dict:
    interaction = db.query(models.Interaction).order_by(models.Interaction.created_at.desc()).first()

    prompt = f"""Extract a follow-up commitment from this text. Return ONLY JSON:
{{"description": "...", "days_from_now": <integer>}}
Text: {raw_text}
"""
    response = llm.invoke(prompt)
    data = extract_json(response.content)

    due_date = datetime.utcnow() + timedelta(days=data.get("days_from_now", 7))

    followup = models.Followup(
        interaction_id=interaction.id if interaction else None,
        due_date=due_date,
        description=data.get("description"),
    )
    db.add(followup)
    db.commit()
    db.refresh(followup)

    return {
        "tool": "schedule_followup",
        "due_date": due_date.strftime("%Y-%m-%d"),
        "description": followup.description,
        "message": f"Follow-up scheduled: {followup.description} by {due_date.strftime('%Y-%m-%d')}"
    }


# ---------- TOOL 5: Compliance Check ----------
def compliance_check(db: Session, raw_text: str) -> dict:
    interaction = db.query(models.Interaction).order_by(models.Interaction.created_at.desc()).first()

    prompt = f"""You are a pharma compliance reviewer. Check this interaction note for risky language
(off-label claims, promises beyond policy, negative regulatory sentiment).
Return ONLY JSON: {{"flag": "clean|review", "reason": "..."}}
Note: {raw_text}
"""
    response = llm.invoke(prompt)
    data = extract_json(response.content)

    if interaction:
        interaction.compliance_flag = data.get("flag", "clean")
        interaction.compliance_reason = data.get("reason")
        db.commit()

    return {
        "tool": "compliance_check",
        "flag": data.get("flag"),
        "reason": data.get("reason"),
        "message": f"Compliance check: {data.get('flag')} — {data.get('reason')}"
    }