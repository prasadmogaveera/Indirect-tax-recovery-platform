from pydantic import BaseModel


class TaxClaimCreate(BaseModel):

    taxpayer_name: str
    tax_type: str

    tax_amount: float
    claimed_amount: float
    recovered_amount: float


class TaxClaimResponse(BaseModel):

    id: int

    taxpayer_name: str
    tax_type: str

    tax_amount: float
    claimed_amount: float
    recovered_amount: float

    outstanding_amount: float
    recovery_percentage: float

    recovery_status: str
    priority: str

    class Config:
        from_attributes = True