# pyrefly: ignore [missing-import]
from fastapi import APIRouter, Body, Depends as Ds, Path
from schemas.analytics import ApiResponseAll
from schemas.contract_schemas import T_Contract, T_ContractUpdate
from services import JWTService, ContractServices
from settings.standarization import json_response_one, pagination_params


router = APIRouter()
jwt_s = JWTService()
contract_service = ContractServices()


@router.post("/create", description="Create a new contract [admin]")
async def create_new_contract(body: T_Contract = Body(...), _=Ds(jwt_s.roles_allowed(["admin"]))):
    new_contract = await contract_service.create_contract(body)
    return json_response_one(item=new_contract, message="Contract created succesfully", status_code=201)

@router.get("/me", response_model=ApiResponseAll[T_Contract], description="Get the current user's contracts [client | worker]")
async def get_my_contracts(pagination: dict = Ds(pagination_params),token =Ds(jwt_s.roles_allowed(["worker", "client"]))):
    return await contract_service.get_my_contracts(token, pagination)

@router.get("/all", response_model=ApiResponseAll[T_Contract], description="Get all contracts [admin]")
async def get_all_contracts(pagination: dict = Ds(pagination_params), _: dict =Ds(jwt_s.roles_allowed(["admin"]))):
    return await contract_service.get_all_contracts(pagination)

@router.get("/{contract_id}", description="Get a contract by id")
async def get_contracts(contract_id: str = Path(...),token=Ds(jwt_s.authorized_token)):
    contract = await contract_service.get_contract(contract_id, token)
    return json_response_one(item=contract)

@router.put("/{contract_id}/worker/{worker_id}", description="Assigne a worker to a contract [admin]")
async def assign_worker_to_contract(contract_id: str = Path(...), worker_id: str = Path(...), _=Ds(jwt_s.roles_allowed(["admin"]))):
    contract = await contract_service.att_worker_to_contract(contract_id, worker_id)
    return json_response_one(item=contract, message="Worker assigned to contract successfully")

@router.put("/{contract_id}/client/{client_id}", description="Assigne a client to a contract [admin]")
async def assign_client_to_contract(contract_id: str = Path(...), client_id: str = Path(...), _=Ds(jwt_s.roles_allowed(["admin"]))):
    contract = await contract_service.att_client_to_contract(contract_id, client_id)
    return json_response_one(item=contract, message="Client assigned to contract successfully")

@router.put("/{contract_id}/worker", description="Remove worker from contract [admin]")
async def detach_worker_from_contract(contract_id: str = Path(...), _=Ds(jwt_s.roles_allowed(["admin"]))):
    contract = await contract_service.det_worker_from_contract(contract_id)
    return json_response_one(item=contract, status_code=201, message="Worker detached successfully")

@router.put("/{contract_id}/client", description="Remove client from contract [admin]")
async def detach_client_from_contract(contract_id: str = Path(...), _=Ds(jwt_s.roles_allowed(["admin"]))):
    print("Deleting_contract")
    await contract_service.delete_contract(contract_id)

@router.put("/{contract_id}", description="Update a contract [admin]")
async def update_contract(contract_id: str = Path(...), body: T_ContractUpdate = Body(...), _=Ds(jwt_s.roles_allowed(["admin"]))):
    contract = await contract_service.update_contract(contract_id, body)
    return json_response_one(item=contract, status_code=201, message="Contract updated successfully")

@router.delete("/{contract_id}", description="Delete a contract [admin]")
async def delete_contract(contract_id: str = Path(...), _=Ds(jwt_s.roles_allowed(["admin"]))):
    return json_response_one(status_code=204)
    contract = await contract_service.det_client_from_contract(contract_id)
    return json_response_one(item=contract, status_code=201, message="Client detached successfully")
