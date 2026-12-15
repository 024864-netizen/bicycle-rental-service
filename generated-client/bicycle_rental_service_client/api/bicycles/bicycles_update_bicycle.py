from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.bicycle_public import BicyclePublic
from ...models.bicycle_update import BicycleUpdate
from ...models.bicycles_update_bicycle_problem import BicyclesUpdateBicycleProblem
from ...types import Response


def _get_kwargs(
    bicycle_id: int,
    *,
    body: BicycleUpdate,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "patch",
        "url": "/api/v1/bicycles/{bicycle_id}".format(
            bicycle_id=quote(str(bicycle_id), safe=""),
        ),
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> BicyclePublic | BicyclesUpdateBicycleProblem | None:
    if response.status_code == 200:
        response_200 = BicyclePublic.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = BicyclesUpdateBicycleProblem.from_dict(response.json())

        return response_400

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Response[BicyclePublic | BicyclesUpdateBicycleProblem]:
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
    body: BicycleUpdate,
) -> Response[BicyclePublic | BicyclesUpdateBicycleProblem]:
    """Update bicycle

     Updates the specified fields of an existing bicycle.

    Args:
        bicycle_id (int):
        body (BicycleUpdate):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[BicyclePublic | BicyclesUpdateBicycleProblem]
    """

    kwargs = _get_kwargs(
        bicycle_id=bicycle_id,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    bicycle_id: int,
    *,
    client: AuthenticatedClient | Client,
    body: BicycleUpdate,
) -> BicyclePublic | BicyclesUpdateBicycleProblem | None:
    """Update bicycle

     Updates the specified fields of an existing bicycle.

    Args:
        bicycle_id (int):
        body (BicycleUpdate):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        BicyclePublic | BicyclesUpdateBicycleProblem
    """

    return sync_detailed(
        bicycle_id=bicycle_id,
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    bicycle_id: int,
    *,
    client: AuthenticatedClient | Client,
    body: BicycleUpdate,
) -> Response[BicyclePublic | BicyclesUpdateBicycleProblem]:
    """Update bicycle

     Updates the specified fields of an existing bicycle.

    Args:
        bicycle_id (int):
        body (BicycleUpdate):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[BicyclePublic | BicyclesUpdateBicycleProblem]
    """

    kwargs = _get_kwargs(
        bicycle_id=bicycle_id,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    bicycle_id: int,
    *,
    client: AuthenticatedClient | Client,
    body: BicycleUpdate,
) -> BicyclePublic | BicyclesUpdateBicycleProblem | None:
    """Update bicycle

     Updates the specified fields of an existing bicycle.

    Args:
        bicycle_id (int):
        body (BicycleUpdate):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        BicyclePublic | BicyclesUpdateBicycleProblem
    """

    return (
        await asyncio_detailed(
            bicycle_id=bicycle_id,
            client=client,
            body=body,
        )
    ).parsed
