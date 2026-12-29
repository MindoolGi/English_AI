"""Every API error uses {"error": {"code", "message_ko"}}."""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException
from starlette.responses import JSONResponse, Response

MESSAGES: dict[int, tuple[str, str]] = {
    400: ("bad_request", "요청 형식이 올바르지 않아요."),
    404: ("not_found", "찾을 수 없어요."),
    405: ("method_not_allowed", "지원하지 않는 요청이에요."),
    413: ("payload_too_large", "보낸 내용이 너무 커요."),
    422: ("invalid_input", "입력한 내용을 확인해 주세요."),
    500: ("internal_error", "문제가 생겼어요. 잠시 후 다시 시도해 주세요."),
    503: ("unavailable", "서비스를 잠시 사용할 수 없어요."),
}


def error_response(status: int, headers: dict[str, str] | None = None) -> JSONResponse:
    code, message = MESSAGES.get(status, MESSAGES[500 if status >= 500 else 400])
    return JSONResponse(
        {"error": {"code": code, "message_ko": message}}, status_code=status, headers=headers
    )


async def handle_http_exception(_request: Request, exc: Exception) -> Response:
    assert isinstance(exc, HTTPException)  # noqa: S101 - registered for this type only
    return error_response(exc.status_code, dict(exc.headers) if exc.headers else None)


async def handle_validation_error(_request: Request, _exc: Exception) -> Response:
    # The default response echoes the input back, which could include a password.
    return error_response(422)


def install_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(HTTPException, handle_http_exception)
    app.add_exception_handler(RequestValidationError, handle_validation_error)
