from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class CouponCreate(BaseModel):
    code: str = Field(
        min_length=3,
        max_length=50,
    )

    discount_type: str

    discount_value: float = Field(
        gt=0,
    )

    is_active: bool = True

    expires_at: datetime | None = None

    usage_limit: int | None = Field(
        default=None,
        gt=0,
    )

    @field_validator("code")
    @classmethod
    def validate_code(cls, value: str) -> str:
        return value.strip().upper()

    @field_validator("discount_type")
    @classmethod
    def validate_discount_type(cls, value: str) -> str:
        value = value.strip().lower()

        if value not in {"percentage", "fixed"}:
            raise ValueError(
                "discount_type must be either 'percentage' or 'fixed'"
            )

        return value

    @field_validator("discount_value")
    @classmethod
    def validate_discount_value(
        cls,
        value: float,
        info,
    ) -> float:
        discount_type = info.data.get("discount_type")

        if (
            discount_type == "percentage"
            and value > 100
        ):
            raise ValueError(
                "Percentage discount cannot exceed 100"
            )

        return value


class CouponUpdate(BaseModel):
    discount_type: str | None = None

    discount_value: float | None = Field(
        default=None,
        gt=0,
    )

    is_active: bool | None = None

    expires_at: datetime | None = None

    usage_limit: int | None = Field(
        default=None,
        gt=0,
    )

    @field_validator("discount_type")
    @classmethod
    def validate_discount_type(cls, value: str | None) -> str | None:
        if value is None:
            return None

        value = value.strip().lower()

        if value not in {"percentage", "fixed"}:
            raise ValueError(
                "discount_type must be either 'percentage' or 'fixed'"
            )

        return value


class CouponResponse(BaseModel):
    id: int
    code: str
    discount_type: str
    discount_value: float
    is_active: bool
    expires_at: datetime | None
    usage_limit: int | None
    usage_count: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
    )