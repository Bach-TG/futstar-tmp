from typing import Any

from pydantic import BaseModel


class ApiResponse(BaseModel):
    success: bool
    status_code: int
    message: str | None = None
    data: dict[str, Any] | None = None