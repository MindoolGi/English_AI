"""Serves the built React app (CODE-06)."""

from pathlib import Path

from fastapi import FastAPI, HTTPException
from starlette.responses import FileResponse

# Vite puts a content hash in these file names, so they never change.
IMMUTABLE = "public, max-age=31536000, immutable"
REVALIDATE = "no-cache"


def install_web(app: FastAPI, dist: Path) -> None:
    root = dist.resolve()

    @app.api_route("/{path:path}", methods=["GET", "HEAD"], include_in_schema=False)
    def serve(path: str) -> FileResponse:
        if path == "api" or path.startswith("api/"):
            raise HTTPException(404)

        file = _find_file(root, path)
        if file is not None:
            in_assets = file.is_relative_to(root / "assets")
            return FileResponse(
                file, headers={"Cache-Control": IMMUTABLE if in_assets else REVALIDATE}
            )

        # Unknown pages are handled by the React router. A missing file is a real 404.
        index = root / "index.html"
        if "." in path.rsplit("/", 1)[-1] or not index.is_file():
            raise HTTPException(404)
        return FileResponse(index, headers={"Cache-Control": REVALIDATE})


def _find_file(root: Path, path: str) -> Path | None:
    try:
        file = (root / path).resolve()
        # Never serve anything outside the build folder, such as ../.env.
        return file if file.is_relative_to(root) and file.is_file() else None
    except OSError, ValueError:
        return None
