from enum import StrEnum


class BicyclesV2ListBicyclesV2Sort(StrEnum):
    BRAND = "brand"
    PRICE_PER_DAY = "price_per_day"
    VALUE_1 = "-brand"
    VALUE_3 = "-year"
    VALUE_5 = "-price_per_day"
    YEAR = "year"

    def __str__(self) -> str:
        return str(self.value)
