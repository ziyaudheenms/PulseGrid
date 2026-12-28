from pydantic import BaseModel, ConfigDict, Field


class Scope(BaseModel):
    name: str = Field(min_length=1)
    main_color: str = "#6366f1"
    icon_name: str = "Globe"

    model_config = ConfigDict(extra="ignore")


class ScopeCreate(BaseModel):
    scopes: list[Scope | str] | str
