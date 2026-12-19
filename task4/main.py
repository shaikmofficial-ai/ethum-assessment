from fastapi import FastAPI,Response,HTTPException
from pydantic import BaseModel, Field
from database import init_db, insert_event, get_event, get_stats
import threading
from contextlib import asynccontextmanager
from worker import run_worker


@asynccontextmanager
async def lifespan(app):

    init_db()

    stop_event = threading.Event()

    thread = threading.Thread(
        target=run_worker,
        args=(stop_event,),
        daemon=True
    )

    thread.start()

    try:
        yield
    finally:
        stop_event.set()
        thread.join()


app = FastAPI(lifespan=lifespan)


class Event(BaseModel):
    id : str = Field(min_length = 1)
    type:str = Field(min_length = 1)
    payload : dict



@app.get("/")
def home():
    return{"message" : "webhook ingestaton service is running"}


@app.post("/events", status_code = 202)
def create_event(event : Event, response :Response):
    inserted = insert_event(
        event.id,
        event.type,
        event.payload
    )

    if not inserted:
        response.status_code = 200

        return{
            "id" : event.id,
            "duplicate" : True
        }

    return{
        "id":event.id,
        "status":"pending",
        "duplicate": False
    }

@app.get("/events/{event_id}")
def read_event(event_id : str):
    event = get_event(event_id)

    if event is None:
        raise HTTPException(
            status_code = 404,
            detail = "Event not found"
        )
    return event

@app.get("/stats")
def read_stats():
    return get_stats()