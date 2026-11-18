from fastapi import FastAPI
from schemas import TicketCreate

app = FastAPI()

@app.get("/health")
async def health_check():
    return {"status": "ok"}       

@app.post("/tickets", status_code=201)
async def create_ticket(ticket: TicketCreate):  
    return {"message": "Ticket created successfully", "ticket": ticket}