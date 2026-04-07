from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pymongo.errors import DuplicateKeyError


class ApiError(Exception):
    def __init__(self, status_code: int, message: str):
        self.status_code = status_code
        self.message = message


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(ApiError)
    async def handle_api_error(_, exc: ApiError):
        return JSONResponse(
            status_code=exc.status_code,
            content={"statusCode": exc.status_code, "message": exc.message},
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation(_, exc: RequestValidationError):
        parts = []
        for err in exc.errors():
            loc = ".".join(str(x) for x in err.get("loc", ()) if x != "body")
            parts.append(f"{loc}: {err.get('msg', 'invalid')}" if loc else err.get("msg", ""))
        msg = "; ".join(parts) if parts else "Validation error"
        return JSONResponse(
            status_code=400,
            content={"statusCode": 400, "message": msg},
        )

    @app.exception_handler(DuplicateKeyError)
    async def handle_dup(_request, _exc: DuplicateKeyError):
        return JSONResponse(
            status_code=409,
            content={
                "statusCode": 409,
                "message": "Username or email already exists",
            },
        )
