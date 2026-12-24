import json
import os
from pathlib import Path

from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel, Field, StrictInt

from booking_service import BookingError, BookingService

# Загружаем настройки комнат
config_path = Path(os.getenv("APP_CONFIG", "examples/config.json"))

with config_path.open("r", encoding="utf-8") as file:
    config = json.load(file)



service = BookingService(config["rooms"])
app = FastAPI()



class BookingRequest(BaseModel):
    id: str = Field(min_length=1, pattern=r"^[A-Za-z0-9_-]+$")
    room: str = Field(min_length=1)
    start: StrictInt
    end: StrictInt


@app.post("/bookings", status_code=201)
def create_booking(request: BookingRequest):
    try:
        return service.book(request.id, request.room, request.start, request.end)
    except BookingError as error:
        raise HTTPException(status_code=error.status_code, detail=error.code) from error


@app.delete("/bookings/{booking_id}", status_code=204)
def delete_booking(booking_id: str):
    try:
        service.cancel(booking_id)
        return Response(status_code=204)
    except BookingError as error:
        raise HTTPException(status_code=error.status_code, detail=error.code) from error


@app.get("/state")
def get_state():
    return service.get_state()
