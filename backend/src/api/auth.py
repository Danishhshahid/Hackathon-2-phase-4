"""Authentication API routes for the MCP Server and Task Tools."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel.ext.asyncio.session import AsyncSession
from typing import Dict, Any, Optional
from pydantic import BaseModel

from ..models.user import User, UserCreate, UserResponse
from ..services.auth_service import AuthService
from ..database import get_session
from .deps import get_current_user
from ..config import config


router = APIRouter()
auth_service = AuthService()

class LoginRequest(BaseModel):
    email: str
    password: str


class AuthResponse(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse


@router.post("/register", response_model=AuthResponse, summary="Register a new user")
async def register_user(
    user_data: UserCreate,
    session: AsyncSession = Depends(get_session)
) -> AuthResponse:
    """Register a new user with the system.

    Args:
        user_data: User registration information (email, password)
        session: Database session for user creation

    Returns:
        UserResponse: Created user information

    Raises:
        HTTPException: If user already exists or registration fails
    """
    try:
        # Check if user already exists
        existing_user = await auth_service.get_user_by_email(session, user_data.email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User with this email already exists"
            )

        # Create new user
        user = await auth_service.create_user(session, user_data)
        access_token = await auth_service.create_access_token(user.id)
        return AuthResponse(
            access_token=access_token,
            token_type="bearer",
            user=UserResponse(
                id=user.id,
                name=user.name,
                email=user.email,
                is_active=user.is_active,
                created_at=user.created_at,
                updated_at=user.updated_at
            )
        )
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Registration failed: {str(e)}"
        )


@router.post("/login", response_model=AuthResponse, summary="Authenticate user and return access token")
async def login_user(
    credentials: LoginRequest,
    session: AsyncSession = Depends(get_session)
) -> AuthResponse:
    """Authenticate user and return access token.

    Args:
        credentials: Dictionary containing email and password
        session: Database session for user lookup

    Returns:
        Dict containing access token and token type
    """
    email = credentials.email
    password = credentials.password

    if not email or not password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email and password are required"
        )

    try:
        # Authenticate user
        user = await auth_service.authenticate_user(session, email, password)
        access_token = await auth_service.create_access_token(user.id)

        return AuthResponse(
            access_token=access_token,
            token_type="bearer",
            user=UserResponse(
                id=user.id,
                name=user.name,
                email=user.email,
                is_active=user.is_active,
                created_at=user.created_at,
                updated_at=user.updated_at
            )
        )
    except Exception as e:
        from ..auth.exceptions import AuthenticationError
        if isinstance(e, AuthenticationError):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Authentication failed: {str(e)}"
        )


@router.get("/profile", response_model=UserResponse, summary="Get current user profile")
async def get_profile(
    current_user: User = Depends(get_current_user)
) -> UserResponse:
    """Get the profile of the currently authenticated user.

    Args:
        current_user: Authenticated user (extracted from token)

    Returns:
        UserResponse: Current user's profile information
    """
    return UserResponse(
        id=current_user.id,
        name=current_user.name,
        email=current_user.email,
        is_active=current_user.is_active,
        created_at=current_user.created_at,
        updated_at=current_user.updated_at
    )


@router.post("/logout", summary="Logout user")
async def logout_user() -> Dict[str, str]:
    """Logout the current user.

    Returns:
        Dict with logout confirmation message
    """
    # In a stateless architecture, the server doesn't maintain session state
    # The client is responsible for removing the token from its storage
    return {"message": "Logged out successfully"}
