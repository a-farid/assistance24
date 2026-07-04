# pyrefly: ignore [missing-import]
from fastapi import HTTPException
from settings.standarization import TokenPayload
from schemas.contract_schemas import T_Contract, T_ContractUpdate
from schemas.user_schemas import T_Profile, T_User
from database import db
from services.jwt_svc import JWTService

jwt_s = JWTService()

acces_denied = "Access denied, please contact the administrator"


async def get_worker_and_client(contract) -> dict:
    """
    Fetch and return the client and worker User objects as T_Profile dicts.
    contract.client and contract.worker are now User instances directly.
    """
    contract_data = contract.to_dict()

    if contract.client:
        contract_data["client"] = T_Profile(**contract.client.to_dict())
    if contract.worker:
        contract_data["worker"] = T_Profile(**contract.worker.to_dict())
    return contract_data


class ContractServices:
    def __init__(self):
        pass

    async def create_contract(self, contract: T_Contract) -> T_Contract:
        """
        Create a new contract.
        @ Params: contract (T_Contract)
        Returns: T_Contract
        """
        contract_data = contract.model_dump(exclude={"id"})

        client = await db.user.filter_by_id(contract_data["client_id"])
        if not client.role == "client":
            raise HTTPException(status_code=403, detail=f"User ({client.username}) is not Client")
        worker = await db.user.filter_by_id(contract_data["worker_id"])
        if not worker.role == "worker":
            raise HTTPException(status_code=403, detail=f"User ({worker.username}) is not Worker")

        return await db.contract.create(**contract_data, unique_fields=["num_contract"])

    async def get_all_contracts(self, pagination):
        """
        Get all contracts from the database.
        @ Params: pagination (dict)
        Returns: list[T_Contract]
        """
        return await db.contract.get_all(schema=T_Contract, **pagination)

    async def get_contract(self, contract_id: str, token: TokenPayload):
        """
        Get a contract by ID, enforcing role-based access via user_id .
        @ Params: contract_id (str), token (dict)
        Returns: T_Contract
        """
        contract = await db.contract.filter_by_id(contract_id, relationships=["client", "worker"])
        contract_full_data = await get_worker_and_client(contract)

        user_id = token.user_id
        role = token.role

        if role == "admin":
            pass
        elif role == "worker":
            if str(user_id) != str(contract.worker_id):
                raise HTTPException(status_code=403, detail=acces_denied)
        elif role == "client":
            if str(user_id) != str(contract.client_id):
                raise HTTPException(status_code=403, detail=acces_denied)
        else:
            raise HTTPException(status_code=403, detail=acces_denied)

        return contract_full_data

    async def get_my_contracts(self, token: TokenPayload, pagination):
        """
        Retrieve contracts for the authenticated user using user_id directly.
        @ Params: token (dict), pagination (dict)
        Returns: list[dict]
        """
        print("user token", token)
        print("pagination", pagination)
        user_id = token.user_id
        role = token.role

        if role == "worker":
            return await db.contract.filter_all(schema=T_Contract, worker_id=user_id, **pagination)
        elif role == "client":
            return await db.contract.filter_all(schema=T_Contract, client_id=user_id, **pagination)
        else:
            raise HTTPException(status_code=403, detail=acces_denied)

    async def delete_contract(self, contract_id: str):
        """
        Delete a contract by ID.
        @ Params: contract_id (str)
        Returns: dict
        """
        print("contract_id", contract_id)
        return await db.contract.delete(contract_id)

    async def update_contract(self, contract_id: str, body: T_ContractUpdate) -> T_Contract:
        """
        Update a contract.
        @ Params: contract_id (str), body (T_ContractUpdate)
        ? Returns: dict
        """
        update_data = body.model_dump(exclude_unset=True)
        updated_contract = await db.contract.update(contract_id, relationships=["client", "worker"], **update_data)
        contract_data = await get_worker_and_client(updated_contract)
        return T_Contract(**contract_data)

    async def det_worker_from_contract(self, contract_id: str) -> T_Contract:
        """
        Detatch a worker from a contract.
        @param contract_id (str)
        ? Returns: dict
        """
        updated_contract = await db.contract.update(contract_id, worker_id=None)
        contract_data = updated_contract.to_dict()
        return T_Contract(**contract_data)

    async def det_client_from_contract(self, contract_id: str) -> T_Contract:
        """
        Detatch a client from a contract.
        @ Params: contract_id (str)
        Returns: dict
        """
        updated_contract = await db.contract.update(contract_id, client_id=None)
        contract_data = updated_contract.to_dict()
        return T_Contract(**contract_data)

    async def att_worker_to_contract(self, contract_id: str, worker_id: str) -> T_Contract:
        """
        Assign a worker (user_id) to a contract.
        @ Params: contract_id (str), worker_id (str)
        Returns: T_Contract
        """
        await db.contract.filter_by_id(contract_id)
        updated_contract = await db.contract.update(contract_id, worker_id=worker_id)
        return T_Contract(**updated_contract.to_dict())

    async def att_client_to_contract(self, contract_id: str, client_id: str) -> T_Contract:
        """Assign a client (user_id) to a contract."""
        await db.contract.filter_by_id(contract_id)
        updated_contract = await db.contract.update(contract_id, client_id=client_id)
        return T_Contract(**updated_contract.to_dict())
