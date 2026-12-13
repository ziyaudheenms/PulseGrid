from datetime import datetime

from enum import Enum
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class SourceScope(str, Enum):
    TECHNICAL = 'Technical'
    SPORTS = 'Sports'
    GAMING = 'Gaming'
    CINEMA = 'Cinema'

class SourceModel(BaseModel):
    id: Optional[str] = Field(default=None, alias="_id")
    source_name: str = Field(...)
    source_type: str = Field(...) #can include 'International' or 'National'
    nationality: str | None = Field(None) #will be considered if the type is 'National'
    source_url: HttpUrl = Field(...)
    source_scope: SourceScope
    created_at: datetime = Field(...)
    updated_at: datetime = Field(...)
    model_config = ConfigDict(populate_by_name=True, arbitrary_types_allowed=True)
