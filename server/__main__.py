"""Run with: python -m server"""

import sys

import uvicorn
from pydantic import ValidationError

from server.config import DatabaseSettings, Settings
from server.logging import configure_logging
from server.main import create_app


def main() -> None:
    try:
        settings, database = Settings(), DatabaseSettings()
    except ValidationError as exc:
        # Print the names only: the default message includes the values.
        for error in exc.errors():
            print(f"설정 오류: {'.'.join(map(str, error['loc']))}: {error['msg']}", file=sys.stderr)
        sys.exit(1)

    configure_logging()
    uvicorn.run(
        create_app(settings, database),
        host=settings.host,
        port=settings.port,
        log_config=None,
        access_log=False,
        server_header=False,
    )


if __name__ == "__main__":
    main()
