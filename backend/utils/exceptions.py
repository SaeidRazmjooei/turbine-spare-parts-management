"""Custom exception handler for consistent API responses."""
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler


def custom_exception_handler(exc: Exception, context: dict) -> Response | None:
    """Handle exceptions and return consistent error envelope.

    Returns:
        Response with {success: false, detail, errors} format.
    """
    response = exception_handler(exc, context)

    if response is not None:
        errors = {}
        if isinstance(response.data, dict):
            errors = response.data
        elif isinstance(response.data, list):
            errors = {"non_field_errors": response.data}

        response.data = {
            "success": False,
            "detail": _get_detail_message(response),
            "errors": errors,
        }

    return response


def _get_detail_message(response: Response) -> str:
    """Extract a user-friendly detail message from the response."""
    if isinstance(response.data, dict) and "detail" in response.data:
        return str(response.data["detail"])

    status_code = response.status_code
    messages = {
        status.HTTP_400_BAD_REQUEST: "Validation error",
        status.HTTP_401_UNAUTHORIZED: "Authentication required",
        status.HTTP_403_FORBIDDEN: "Permission denied",
        status.HTTP_404_NOT_FOUND: "Resource not found",
        status.HTTP_405_METHOD_NOT_ALLOWED: "Method not allowed",
        status.HTTP_429_TOO_MANY_REQUESTS: "Rate limit exceeded",
        status.HTTP_500_INTERNAL_SERVER_ERROR: "Internal server error",
    }
    return messages.get(status_code, "An error occurred")


def error_response(detail: str = "An error occurred", errors: dict | None = None, status_code: int = 400) -> Response:
    """Create a consistent error response.

    Args:
        detail: Error message.
        errors: Optional dict of field errors.
        status_code: HTTP status code.

    Returns:
        Response with {success: false, detail, errors} format.
    """
    return Response(
        {
            "success": False,
            "detail": detail,
            "errors": errors or {},
        },
        status=status_code,
    )


def success_response(data=None, detail: str = "", status_code: int = 200) -> Response:
    """Create a consistent success response.

    Args:
        data: Response data.
        detail: Optional message.
        status_code: HTTP status code.

    Returns:
        Response with {success: true, data, detail} format.
    """
    return Response(
        {
            "success": True,
            "data": data,
            "detail": detail,
        },
        status=status_code,
    )
