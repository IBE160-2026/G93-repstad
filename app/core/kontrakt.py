"""API-kontrakt og delte dataformer (AD-20). Utvides i senere stories."""

from typing import Literal

from pydantic import BaseModel, ConfigDict

Modus = Literal["vanlig", "demo"]


class Grenser(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    cv_min: int
    annonse_min: int
    maks: int


class Status(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    modus: Modus
    grenser: Grenser
