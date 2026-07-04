from typing import Generic, List, Type, TypeVar, Optional
from pydantic import BaseModel # pyrefly: ignore [missing-import]
from fastapi.responses import JSONResponse # pyrefly: ignore [missing-import]
from datetime import datetime, date
from uuid import UUID
from fastapi.encoders import jsonable_encoder # pyrefly: ignore [missing-import]
from typing import Any, Dict
from fastapi import Query

from schemas.user_schemas import T_User # pyrefly: ignore [missing-import]

# 1. Define the generic TypeVar to represent your dataset payload
T = TypeVar("T")

class ApiResponseAll(BaseModel, Generic[T]):
    success: Optional[bool] = True
    items: Optional[List[T]] = None  # Crucial: Must be List[T] to accept the database array
    status_code: int = 200
    message: Optional[str] = None
    current_page: Optional[int] = 0
    total_pages: Optional[int] = 0
    total_records: Optional[int] = 0
    limit: Optional[int] = 0

class TokenPayload(BaseModel):
    username: str
    role: str
    user_id: str

    @classmethod
    async def create_refresh_access_tokens(cls, user: T_User) -> "TokenPayload":
        """
        Create new access and refresh tokens directly typed using keyword arguments.
        """
        # Instantiate the model directly without dictionary parsing
        resp = cls(
            username=str(user.username),
            role=str(user.role),
            user_id=str(user.id)
        )
        
        return resp
    
class ApiResponseOne(BaseModel, Generic[T]):
    success: bool
    item: Optional[T] = None
    status_code: int = 200
    message: Optional[str] = None
class ApiEmailResponse(BaseModel):
    success: bool
    email: str
    activation_token: str


def serialize_data(data):
    """Recursively apply custom serialization to handle special types."""
    if isinstance(data, (datetime, date)):
        return data.strftime("%Y-%m-%d")
    if isinstance(data, UUID):
        return str(data)
    if isinstance(data, dict):
        return {key: serialize_data(value) for key, value in data.items()}
    if isinstance(data, list):
        return [serialize_data(item) for item in data]
    return data

async def format_paginated_response(result: Dict[str, Any], model: Type[BaseModel]):
    """Formats paginated response, converting the given data into a Pydantic model list."""
    items = result.get("items", [])

    formatted_items = []
    for item in items:
        item_dict = item.to_dict()
        formatted_items.append(model.model_validate(item_dict))

    return {
        "items": formatted_items,
        "total_records": result.get("total_records"),
        "total_pages": result.get("total_pages"),
        "current_page": result.get("current_page"),
        "limit": result.get("limit"),
    }

def pagination_params(page: int = Query(1, ge=1), limit: int = Query(10, ge=1, le=100)):
    """Dependency to handle pagination parameters for all routes."""
    return {"page": page, "limit": limit}

def json_response_one(item=None, status_code=200, message="Item retrieved succesfully"):
    """
    Standardized JSON response.

    Args:
        data (optional): The response data (can be a list, dict, or any serializable type).
        status_code (int): HTTP status code for the response.
        message (str, optional): A short description of the response.

    Returns:
        JSONResponse: A FastAPI JSON response with a consistent structure.
    """

    serialized_data = serialize_data(item)

    response_content = {"success": True, "message": message}

    if item is not None:
        response_content["item"] = jsonable_encoder(serialized_data)
    if status_code is not None:
        response_content["status_code"] = status_code # type: ignore

    return JSONResponse(content=response_content, status_code=status_code)
