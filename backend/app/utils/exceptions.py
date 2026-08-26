from fastapi import HTTPException, status
from fastapi.responses import JSONResponse

class AppException(HTTPException):
    def __init__(self, status_code: int, code: str, message: str):
        super().__init__(status_code=status_code, detail=message)
        self.code = code
        self.message = message

class EntityNotFoundException(AppException):
    def __init__(self, entity_name: str, entity_id: any = None):
        msg = f"{entity_name} with id {entity_id} was not found." if entity_id is not None else f"{entity_name} was not found."
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            code=f"{entity_name.upper()}_NOT_FOUND",
            message=msg
        )

class DuplicateEntityException(AppException):
    def __init__(self, message: str, code: str = "DUPLICATE_ENTITY"):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            code=code,
            message=message
        )

class InvalidCredentialsException(AppException):
    def __init__(self, message: str = "Invalid email or password."):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            code="INVALID_CREDENTIALS",
            message=message
        )

class UnauthorizedException(AppException):
    def __init__(self, message: str = "Authentication required."):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            code="UNAUTHORIZED",
            message=message
        )

class ForbiddenException(AppException):
    def __init__(self, message: str = "Access forbidden."):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            code="FORBIDDEN",
            message=message
        )

class ValidationException(AppException):
    def __init__(self, message: str, code: str = "VALIDATION_ERROR"):
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            code=code,
            message=message
        )

def format_error_response(code: str, message: str, status_code: int = 400) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "error": {
                "code": code,
                "message": message
            }
        }
    )
