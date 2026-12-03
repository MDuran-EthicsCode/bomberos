from datetime import date as dt_date

from sqlalchemy import Date, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Record(Base):
    __tablename__ = "employee"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    phone: Mapped[int] = mapped_column(Integer, nullable=False)
    birthdate: Mapped[dt_date] = mapped_column(Date, nullable=False)
