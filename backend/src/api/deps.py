"""API dependencies for the MCP Server and Task Tools."""
from typing import Generator, Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlmodel.ext.asyncio.session import AsyncSession
from ..database import get_session
from ..models.user import User
from ..auth.jwt_utils import verify_jwt_token
from ..config import config
from ..services.auth_service import AuthService
import logging

logger = logging.getLogger(__name__)

security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    session: AsyncSession = Depends(get_session)
) -> User:
    """Get the current authenticated user from the token.

    Args:
        credentials: HTTP Authorization credentials containing the token
        session: Database session for user lookup

    Returns:
        User: The authenticated user object

    Raises:
        HTTPException: If the token is invalid or user is not found
    """
    try:
        # Extract token
        token = credentials.credentials

        # Verify token and get user ID
        payload = verify_jwt_token(token, config.JWT_SECRET_KEY, config.JWT_ALGORITHM)
        user_id = payload.get("user_id")

        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )

        # Initialize auth service and get user from database
        auth_service = AuthService()
        user = await auth_service.get_user_by_id(session, user_id)

        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found",
                headers={"WWW-Authenticate": "Bearer"},
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Inactive user",
                headers={"WWW-Authenticate": "Bearer"},
            )

        return user

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting current user: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )



async def get_current_user_id(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> str:
    """Get the current authenticated user ID from the token.

    Args:
        credentials: HTTP Authorization credentials containing the token

    Returns:
        str: The authenticated user ID as a string
    """
    try:
        # Extract token
        token = credentials.credentials

        # Verify token and get user ID
        payload = verify_jwt_token(token, config.JWT_SECRET_KEY, config.JWT_ALGORITHM)
        user_id = payload.get("user_id")

        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )

        return str(user_id)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting current user ID: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )


# Alias for backward compatibility
get_current_active_user = get_current_user
