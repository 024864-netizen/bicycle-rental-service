from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.bicycles_list_bicycle_rentals_problem import BicyclesListBicycleRentalsProblem
from ...models.rental_public import RentalPublic
from ...types import Response


def _get_kwargs(
    bicycle_id: int,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/api/v1/bicycles/{bicycle_id}/rentals".format(
            bicycle_id=quote(str(bicycle_id), safe=""),
        ),
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> BicyclesListBicycleRentalsProblem | list[RentalPublic] | None:
    if response.status_code == 200:
        response_200 = []
        _response_200 = response.json()
        for response_200_item_data in _response_200:
            response_200_item = RentalPublic.from_dict(response_200_item_data)

            response_200.append(response_200_item)

        return response_200

    if response.status_code == 404:
        response_404 = BicyclesListBicycleRentalsProblem.from_dict(response.json())

        return response_404

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Response[BicyclesListBicycleRentalsProblem | list[RentalPublic]]:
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
) -> Response[BicyclesListBicycleRentalsProblem | list[RentalPublic]]:
    """List bicycle rentals

     Returns all rentals associated with the specified bicycle.

    Args:
        bicycle_id (int):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[BicyclesListBicycleRentalsProblem | list[RentalPublic]]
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
) -> BicyclesListBicycleRentalsProblem | list[RentalPublic] | None:
    """List bicycle rentals

     Returns all rentals associated with the specified bicycle.

    Args:
        bicycle_id (int):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        BicyclesListBicycleRentalsProblem | list[RentalPublic]
    """

    return sync_detailed(
        bicycle_id=bicycle_id,
        client=client,
    ).parsed


async def asyncio_detailed(
    bicycle_id: int,
    *,
    client: AuthenticatedClient | Client,
) -> Response[BicyclesListBicycleRentalsProblem | list[RentalPublic]]:
    """List bicycle rentals

     Returns all rentals associated with the specified bicycle.

    Args:
        bicycle_id (int):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[BicyclesListBicycleRentalsProblem | list[RentalPublic]]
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
) -> BicyclesListBicycleRentalsProblem | list[RentalPublic] | None:
    """List bicycle rentals

     Returns all rentals associated with the specified bicycle.

    Args:
        bicycle_id (int):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        BicyclesListBicycleRentalsProblem | list[RentalPublic]
    """

    return (
        await asyncio_detailed(
            bicycle_id=bicycle_id,
            client=client,
        )
    ).parsed
