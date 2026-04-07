from __future__ import annotations

from typing import TypeVar

from app.common.codes import SUCCESS
from app.common.logging import request_id_context
from app.schemas.common import ApiResponse

DataT = TypeVar("DataT")


def success_response(data: DataT, msg: str = "成功") -> ApiResponse[DataT]:
    request_id = request_id_context.get()
    return ApiResponse(
        code=SUCCESS,
        msg=msg,
        data=data,
        request_id=None if request_id == "-" else request_id,
    )
