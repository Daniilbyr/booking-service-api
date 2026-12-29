from sqlalchemy import Boolean, Index, Integer, String, create_engine, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Booking(Base):
    __tablename__ = "bookings"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    resource: Mapped[str] = mapped_column(String(100))
    starts_at: Mapped[str] = mapped_column(String(40))
    customer_ref: Mapped[str] = mapped_column(String(100))
    active: Mapped[bool] = mapped_column(Boolean, default=True)

    # Cancelled bookings remain available as history while the slot can be reused.
    __table_args__ = (
        Index("uq_active_slot", "resource", "starts_at", unique=True,
              sqlite_where=text("active = 1"), postgresql_where=text("active = true")),
    )


def make_engine(url: str):
    options = {"connect_args": {"check_same_thread": False}} if url.startswith("sqlite") else {}
    return create_engine(url, **options)
