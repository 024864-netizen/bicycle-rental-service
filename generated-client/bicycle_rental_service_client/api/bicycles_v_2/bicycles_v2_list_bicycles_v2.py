from http import HTTPStatus
from typing import Any

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.bicycle_v2_public import BicycleV2Public
from ...models.bicycles_v2_list_bicycles_v2_sort import BicyclesV2ListBicyclesV2Sort
from ...models.problem import Problem
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    brand: None | str | Unset = UNSET,
    year: int | None | Unset = UNSET,
    is_available: bool | None | Unset = UNSET,
    sort: BicyclesV2ListBicyclesV2Sort | Unset = BicyclesV2ListBicyclesV2Sort.BRAND,
    limit: int | Unset = 20,
    offset: int | Unset = 0,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    json_brand: None | str | Unset
    if isinstance(brand, Unset):
        json_brand = UNSET
    else:
        json_brand = brand
    params["brand"] = json_brand

    json_year: int | None | Unset
    if isinstance(year, Unset):
        json_year = UNSET
    else:
        json_year = year
    params["year"] = json_year

    json_is_available: bool | None | Unset
    if isinstance(is_available, Unset):
        json_is_available = UNSET
    else:
        json_is_available = is_available
    params["is_available"] = json_is_available

    json_sort: str | Unset = UNSET
    if not isinstance(sort, Unset):
        json_sort = sort.value

    params["sort"] = json_sort

    params["limit"] = limit

    params["offset"] = offset

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/api/v2/bicycles/",
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Problem | list[BicycleV2Public] | None:
    if response.status_code == 200:
        response_200 = []
        _response_200 = response.json()
        for response_200_item_data in _response_200:
            response_200_item = BicycleV2Public.from_dict(response_200_item_data)

            response_200.append(response_200_item)

        return response_200

    if response.status_code == 422:
        response_422 = Problem.from_dict(response.json())

        return response_422

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Response[Problem | list[BicycleV2Public]]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    brand: None | str | Unset = UNSET,
    year: int | None | Unset = UNSET,
    is_available: bool | None | Unset = UNSET,
    sort: BicyclesV2ListBicyclesV2Sort | Unset = BicyclesV2ListBicyclesV2Sort.BRAND,
    limit: int | Unset = 20,
    offset: int | Unset = 0,
) -> Response[Problem | list[BicycleV2Public]]:
    """List bicycles (API v2)

     Returns bicycles using the version 2 response format. The daily rental price is represented by an
    amount and currency.

    Args:
        brand (None | str | Unset):
        year (int | None | Unset):
        is_available (bool | None | Unset):
        sort (BicyclesV2ListBicyclesV2Sort | Unset):  Default: BicyclesV2ListBicyclesV2Sort.BRAND.
        limit (int | Unset):  Default: 20.
        offset (int | Unset):  Default: 0.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Problem | list[BicycleV2Public]]
    """

    kwargs = _get_kwargs(
        brand=brand,
        year=year,
        is_available=is_available,
        sort=sort,
        limit=limit,
        offset=offset,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient | Client,
    brand: None | str | Unset = UNSET,
    year: int | None | Unset = UNSET,
    is_available: bool | None | Unset = UNSET,
    sort: BicyclesV2ListBicyclesV2Sort | Unset = BicyclesV2ListBicyclesV2Sort.BRAND,
    limit: int | Unset = 20,
    offset: int | Unset = 0,
) -> Problem | list[BicycleV2Public] | None:
    """List bicycles (API v2)

     Returns bicycles using the version 2 response format. The daily rental price is represented by an
    amount and currency.

    Args:
        brand (None | str | Unset):
        year (int | None | Unset):
        is_available (bool | None | Unset):
        sort (BicyclesV2ListBicyclesV2Sort | Unset):  Default: BicyclesV2ListBicyclesV2Sort.BRAND.
        limit (int | Unset):  Default: 20.
        offset (int | Unset):  Default: 0.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Problem | list[BicycleV2Public]
    """

    return sync_detailed(
        client=client,
        brand=brand,
        year=year,
        is_available=is_available,
        sort=sort,
        limit=limit,
        offset=offset,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    brand: None | str | Unset = UNSET,
    year: int | None | Unset = UNSET,
    is_available: bool | None | Unset = UNSET,
    sort: BicyclesV2ListBicyclesV2Sort | Unset = BicyclesV2ListBicyclesV2Sort.BRAND,
    limit: int | Unset = 20,
    offset: int | Unset = 0,
) -> Response[Problem | list[BicycleV2Public]]:
    """List bicycles (API v2)

     Returns bicycles using the version 2 response format. The daily rental price is represented by an
    amount and currency.

    Args:
        brand (None | str | Unset):
        year (int | None | Unset):
        is_available (bool | None | Unset):
        sort (BicyclesV2ListBicyclesV2Sort | Unset):  Default: BicyclesV2ListBicyclesV2Sort.BRAND.
        limit (int | Unset):  Default: 20.
        offset (int | Unset):  Default: 0.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Problem | list[BicycleV2Public]]
    """

    kwargs = _get_kwargs(
        brand=brand,
        year=year,
        is_available=is_available,
        sort=sort,
        limit=limit,
        offset=offset,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient | Client,
    brand: None | str | Unset = UNSET,
    year: int | None | Unset = UNSET,
    is_available: bool | None | Unset = UNSET,
    sort: BicyclesV2ListBicyclesV2Sort | Unset = BicyclesV2ListBicyclesV2Sort.BRAND,
    limit: int | Unset = 20,
    offset: int | Unset = 0,
) -> Problem | list[BicycleV2Public] | None:
    """List bicycles (API v2)

     Returns bicycles using the version 2 response format. The daily rental price is represented by an
    amount and currency.

    Args:
        brand (None | str | Unset):
        year (int | None | Unset):
        is_available (bool | None | Unset):
        sort (BicyclesV2ListBicyclesV2Sort | Unset):  Default: BicyclesV2ListBicyclesV2Sort.BRAND.
        limit (int | Unset):  Default: 20.
        offset (int | Unset):  Default: 0.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Problem | list[BicycleV2Public]
    """

    return (
        await asyncio_detailed(
            client=client,
            brand=brand,
            year=year,
            is_available=is_available,
            sort=sort,
            limit=limit,
            offset=offset,
        )
    ).parsed
