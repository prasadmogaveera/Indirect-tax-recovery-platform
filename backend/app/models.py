from sqlalchemy import Column, Integer, String, Float

from .database import Base


class TaxClaim(Base):
    __tablename__ = "tax_claims"

    id = Column(Integer, primary_key=True, index=True)

    taxpayer_name = Column(String)
    tax_type = Column(String)

    tax_amount = Column(Float)
    claimed_amount = Column(Float)
    recovered_amount = Column(Float)

    outstanding_amount = Column(Float)
    recovery_percentage = Column(Float)

    recovery_status = Column(String)
    priority = Column(String)