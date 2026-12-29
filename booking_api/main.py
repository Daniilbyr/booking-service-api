from contextlib import asynccontextmanager
from datetime import datetime, timezone
import os

from fastapi import FastAPI, HTTPException
from pydantic import AwareDatetime, BaseModel, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .models import Base, Booking, make_engine


class BookingCreate(BaseModel):
    resource: str = Field(min_length=1, max_length=100)
    starts_at: AwareDatetime
    customer_ref: str = Field(min_length=1, max_length=100)


class BookingView(BaseModel):
    id: int
    resource: str
    starts_at: str
    customer_ref: str
    active: bool
    model_config = {"from_attributes": True}


def create_app(database_url: str | None = None) -> FastAPI:
    engine = make_engine(database_url or os.getenv("DATABASE_URL", "sqlite:///./bookings.db"))

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        Base.metadata.create_all(engine)
        yield
        engine.dispose()

    app = FastAPI(title="Booking Service API", version="0.1.0", lifespan=lifespan)

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.post("/bookings", response_model=BookingView, status_code=201)
    def create_booking(data: BookingCreate):
        starts_at = data.starts_at.astimezone(timezone.utc).isoformat()
        with Session(engine) as session:
            booking = Booking(resource=data.resource, starts_at=starts_at,
                              customer_ref=data.customer_ref, active=True)
            session.add(booking)
            try:
                session.commit()
            except IntegrityError:
                session.rollback()
                raise HTTPException(status_code=409, detail="Slot already booked")
            session.refresh(booking)
            return BookingView.model_validate(booking)

    @app.get("/bookings", response_model=list[BookingView])
    def list_bookings(resource: str | None = None):
        with Session(engine) as session:
            query = select(Booking).order_by(Booking.starts_at, Booking.id)
            if resource is not None:
                query = query.where(Booking.resource == resource)
            return [BookingView.model_validate(row) for row in session.scalars(query)]

    @app.post("/bookings/{booking_id}/cancel", response_model=BookingView)
    def cancel_booking(booking_id: int):
        with Session(engine) as session:
            booking = session.get(Booking, booking_id)
            if booking is None:
                raise HTTPException(status_code=404, detail="Booking not found")
            booking.active = False
            session.commit()
            session.refresh(booking)
            return BookingView.model_validate(booking)

    return app


app = create_app()
