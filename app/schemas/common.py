from typing import Any
from pydantic import BaseModel


class PaginatedResponse(BaseModel):
    total_records: int
    current_page: int
    limit: int
    data: list[Any]