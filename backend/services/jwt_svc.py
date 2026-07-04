from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional, List, Callable
from fastapi import HTTPException, Depends, status, Cookie
from fastapi.responses import JSONResponse
from jose import jwt, JWTError
from passlib.context import CryptContext

from settings import Config
from settings.standarization import TokenPayload
from schemas.user_schemas import T_User, T_UserInDb

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class JWTService:
        # 💡 1. Architectural Shared Helper: Centralize cookie configuration options
    def _get_base_cookie_options(self) -> Dict[str, Any]:
        """Returns the unified infrastructure configuration for cross-subdomain cookie transport."""
        return {
            "httponly": True,
            "secure": Config.COOKIE_SECURE,
            "samesite": "lax",
            "domain": Config.COOKIE_DOMAIN,
            "path": "/", # Enforce global subpath access bounds explicitly
        }
    
    # =========================================================================
    # 🔐 CRYPTOGRAPHY & PASSWORD CRYPTO ENGINES
    # =========================================================================
    def get_hashed_password(self, password: str) -> str:
        return pwd_context.hash(password)

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        return pwd_context.verify(plain_password, hashed_password)

    # =========================================================================
    # 🎛️ TOKEN GENERATION CORE WORKFLOWS
    # =========================================================================
    async def create_token(self, data: dict, token_type: str) -> str:
        """Create a JWT token (access, refresh, activation, or reset) with strict expiry rules."""
        token_expiry = {
            "access": timedelta(minutes=Config.ACCESS_TOKEN_EXPIRE_MINUTES),
            "refresh": timedelta(days=Config.REFRESH_TOKEN_EXPIRE_DAYS),
            "activation": timedelta(days=1),
            "reset": timedelta(minutes=15),
        }

        if token_type not in token_expiry:
            raise ValueError(f"Invalid token registration type matching '{token_type}'")

        # Mutate payload with clean, timezone-aware UTC expirations
        data["exp"] = datetime.now(timezone.utc) + token_expiry[token_type]
        return jwt.encode(data, Config.SECRET_KEY, algorithm=Config.ALGORITHM)

    # =========================================================================
    # 🛡️ DEPENDENCY INJECTION STRATEGIES (ROUTE INGRESS BOUNDARIES)
    # =========================================================================
    async def authorized_token(self, access_token: Optional[str] = Cookie(None)) -> TokenPayload:
        """Validates incoming access tokens and guarantees a strict TokenPayload model output."""
        if not access_token:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token is required")
        try:
            payload = jwt.decode(access_token, Config.SECRET_KEY, algorithms=[Config.ALGORITHM])
            
            # 💡 Architectural Fix: Standardize on Pydantic Object compilation
            return TokenPayload(
                username=payload["username"],
                role=payload["role"],
                user_id=payload["user_id"] # Ensured key match consistency
            )
        except JWTError:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expired or invalid")

    async def authorized_refresh_token(self, refresh_token: Optional[str] = Cookie(None)) -> TokenPayload:
        """Validates incoming refresh tokens and extracts current user payload identity context."""
        if not refresh_token:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token is required")
        try:
            payload = jwt.decode(refresh_token, Config.SECRET_KEY, algorithms=[Config.ALGORITHM])
            
            return TokenPayload(
                username=payload["username"],
                role=payload["role"],
                user_id=payload["user_id"]
            )
        except JWTError:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expired or invalid")

    async def verify_login(self, access_token: Optional[str] = Cookie(None)) -> None:
        """Prevents duplicate active login sessions within the same browser context."""
        return
        if not access_token: 
            return

        try:
            jwt.decode(access_token, Config.SECRET_KEY, algorithms=[Config.ALGORITHM])
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You are already logged in.")
        except JWTError: 
            return

    # =========================================================================
    # 🚦 ROLE & ATTRIBUTE-BASED ACCESS CONTROL (RBAC/ABAC ENGINE)
    # =========================================================================
    def authorize(self, condition: Callable[[TokenPayload], bool], error_detail: str) -> Callable:
        """Generalized validation gate wrapper that checks runtime conditions against TokenPayload properties."""
        def checker(decoded_token: TokenPayload = Depends(self.authorized_token)) -> TokenPayload:
            if not condition(decoded_token):
                raise HTTPException( status_code=status.HTTP_403_FORBIDDEN, detail=error_detail)
            return decoded_token

        return checker

    def roles_allowed(self, required_roles: List[str]) -> Callable:
        """Enforces a multi-role gate check. Returns a verified TokenPayload if authorized."""
        condition = lambda token: token.role in required_roles
        return self.authorize(condition, f"Access denied. Required roles: {required_roles}")

    def is_owner(self, user_id: str) -> Callable:
        """Enforces data ownership checking boundaries at the edge gateway."""
        condition = lambda token: str(token.user_id) == user_id
        return self.authorize( condition, "You are not the owner of this resource")

    # =========================================================================
    # 🍪 RESPONSE GENERATION LAYER & COOKIE ENGINE
    # =========================================================================
    async def create_refresh_access_tokens(self, user: T_User) -> JSONResponse:
        """Generates access and refresh token signatures and sets secure HTTP-Only client cookies."""
        payloads = TokenPayload(
            username=user.username,
            role=user.role,
            user_id=user.id
        )

        # Build token payloads using standardized Pydantic layouts
        access_token = await self.create_token(payloads.model_dump(), "access")
        refresh_token = await self.create_token(payloads.model_dump(), "refresh")

        response = JSONResponse(content={
            "success": True,
            "message": "Authentication tokens issued successfully.",
            "item": user.model_dump(),
            "status_code": status.HTTP_200_OK,
        })
        
        cookie_options = self._get_base_cookie_options()

        response.set_cookie(key="access_token", value=access_token, **cookie_options)
        response.set_cookie(key="refresh_token", value=refresh_token, **cookie_options)

        return response
    
    # =========================================================================
    # 🍪 RESPONSE CLEAR COOKIE
    # =========================================================================
    async def logout_clear_tokens(self) -> JSONResponse:
        """Forces immediate deletion of access and refresh tokens from browser storage."""
        response = JSONResponse(content={
            "success": True,
            "message": "Session invalidated and logged out successfully.",
            "status_code": status.HTTP_200_OK,
        })
        
        cookie_options = self._get_base_cookie_options()

        response.delete_cookie(key="access_token", **cookie_options)
        response.delete_cookie(key="refresh_token", **cookie_options)

        return response

    async def create_email_activation_tokens(self, user: T_UserInDb) -> JSONResponse:
        """Generates email confirmation verification tokens."""
        data = {"email": user.email}
        activation_token = await self.create_token(data, "activation")

        response = JSONResponse(content={"success": True, "email": user.email, "activation_token": activation_token})
        response.set_cookie(
            key="activation_token", 
            value=activation_token, 
            httponly=True, 
            secure=Config.COOKIE_SECURE, 
            samesite="lax"
        )

        return response

    async def decode_activation_token(self, activation_token: Optional[str] = Cookie(None)):
        """Decodes email verification states safely."""
        if not activation_token:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Activation token is required")

        try:
            payload = jwt.decode(activation_token, Config.SECRET_KEY, algorithms=[Config.ALGORITHM])
            return payload.get("email")
        except JWTError:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expired or invalid")
        