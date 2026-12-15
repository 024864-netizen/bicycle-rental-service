from http import HTTPStatus
from typing import Any

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.bicycle_create import BicycleCreate
from ...models.bicycle_public import BicyclePublic
from ...models.bicycles_create_bicycle_problem import BicyclesCreateBicycleProblem
from ...types import Response


def _get_kwargs(
    *,
    body: BicycleCreate,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/api/v1/bicycles/",
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> BicyclePublic | BicyclesCreateBicycleProblem | None:
    if response.status_code == 201:
        response_201 = BicyclePublic.from_dict(response.json())

        return response_201

    if response.status_code == 409:
        response_409 = BicyclesCreateBicycleProblem.from_dict(response.json())

        return response_409

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Response[BicyclePublic | BicyclesCreateBicycleProblem]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: BicycleCreate,
) -> Response[BicyclePublic | BicyclesCreateBicycleProblem]:
    """Create bicycle

     Creates a new bicycle in the catalog.

    Args:
        body (BicycleCreate):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[BicyclePublic | BicyclesCreateBicycleProblem]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient | Client,
    body: BicycleCreate,
) -> BicyclePublic | BicyclesCreateBicycleProblem | None:
    """Create bicycle

     Creates a new bicycle in the catalog.

    Args:
        body (BicycleCreate):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        BicyclePublic | BicyclesCreateBicycleProblem
    """

    return sync_detailed(
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: BicycleCreate,
) -> Response[BicyclePublic | BicyclesCreateBicycleProblem]:
    """Create bicycle

     Creates a new bicycle in the catalog.

    Args:
        body (BicycleCreate):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[BicyclePublic | BicyclesCreateBicycleProblem]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient | Client,
    body: BicycleCreate,
) -> BicyclePublic | BicyclesCreateBicycleProblem | None:
    """Create bicycle

     Creates a new bicycle in the catalog.

    Args:
        body (BicycleCreate):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        BicyclePublic | BicyclesCreateBicycleProblem
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
        )
    ).parsed
