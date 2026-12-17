from http import HTTPStatus
from typing import Any

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.bicycle_page import BicyclePage
from ...models.bicycles_list_bicycles_problem import BicyclesListBicyclesProblem
from ...models.bicycles_list_bicycles_sort import BicyclesListBicyclesSort
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    brand: None | str | Unset = UNSET,
    year: int | None | Unset = UNSET,
    is_available: bool | None | Unset = UNSET,
    sort: BicyclesListBicyclesSort | Unset = BicyclesListBicyclesSort.BRAND,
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
        "url": "/api/v1/bicycles/",
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> BicyclePage | BicyclesListBicyclesProblem | None:
    if response.status_code == 200:
        response_200 = BicyclePage.from_dict(response.json())

        return response_200

    if response.status_code == 422:
        response_422 = BicyclesListBicyclesProblem.from_dict(response.json())

        return response_422

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Response[BicyclePage | BicyclesListBicyclesProblem]:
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
    sort: BicyclesListBicyclesSort | Unset = BicyclesListBicyclesSort.BRAND,
    limit: int | Unset = 20,
    offset: int | Unset = 0,
) -> Response[BicyclePage | BicyclesListBicyclesProblem]:
    """List bicycles

     Returns a paginated list of bicycles. Supports filtering by brand, year and availability, as well as
    sorting.

    Args:
        brand (None | str | Unset):
        year (int | None | Unset):
        is_available (bool | None | Unset):
        sort (BicyclesListBicyclesSort | Unset):  Default: BicyclesListBicyclesSort.BRAND.
        limit (int | Unset):  Default: 20.
        offset (int | Unset):  Default: 0.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[BicyclePage | BicyclesListBicyclesProblem]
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
    sort: BicyclesListBicyclesSort | Unset = BicyclesListBicyclesSort.BRAND,
    limit: int | Unset = 20,
    offset: int | Unset = 0,
) -> BicyclePage | BicyclesListBicyclesProblem | None:
    """List bicycles

     Returns a paginated list of bicycles. Supports filtering by brand, year and availability, as well as
    sorting.

    Args:
        brand (None | str | Unset):
        year (int | None | Unset):
        is_available (bool | None | Unset):
        sort (BicyclesListBicyclesSort | Unset):  Default: BicyclesListBicyclesSort.BRAND.
        limit (int | Unset):  Default: 20.
        offset (int | Unset):  Default: 0.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        BicyclePage | BicyclesListBicyclesProblem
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
    sort: BicyclesListBicyclesSort | Unset = BicyclesListBicyclesSort.BRAND,
    limit: int | Unset = 20,
    offset: int | Unset = 0,
) -> Response[BicyclePage | BicyclesListBicyclesProblem]:
    """List bicycles

     Returns a paginated list of bicycles. Supports filtering by brand, year and availability, as well as
    sorting.

    Args:
        brand (None | str | Unset):
        year (int | None | Unset):
        is_available (bool | None | Unset):
        sort (BicyclesListBicyclesSort | Unset):  Default: BicyclesListBicyclesSort.BRAND.
        limit (int | Unset):  Default: 20.
        offset (int | Unset):  Default: 0.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[BicyclePage | BicyclesListBicyclesProblem]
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
    sort: BicyclesListBicyclesSort | Unset = BicyclesListBicyclesSort.BRAND,
    limit: int | Unset = 20,
    offset: int | Unset = 0,
) -> BicyclePage | BicyclesListBicyclesProblem | None:
    """List bicycles

     Returns a paginated list of bicycles. Supports filtering by brand, year and availability, as well as
    sorting.

    Args:
        brand (None | str | Unset):
        year (int | None | Unset):
        is_available (bool | None | Unset):
        sort (BicyclesListBicyclesSort | Unset):  Default: BicyclesListBicyclesSort.BRAND.
        limit (int | Unset):  Default: 20.
        offset (int | Unset):  Default: 0.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        BicyclePage | BicyclesListBicyclesProblem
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
