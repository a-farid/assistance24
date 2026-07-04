from settings.standarization import TokenPayload
from database.models import Contract
import uuid
from fastapi import HTTPException
from database.models import Meeting
from schemas.contract_schemas import T_Contract
from schemas.meeting_schemas import T_Meeting
from database import db
from services.notification_svc import NotificationService
from fastapi import HTTPException, BackgroundTasks
from pydantic import ValidationError
import logging

notification_svc = NotificationService()
acces_denied = "Access denied, please contact the administrator"

class MeetingServices:
    """Service class for managing meetings."""

    async def create_meeting(self, body: T_Meeting, token:TokenPayload, background_tasks: BackgroundTasks) -> dict:
        """Create a new meeting while ensuring uniqueness and minimizing database calls."""
        body_dict = body.model_dump(exclude={"id"})
        print("token", token)

        # Fetch the contract in a single query and ensure the worker is assigned
        contract = await db.contract.filter_by_first(relationships=["worker", "client"], id=body_dict["contract_id"])
        worker = contract.worker
        client = contract.client

        # 2. ABAC Authorization Enforcement Layer
        if not worker or worker.id != token.user_id:
            raise HTTPException(
                status_code=403, 
                detail="Access Denied: You are not the assigned worker authorized for this contract context."
            )
        
        if not client:
            raise HTTPException(
                status_code=422, 
                detail="Contract Processing Error: A valid client must be assigned to this contract prior to scheduling."
            )
        

        # 3. Race-Condition Resilience Layer
        try:
            # Architectural Note: Rely primarily on a Database Unique Constraint (contract_id, date_meeting, time_start)
            # We wrap the creation inside a transactional try/except block to catch concurrency collisions gracefully.
            meeting = await db.meeting.create(**body_dict)
            
    # Check for existing meeting with the same contract_id, date, and time
            existing_meeting = await Meeting.filter_by_first(
                contract_id=body_dict["contract_id"],
                date_meeting=body_dict["date_meeting"],
                time_start=body_dict["time_start"],
            )

            if existing_meeting:
                raise HTTPException(status_code=400, detail="A meeting already exists for this contract at the same time.")
        except Exception as e:
            print(f"Unexpected database failure during meeting execution path: {str(e)}")
            raise HTTPException(status_code=500, detail="Internal persistence layer execution failure.")
        
        print("Meeting is not existing yet!!")
        # Create the new meeting
        meeting = await db.meeting.create(**body_dict)

        # 💡 4. Decoupled Notification Engine using BackgroundTasks
        # Do not await third-party services or SMTP networks inline; it slows down the client response loop.
        background_tasks.add_task(
            notification_svc.meeting_creation_to_client,
            client_id=client.id,
            worker_full_name=f"{worker.first_name} {worker.last_name}",
            date_meeting=body_dict["date_meeting"],
            time_start=body_dict["time_start"],
            meeting_id=meeting.id
        )
        
        # await notification_svc.meeting_creation_to_client(
        #     client_id=client.id,
        #     worker_full_name=f"{worker.first_name} {worker.last_name}",
        #     date_meeting=body_dict["date_meeting"],
        #     time_start=body_dict["time_start"],
        #     meeting_id=meeting.id
        # )

        return meeting.to_dict()
        

    async def get_all_meetings(self, pagination, status):
        """
        Get all meetings from the database.
        @ Params: pagination (dict)
        Returns: list[dict]
        """

        if status:
            return await db.meeting.filter_all(schema=T_Meeting, **pagination, status=status)
        else:
            return await db.meeting.filter_all(schema=T_Meeting, **pagination)

    async def get_my_meetings(self, token:TokenPayload, pagination):
        """
        Get all contracts from the database.
        @ Params: token (dict), pagination (dict)
        Returns: list[dict]
        """
        user_id = token.user_id
        role = token.role

        if role == "worker":
            my_contracts = await Contract.filter_all(schema=T_Contract, worker_id=user_id, **pagination)
        elif role == "client":
            my_contracts = await Contract.filter_all(schema=T_Contract, client_id=user_id, **pagination)
        else:
            raise HTTPException(status_code=403, detail=acces_denied)

        return my_contracts

    async def check_contract_participation(self, contract_id: str, token:TokenPayload) -> bool:
        """Check if the user is allowed to participate in the meeting."""
        contract = await db.contract.filter_by_id(contract_id, relationships=["client", "worker"])

        contract_data = T_Contract(**contract.to_dict())
        role = token.role
        user_id = token.user_id
        if role == "admin":
            return True
            # Will be discussed: raise HTTPException(status_code=403, detail="Admins are not allowed to participate on contract")
        elif role == "worker":
            if str(user_id) == str(contract_data.worker_id):
                return True
            else:
                raise HTTPException(status_code=403, detail=acces_denied)
        elif role == "client":
            if str(user_id) == str(contract.client_id):
                return True
            else:
                raise HTTPException(status_code=403, detail=acces_denied)
        else: raise HTTPException(status_code=403, detail=acces_denied)

    async def get_meeting(self, meeting_id: str, token:TokenPayload):
        """Check if the user is allowed to participate in the meeting."""
        meeting = await db.meeting.filter_by_id(meeting_id)
        if await self.check_contract_participation(meeting.contract_id, token):
            return T_Meeting(**meeting.to_dict())

    async def get_meetings_by_contract(self, contract_id: str, pagination):
        """Retrieve all meetings related to a specific contract."""
        return await db.meeting.filter_all(schema=T_Contract, contract_id=contract_id, **pagination)

    async def confirm_meeting(self, meeting_id: str, user) -> dict:
        """Confirm an existing meeting."""
        # meeting = await db.meeting.update(meeting_id, status="accepted")
        meeting = await db.meeting.filter_by_id(meeting_id)
        if not meeting: raise HTTPException(status_code=403, detail="Meeting not found")
        await self.check_contract_participation(meeting.contract_id, user)

        updated_meeting = await meeting.update(str(meeting.id), status="accepted")
        if not updated_meeting: raise HTTPException(status_code=403, detail="Meeting not found")
        meeting_data = updated_meeting.to_dict()
        # await notification_svc.meeting_accepted_to_worker(worker=contract["worker"],meeting=meeting_data)
        return meeting_data

    async def reject_meeting(self, meeting_id: str,user) -> dict:
        """Reject an existing meeting."""
        # meeting = await db.meeting.update(meeting_id, status="accepted")
        meeting = await db.meeting.filter_by_id(meeting_id)
        if not meeting: raise HTTPException(status_code=403, detail="Meeting not found")

        await self.check_contract_participation(meeting.contract_id, user)

        updated_meeting = await meeting.update(str(meeting.id), status="rejected")
        if not updated_meeting: raise HTTPException(status_code=403, detail="Meeting not found")

        meeting_data = updated_meeting.to_dict()
        # await notification_svc.meeting_rejected_to_worker(worker=contract["worker"],meeting=meeting_data)
        return meeting_data

    async def delete_meeting(self, meeting_id: uuid.UUID) -> bool:
        """Delete a meeting by ID."""
        meeting = await db.meeting.filter_by_id(str(meeting_id))
        if not meeting:
            raise HTTPException(status_code=404, detail="Meeting not found")
        await Meeting.delete(str(meeting_id))
        return True
