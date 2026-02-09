"""Error response schemas for the MCP Server and Task Tools."""
from pydantic import BaseModel
from typing import Optional, List
from enum import Enum


class ErrorCode(str, Enum):
    """Enumeration of standard error codes for the API."""
    # Authentication errors
    UNAUTHORIZED = "UNAUTHORIZED"
    FORBIDDEN = "FORBIDDEN"
    INVALID_CREDENTIALS = "INVALID_CREDENTIALS"
    TOKEN_EXPIRED = "TOKEN_EXPIRED"

    # Validation errors
    VALIDATION_ERROR = "VALIDATION_ERROR"
    MISSING_PARAMETER = "MISSING_PARAMETER"
    INVALID_PARAMETER = "INVALID_PARAMETER"

    # Resource errors
    RESOURCE_NOT_FOUND = "RESOURCE_NOT_FOUND"
    CONVERSATION_NOT_FOUND = "CONVERSATION_NOT_FOUND"
    TASK_NOT_FOUND = "TASK_NOT_FOUND"

    # Processing errors
    PROCESSING_ERROR = "PROCESSING_ERROR"
    AGENT_ERROR = "AGENT_ERROR"
    DATABASE_ERROR = "DATABASE_ERROR"
    NETWORK_ERROR = "NETWORK_ERROR"

    # Rate limiting
    RATE_LIMIT_EXCEEDED = "RATE_LIMIT_EXCEEDED"

    # Service errors
    SERVICE_UNAVAILABLE = "SERVICE_UNAVAILABLE"


class ErrorDetail(BaseModel):
    """Detailed information about a specific error."""
    field: Optional[str] = None
    issue: str
    location: Optional[str] = None


class ErrorResponse(BaseModel):
    """Standard error response format."""
    success: bool = False
    error: dict


class ValidationErrorResponse(ErrorResponse):
    """Error response for validation failures."""
    error: dict


class StandardizedErrorResponse(BaseModel):
    """Standardized error response for MCP tools."""
    success: bool = False
    code: str
    message: str
    details: Optional[List[ErrorDetail]] = None
    timestamp: Optional[str] = None
    request_id: Optional[str] = None


# Standard error responses
STANDARD_ERROR_RESPONSES = {
    "unauthorized": {
        "success": False,
        "error": {
            "code": ErrorCode.UNAUTHORIZED,
            "message": "Authentication token is invalid or missing"
        }
    },
    "forbidden": {
        "success": False,
        "error": {
            "code": ErrorCode.FORBIDDEN,
            "message": "Access denied to the requested resource"
        }
    },
    "not_found": {
        "success": False,
        "error": {
            "code": ErrorCode.RESOURCE_NOT_FOUND,
            "message": "The requested resource was not found"
        }
    },
    "validation_error": {
        "success": False,
        "error": {
            "code": ErrorCode.VALIDATION_ERROR,
            "message": "Request validation failed",
            "details": []
        }
    },
    "processing_error": {
        "success": False,
        "error": {
            "code": ErrorCode.PROCESSING_ERROR,
            "message": "An error occurred while processing your request"
        }
    },
    "rate_limit": {
        "success": False,
        "error": {
            "code": ErrorCode.RATE_LIMIT_EXCEEDED,
            "message": "Rate limit exceeded, please try again later"
        }
    }
}