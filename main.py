from fastapi import FastAPI, HTTPException
from schemas import TicketCreate, TicketRead, TicketStatusUpdate
from database import Base, engine 
import models
from sqlalchemy.orm import Session
from sqlalchemy import select
from typing import Literal
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/", include_in_schema=False)
def index():
    return FileResponse("static/index.html")

@app.get("/health")
def health_check():
    return {"status": "ok"}       

@app.post("/tickets", status_code=201, response_model=TicketRead)
def create_ticket(ticket: TicketCreate):
    new_ticket = models.Ticket(
        title=ticket.title,
        description=ticket.description
    )  
    with Session(engine) as session:
        session.add(new_ticket)
        session.commit()
        session.refresh(new_ticket)
        return new_ticket
  
@app.get("/tickets/{ticket_id}", response_model=TicketRead)
def get_ticket(ticket_id: int):
    with Session(engine) as session:
        ticket = session.get(models.Ticket, ticket_id)
        if ticket is None:
            raise HTTPException(status_code=404, detail="Ticket not found")
        return ticket

@app.get("/tickets", response_model=list[TicketRead])
def get_tickets(status: Literal["new", "in_progress", "done"] | None = None, search: str | None = None):
    with Session(engine) as session:
        query = select(models.Ticket).order_by(models.Ticket.id)
        if status is not None:
            query = query.where(models.Ticket.status == status)
        if search:
            query = query.where(models.Ticket.title.contains(search, autoescape=True))
        tickets = session.execute(query).scalars().all()
        return tickets

@app.patch("/tickets/{ticket_id}/status", response_model=TicketRead)
def update_ticket_status(ticket_id: int, data: TicketStatusUpdate):
    with Session(engine) as session:
        ticket = session.get(models.Ticket, ticket_id)
        if ticket is None:
            raise HTTPException(status_code=404, detail="Ticket not found")
        ticket.status = data.status
        session.commit()
        session.refresh(ticket)
        return ticket