from fastapi import APIRouter, Body, Depends as Ds, Path # pyrefly: ignore [missing-import]
from schemas.user_schemas import T_Email, T_Profile, T_User, T_UserInDb, T_Username
from services.user_svc import UserServices
from services.jwt_svc import JWTService
from settings.standarization import ApiResponseAll, ApiResponseOne, TokenPayload, json_response_one

router = APIRouter()
user_service = UserServices()
jwt_s = JWTService()


@router.post("/create", status_code=201, response_model=ApiResponseOne[T_User],  description="Create a new user [admin]")
async def create_new_user(body: T_UserInDb = Body(...), _=Ds(jwt_s.roles_allowed(["admin"]))):
    print('body', body)
    new_user = await user_service.create_user(body)
    return json_response_one(item=new_user, message="User created succesfully")

@router.get("/all", status_code=200, response_model=ApiResponseAll[T_User], description="Get all users [admin]")
async def get_users(page: int = 1, limit: int = 5, role: str = "", dt=Ds(jwt_s.roles_allowed(["admin", "client", "worker"]))):
    print('dt', dt)
    return await user_service.get_all_users(page=page, limit=limit, role=role)

@router.get("/workers/all", status_code=200, response_model=ApiResponseAll[T_User], description="Get all workers [admin]")
async def get_all_workers(page: int = 1, limit: int = 5, _=Ds(jwt_s.roles_allowed(["admin"]))):
    return await user_service.get_all_users(page=page, limit=limit, role='worker')

@router.get("/clients/all", status_code=200, response_model=ApiResponseAll[T_User], description="Get all clients [admin]")
async def get_all_clients(page: int = 1, limit: int = 5, _=Ds(jwt_s.roles_allowed(["admin"]))):
    return await user_service.get_all_users(page=page, limit=limit, role='client')

@router.get("/{user_id}", status_code=200, response_model=ApiResponseOne[T_User], description="Get user by ID [admin]")
async def get_user_by_id(user_id: str = Path(...), _=Ds(jwt_s.roles_allowed(["admin"]))):
    user = await user_service.get_user(user_id)
    return json_response_one(item=user, message="User retrieved succesfully")

@router.put("/me/email", status_code=201, description="Update the connected user email [owner]")
async def update_connected_user_email(body: T_Email = Body(...), token: TokenPayload = Ds(jwt_s.authorized_token)):
    updated_user = await user_service.update_connected_email(token.user_id, body.email)
    return json_response_one(item=updated_user, message="Email updated succesfully")

@router.put("/me/username", status_code=201, response_model=ApiResponseOne[T_User], description="Update the connected username [owner]")
async def update_connected_user_username(body: T_Username = Body(...), current_user=Ds(user_service.get_user_from_token)):
    updated_user = await user_service.update_connected_username(current_user.id, body.username)
    return json_response_one(item=updated_user, message="Username updated succesfully")

@router.put("/me", status_code=201, response_model=ApiResponseOne[T_User], description="Update the connected user [owner]")
async def update_connected_user(body: T_Profile = Body(...), current_user=Ds(user_service.get_user_from_token)):
    updated_user = await user_service.update_connected_user(current_user.id, body)
    return json_response_one(item=updated_user, message="Connected user updated succesfully")

@router.put("/{user_id}", status_code=201, response_model=ApiResponseOne[T_User], description="Update a user [admin]")
async def update_user(user_id: str = Path(...), body: T_Profile = Body(...), _: dict = Ds(jwt_s.roles_allowed(["admin"]))):
    updated_user = await user_service.update_user(user_id, body)
    return json_response_one(item=updated_user, message="User updated succesfully")

@router.put("/{user_id}/toggle_status", status_code=201, response_model=ApiResponseOne[T_User], description="Toggle user status [admin]")
async def disable_user(user_id: str = Path(...), _: dict = Ds(jwt_s.roles_allowed(["admin"]))):
    updated_user = await user_service.toggle_user_status(user_id)
    return json_response_one(item=updated_user, message="User status updated succesfully")

@router.put("/{user_id}/enable", status_code=201, response_model=ApiResponseOne[T_User],description="Enable a disabled user [admin]")
async def enable_user(user_id: str = Path(...), _: dict = Ds(jwt_s.roles_allowed(["admin"]))):
    updated_user = await user_service.enable_user(user_id)
    return json_response_one(item=updated_user, message="User enabled succesfully")

@router.delete("/{user_id}", description="Delete a user [admin]")
async def delete_user(user_id: str = Path(...), _: dict = Ds(jwt_s.roles_allowed(["admin"]))):
    await user_service.delete_user(user_id)
    return json_response_one(status_code=200, message="User deleted succesfully")
