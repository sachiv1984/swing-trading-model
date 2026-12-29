"""Refuse a malformed ID in a URL before the database sees it (ST-40, BLG-BE-258).

Every `{..._id}` in a path is a UUID column. Postgres rejects anything else with
an error whose text the handlers returned as a 500. As an app-wide dependency
this covers every endpoint, including ones added later.
"""
import uuid

from fastapi import Request
from fastapi.responses import JSONResponse


class UnknownIdError(Exception):
    """The path holds an ID that cannot exist."""


def require_valid_path_ids(request: Request) -> None:
    for name, value in request.path_params.items():
        if name.endswith("_id"):
            # uuid.UUID() also reads forms Postgres refuses, such as urn:uuid:…
            try:
                valid = str(uuid.UUID(str(value))) == str(value).lower()
            except ValueError:
                valid = False
            if not valid:
                raise UnknownIdError()


def unknown_id_response(_request: Request, _exc: UnknownIdError) -> JSONResponse:
    return JSONResponse(status_code=404, content={"status": "error", "message": "Not found"})
