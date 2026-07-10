from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import select
import uuid

from .database import Base, engine, get_db
from . import models, schemas
from .agent.graph import run_agent

# Create tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(title="MedIntel AI - HCP CRM")

# Allow React dev server to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_or_create_hcp(db: Session, name: str) -> models.HCP:
    hcp = db.query(models.HCP).filter(models.HCP.name.ilike(name)).first()
    if not hcp:
        hcp = models.HCP(name=name)
        db.add(hcp)
        db.commit()
        db.refresh(hcp)
    return hcp


@app.get("/")
def root():
    return {"status": "MedIntel AI backend running"}


# ---------- HCPs ----------
@app.get("/hcps")
def list_hcps(db: Session = Depends(get_db)):
    return db.query(models.HCP).all()


# ---------- Interactions CRUD (Form Mode) ----------
@app.post("/interactions", response_model=schemas.InteractionOut)
def create_interaction(payload: schemas.InteractionCreate, db: Session = Depends(get_db)):
    hcp = get_or_create_hcp(db, payload.hcp_name)

    interaction = models.Interaction(
        hcp_id=hcp.id,
        topic=payload.topic,
        summary=payload.summary,
        sentiment=payload.sentiment,
        samples_given=payload.samples_given,
        channel=payload.channel,
    )
    db.add(interaction)
    db.commit()
    db.refresh(interaction)
    return interaction


@app.get("/interactions", response_model=list[schemas.InteractionOut])
def list_interactions(db: Session = Depends(get_db)):
    return db.query(models.Interaction).order_by(models.Interaction.created_at.desc()).all()


@app.get("/interactions/{interaction_id}", response_model=schemas.InteractionOut)
def get_interaction(interaction_id: uuid.UUID, db: Session = Depends(get_db)):
    interaction = db.query(models.Interaction).filter(models.Interaction.id == interaction_id).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    return interaction


@app.put("/interactions/{interaction_id}", response_model=schemas.InteractionOut)
def update_interaction(interaction_id: uuid.UUID, payload: schemas.InteractionUpdate, db: Session = Depends(get_db)):
    interaction = db.query(models.Interaction).filter(models.Interaction.id == interaction_id).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")

    for field, value in payload.dict(exclude_unset=True).items():
        setattr(interaction, field, value)

    db.commit()
    db.refresh(interaction)
    return interaction



# ---------- Follow-ups ----------
@app.get("/followups")
def list_followups(db: Session = Depends(get_db)):
    return db.query(models.Followup).all()


# ---------- Chat Mode -> LangGraph Agent ----------
@app.post("/agent/chat")
def agent_chat(payload: schemas.ChatMessage, db: Session = Depends(get_db)):
    result = run_agent(payload.message, db)
    return result

{"message": "Met Dr. Mehta today, discussed PainRelief tablets, he seemed neutral"}