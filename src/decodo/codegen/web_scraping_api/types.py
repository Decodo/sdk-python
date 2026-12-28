from __future__ import annotations

from typing import Any

from typing_extensions import NotRequired, TypedDict


class IRTarget(TypedDict):
    group: str
    response_format: str
    async_only: NotRequired[bool]
    parameter_schema: dict[str, Any]


class WebScrapingApiIR(TypedDict):
    label: str
    baseUrl: str
    auth: dict[str, Any]
    endpoints: dict[str, dict[str, str]]
    targets: dict[str, IRTarget]


class IR(TypedDict):
    version: str
    apis: IRApis


class IRApis(TypedDict):
    webScrapingApi: WebScrapingApiIR
