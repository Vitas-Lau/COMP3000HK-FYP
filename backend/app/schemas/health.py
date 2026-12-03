"""Pydantic schemas for system endpoints."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict


class HealthResponse(BaseModel):
    """Static health payload.

    Deliberately contains no build paths, environment variables, hostnames or
    dependency versions beyond the public application version.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    status: Literal["ok"] = "ok"
    service: str
    version: str
    environment: Literal["development", "test", "production"] = "development"
