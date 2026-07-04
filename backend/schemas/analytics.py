from typing import Generic, List, Optional, TypeVar
from pydantic import BaseModel

# 1. Declare the generic TypeVar placeholder
T = TypeVar("T")

# 2. Replicate the flat API contract structure
class ApiResponseAll(BaseModel, Generic[T]):
    success: bool
    items: Optional[List[T]] = None  # Maps directly to T[] | null
    current_page: Optional[int] = None
    total_pages: Optional[int] = None
    total_records: Optional[int] = None
    limit: Optional[int] = None
    message: Optional[str] = "All items fetched succesfully"

class UserAnalyticsResponse(BaseModel):
    total_users: int
    active_users: int
    disabled_users: int
    admins_count: int
    workers_count: int
    clients_count: int
