from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, RootModel, field_validator


class RentSchema(BaseModel):
    rent_date: date
    hours_rented: int = Field(default=5, gt=0)
    rent_amount: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    renter: str = Field(min_length=3, max_length=50)

    @field_validator("rent_date")
    @classmethod
    def validate_rent_date(cls, value):
        if value < date.today():
            raise ValueError("A data de aluguel deve ser hoje ou uma data futura")
        return value


class RentViewSchema(BaseModel):
    """
    Retorna todos os aluguéis
    """

    model_config = ConfigDict(from_attributes=True)

    id: int
    rent_date: date
    hours_rented: int
    rent_amount: Decimal
    renter: str
    canceled: bool


class RentListViewSchema(RootModel[list[RentViewSchema]]):
    """Lista de aluguéis ativos (GET /rent)."""


class CancelRentResponseSchema(BaseModel):
    """Corpo da resposta ao cancelar um aluguel (PATCH /rent/{id})."""

    message: str


class ReactivateRentResponseSchema(BaseModel):
    """Corpo da resposta ao reagendar um aluguel (PATCH /rent/{id}/reactivate)."""

    message: str


class DeleteRentResponseSchema(BaseModel):
    """Corpo da resposta ao excluir um aluguel (DELETE /rent/{id})."""

    message: str
