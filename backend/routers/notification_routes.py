
# pyrefly: ignore [missing-import]
from fastapi import APIRouter, Depends as Ds, HTTPException, Path
from services.jwt_svc import JWTService
from settings.standarization import json_response_one, pagination_params
from database import db


router = APIRouter()
jwt_s = JWTService()


@router.get("/unread")
async def get_unread_notifications(pagination = Ds(pagination_params),payload= Ds(jwt_s.authorized_token)):
    """Get all unread notifications for a user"""
    # Get unread notifications
    return await db.notification.filter_all(receiver_id=payload.get("user_id"), read=False, **pagination)

@router.put("/{notification_id}/read")
async def mark_notification_as_read(notification_id: str = Path(...), payload=Ds(jwt_s.authorized_token)):
    """Mark a notification as read"""
    # Find the notification
    notification = await db.notification.filter_by_id(notification_id)

    if notification.receiver_id != payload.get("user_id"):
        raise HTTPException(status_code=400, detail="You are not the receiver of this notification")

    return db.notification.update(notification_id, read=True)

@router.delete("/{notification_id}")
async def delete_notification(notification_id: str = Path(...), payload=Ds(jwt_s.authorized_token)):
    """Delete a notification"""
    # Find the notification
    notification = await db.notification.filter_by_id(notification_id)

    if notification.receiver_id != payload.get("user_id"):
        raise HTTPException(status_code=400, detail="You are not the receiver of this notification")

    await db.notification.delete(notification_id)

    return json_response_one(message="Notification deleted", status_code=201)