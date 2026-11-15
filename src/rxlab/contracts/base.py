"""Bütün sözleşme modellerinin ortak tabanı."""

from pydantic import BaseModel, ConfigDict


class Contract(BaseModel):
    """Bilinmeyen alanı reddeder (şemada additionalProperties: false) ve değiştirilemez."""

    model_config = ConfigDict(extra="forbid", frozen=True)
