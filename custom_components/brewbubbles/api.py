from __future__ import annotations

import asyncio
import json

import aiohttp
from aiohttp import ClientSession

from .const import REQUEST_TIMEOUT, TEMP_C, TEMP_F

_VALID_TEMP_UNITS = {TEMP_C, TEMP_F}


class BrewBubblesApiError(Exception):
    """Base error."""


class BrewBubblesCannotConnect(BrewBubblesApiError):
    """Connection error."""


class BrewBubblesInvalidResponse(BrewBubblesApiError):
    """Unexpected response / not a Brew Bubbles device."""


class BrewBubblesClient:
    def __init__(self, session: ClientSession, host: str) -> None:
        self._session = session
        self._host = host.rstrip("/")

    @property
    def host(self) -> str:
        return self._host

    def _url(self, path: str) -> str:
        path = path if path.startswith("/") else f"/{path}"
        return f"http://{self._host}{path}"

    async def get_config(self) -> dict:
        return await self._get_json("/config/")

    async def get_bubble(self) -> dict:
        return await self._get_json("/bubble/")

    async def get_this_version(self) -> dict:
        return await self._get_json("/thisVersion/")

    async def get_that_version(self) -> dict:
        return await self._get_json("/thatVersion/")

    async def start_ota(self) -> None:
        await self._get_ok("/otastart/")

    async def set_temp_unit(self, unit: str) -> None:
        if unit not in _VALID_TEMP_UNITS:
            raise ValueError(f"Invalid temperature unit: {unit!r}")
        await self._post_form("/settings/temperature/", {"tempformat": unit})

    async def _get_json(self, path: str) -> dict:
        try:
            async with asyncio.timeout(REQUEST_TIMEOUT):
                async with self._session.get(self._url(path)) as resp:
                    resp.raise_for_status()
                    data = await resp.json(content_type=None)
        except TimeoutError as err:
            raise BrewBubblesCannotConnect("Timeout connecting to device") from err
        except aiohttp.ClientResponseError as err:
            if err.status in (401, 404):
                # Reachable, but not the Brew Bubbles 2.x API, which has no
                # login (for example a board running the ESPHome firmware).
                raise BrewBubblesInvalidResponse(
                    f"{path} returned HTTP {err.status}; not a Brew Bubbles 2.x device"
                ) from err
            raise BrewBubblesCannotConnect(str(err)) from err
        except aiohttp.ClientError as err:
            raise BrewBubblesCannotConnect(str(err)) from err
        except json.JSONDecodeError as err:
            raise BrewBubblesInvalidResponse("Invalid JSON response") from err

        if not isinstance(data, dict):
            raise BrewBubblesInvalidResponse("Expected JSON object")
        return data

    async def _get_ok(self, path: str) -> None:
        try:
            async with asyncio.timeout(REQUEST_TIMEOUT):
                async with self._session.get(self._url(path)) as resp:
                    resp.raise_for_status()
        except TimeoutError as err:
            raise BrewBubblesCannotConnect("Timeout connecting to device") from err
        except aiohttp.ClientError as err:
            raise BrewBubblesCannotConnect(str(err)) from err

    async def _post_form(self, path: str, payload: dict) -> None:
        try:
            async with asyncio.timeout(REQUEST_TIMEOUT):
                async with self._session.post(self._url(path), data=payload) as resp:
                    resp.raise_for_status()
        except TimeoutError as err:
            raise BrewBubblesCannotConnect("Timeout connecting to device") from err
        except aiohttp.ClientError as err:
            raise BrewBubblesCannotConnect(str(err)) from err
