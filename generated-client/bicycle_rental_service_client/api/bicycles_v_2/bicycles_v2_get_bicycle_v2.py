from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.bicycle_v2_public import BicycleV2Public
from ...models.problem import Problem
from ...types import Response


def _get_kwargs(
    bicycle_id: int,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/api/v2/bicycles/{bicycle_id}".format(
            bicycle_id=quote(str(bicycle_id), safe=""),
        ),
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> BicycleV2Public | Problem | None:
    if response.status_code == 200:
        response_200 = BicycleV2Public.from_dict(response.json())

        return response_200

    if response.status_code == 404:
        response_404 = Problem.from_dict(response.json())

        return response_404

    if response.status_code == 422:
        response_422 = Problem.from_dict(response.json())

        return response_422

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Response[BicycleV2Public | Problem]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    bicycle_id: int,
    *,
    client: AuthenticatedClient | Client,
) -> Response[BicycleV2Public | Problem]:
    """Get bicycle (API v2)

     Returns detailed bicycle information using the version 2 response format, including price amount and
    currency.

    Args:
        bicycle_id (int):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[BicycleV2Public | Problem]
    """

    kwargs = _get_kwargs(
        bicycle_id=bicycle_id,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    bicycle_id: int,
    *,
    client: AuthenticatedClient | Client,
) -> BicycleV2Public | Problem | None:
    """Get bicycle (API v2)

     Returns detailed bicycle information using the version 2 response format, including price amount and
    currency.

    Args:
        bicycle_id (int):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        BicycleV2Public | Problem
    """

    return sync_detailed(
        bicycle_id=bicycle_id,
        client=client,
    ).parsed


async def asyncio_detailed(
    bicycle_id: int,
    *,
    client: AuthenticatedClient | Client,
) -> Response[BicycleV2Public | Problem]:
    """Get bicycle (API v2)

     Returns detailed bicycle information using the version 2 response format, including price amount and
    currency.

    Args:
        bicycle_id (int):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[BicycleV2Public | Problem]
    """

    kwargs = _get_kwargs(
        bicycle_id=bicycle_id,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    bicycle_id: int,
    *,
    client: AuthenticatedClient | Client,
) -> BicycleV2Public | Problem | None:
    """Get bicycle (API v2)

     Returns detailed bicycle information using the version 2 response format, including price amount and
    currency.

    Args:
        bicycle_id (int):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        BicycleV2Public | Problem
    """

    return (
        await asyncio_detailed(
            bicycle_id=bicycle_id,
            client=client,
        )
    ).parsed
