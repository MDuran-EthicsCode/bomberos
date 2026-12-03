from datetime import date as dt_date
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

NameText = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=255),
]

# PostgreSQL INTEGER is a signed 32-bit value.
PhoneInt = Annotated[int, Field(ge=-2147483648, le=2147483647)]


class RecordBase(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: NameText
    phone: PhoneInt
    birthdate: dt_date


class RecordCreate(RecordBase):
    pass


class RecordUpdate(RecordBase):
    """Full replacement: all required fields must be supplied."""


class RecordRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    phone: int
    birthdate: dt_date
