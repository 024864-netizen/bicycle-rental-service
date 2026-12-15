from http import HTTPStatus
from typing import Any, cast
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.bicycles_delete_bicycle_problem import BicyclesDeleteBicycleProblem
from ...types import Response


def _get_kwargs(
    bicycle_id: int,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "delete",
        "url": "/api/v1/bicycles/{bicycle_id}".format(
            bicycle_id=quote(str(bicycle_id), safe=""),
        ),
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Any | BicyclesDeleteBicycleProblem | None:
    if response.status_code == 204:
        response_204 = cast(Any, None)
        return response_204

    if response.status_code == 404:
        response_404 = BicyclesDeleteBicycleProblem.from_dict(response.json())

        return response_404

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Response[Any | BicyclesDeleteBicycleProblem]:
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
) -> Response[Any | BicyclesDeleteBicycleProblem]:
    """Delete bicycle

     Deletes a bicycle from the catalog by its ID.

    Args:
        bicycle_id (int):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | BicyclesDeleteBicycleProblem]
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
) -> Any | BicyclesDeleteBicycleProblem | None:
    """Delete bicycle

     Deletes a bicycle from the catalog by its ID.

    Args:
        bicycle_id (int):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | BicyclesDeleteBicycleProblem
    """

    return sync_detailed(
        bicycle_id=bicycle_id,
        client=client,
    ).parsed


async def asyncio_detailed(
    bicycle_id: int,
    *,
    client: AuthenticatedClient | Client,
) -> Response[Any | BicyclesDeleteBicycleProblem]:
    """Delete bicycle

     Deletes a bicycle from the catalog by its ID.

    Args:
        bicycle_id (int):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | BicyclesDeleteBicycleProblem]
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
) -> Any | BicyclesDeleteBicycleProblem | None:
    """Delete bicycle

     Deletes a bicycle from the catalog by its ID.

    Args:
        bicycle_id (int):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | BicyclesDeleteBicycleProblem
    """

    return (
        await asyncio_detailed(
            bicycle_id=bicycle_id,
            client=client,
        )
    ).parsed
