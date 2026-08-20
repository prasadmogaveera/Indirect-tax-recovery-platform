import os

from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.ML.model import predict_priority
from app.pdf.extractor import extract_text_from_pdf
from app.pdf.parser import extract_tax_data
from app.utils import calculate_recovery
from . import models
from .database import Base, engine, get_db
from .schemas import TaxClaimCreate, TaxClaimResponse


app = FastAPI(
    title="Indirect Tax Recovery API",
    description="Backend API for Indirect Tax Recovery System",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)


class PredictionRequest(BaseModel):
    tax_amount: float
    claimed_amount: float
    recovered_amount: float = 0
    previous_claims: int = 0
    previous_recoveries: int = 0
    claim_age_days: int = 30
    documents_complete: int = 1
    dispute_flag: int = 0
    risk_score: float = 50


def claim_response(claim):
    claimed_amount = claim.claimed_amount or claim.tax_amount or 0
    recovered_amount = claim.recovered_amount or 0
    recovery = calculate_recovery(claimed_amount, recovered_amount)
    priority = claim.priority or predict_priority(
        tax_amount=claim.tax_amount or 0,
        claimed_amount=claimed_amount,
        recovered_amount=recovered_amount,
        outstanding_amount=recovery["outstanding_amount"],
        previous_claims=0,
        previous_recoveries=0,
        claim_age_days=30,
        documents_complete=1,
        dispute_flag=0,
        risk_score=50,
    )
    return {
        "id": claim.id,
        "taxpayer_name": claim.taxpayer_name,
        "tax_type": claim.tax_type,
        "tax_amount": claim.tax_amount or 0,
        "claimed_amount": claimed_amount,
        "recovered_amount": recovered_amount,
        "remaining_amount": recovery["outstanding_amount"],
        "recovery_percentage": recovery["recovery_percentage"],
        "recovery_status": claim.recovery_status or recovery["recovery_status"],
        "priority": priority,
    }


@app.get("/")
def root():
    return {"message": "Indirect Tax Recovery API is running"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/claims", response_model=TaxClaimResponse)
def create_claim(claim: TaxClaimCreate, db: Session = Depends(get_db)):
    recovery = calculate_recovery(claim.claimed_amount, claim.recovered_amount)
    new_claim = models.TaxClaim(
        taxpayer_name=claim.taxpayer_name,
        tax_type=claim.tax_type,
        tax_amount=claim.tax_amount,
        claimed_amount=claim.claimed_amount,
        recovered_amount=claim.recovered_amount,
        outstanding_amount=recovery["outstanding_amount"],
        recovery_percentage=recovery["recovery_percentage"],
        recovery_status=recovery["recovery_status"],
        priority="Medium",
    )
    db.add(new_claim)
    db.commit()
    db.refresh(new_claim)
    return new_claim


@app.get("/claims")
def get_claims(db: Session = Depends(get_db)):
    return [claim_response(claim) for claim in db.query(models.TaxClaim).all()]


@app.get("/claims/{claim_id}")
def get_claim(claim_id: int, db: Session = Depends(get_db)):
    claim = db.query(models.TaxClaim).filter(models.TaxClaim.id == claim_id).first()
    if claim is None:
        raise HTTPException(status_code=404, detail="Claim not found")
    return claim_response(claim)


@app.put("/claims/{claim_id}", response_model=TaxClaimResponse)
def update_claim(claim_id: int, claim_data: TaxClaimCreate, db: Session = Depends(get_db)):
    claim = db.query(models.TaxClaim).filter(models.TaxClaim.id == claim_id).first()
    if claim is None:
        raise HTTPException(status_code=404, detail="Claim not found")
    claim.taxpayer_name = claim_data.taxpayer_name
    claim.tax_type = claim_data.tax_type
    claim.tax_amount = claim_data.tax_amount
    claim.claimed_amount = claim_data.claimed_amount
    claim.recovered_amount = claim_data.recovered_amount
    recovery = calculate_recovery(claim_data.claimed_amount, claim_data.recovered_amount)
    claim.outstanding_amount = recovery["outstanding_amount"]
    claim.recovery_percentage = recovery["recovery_percentage"]
    claim.recovery_status = recovery["recovery_status"]
    db.commit()
    db.refresh(claim)
    return claim


@app.delete("/claims/{claim_id}")
def delete_claim(claim_id: int, db: Session = Depends(get_db)):
    claim = db.query(models.TaxClaim).filter(models.TaxClaim.id == claim_id).first()
    if claim is None:
        raise HTTPException(status_code=404, detail="Claim not found")
    db.delete(claim)
    db.commit()
    return {"message": "Claim deleted successfully"}


@app.get("/dashboard")
def get_dashboard(db: Session = Depends(get_db)):
    claims = db.query(models.TaxClaim).all()
    total_claims = len(claims)
    total_tax_amount = sum(claim.tax_amount or 0 for claim in claims)
    total_recovered_amount = sum(claim.recovered_amount or 0 for claim in claims)
    total_remaining_amount = max(total_tax_amount - total_recovered_amount, 0)
    return {
        "total_claims": total_claims,
        "total_tax_amount": round(total_tax_amount, 2),
        "total_recovered_amount": round(total_recovered_amount, 2),
        "total_remaining_amount": round(total_remaining_amount, 2),
        "overall_recovery_percentage": round(total_recovered_amount / total_tax_amount * 100, 2) if total_tax_amount else 0,
        "pending_claims": sum((claim.recovered_amount or 0) < (claim.tax_amount or 0) for claim in claims),
        "fully_recovered_claims": sum((claim.recovered_amount or 0) >= (claim.tax_amount or 0) for claim in claims),
        "high_priority_claims": sum(claim_response(claim)["priority"] == "High" for claim in claims),
    }


@app.post("/predict")
def predict_claim_priority(request: PredictionRequest):
    claimed_amount = request.claimed_amount or request.tax_amount
    recovery = calculate_recovery(claimed_amount, request.recovered_amount)
    return {"priority": predict_priority(
        tax_amount=request.tax_amount,
        claimed_amount=claimed_amount,
        recovered_amount=request.recovered_amount,
        outstanding_amount=recovery["outstanding_amount"],
        previous_claims=request.previous_claims,
        previous_recoveries=request.previous_recoveries,
        claim_age_days=request.claim_age_days,
        documents_complete=request.documents_complete,
        dispute_flag=request.dispute_flag,
        risk_score=request.risk_score,
    )}


@app.post("/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")
    upload_directory = os.path.join(os.path.dirname(__file__), "..", "data", "uploads")
    os.makedirs(upload_directory, exist_ok=True)
    file_path = os.path.join(upload_directory, os.path.basename(file.filename))
    with open(file_path, "wb") as output_file:
        output_file.write(await file.read())
    extracted_text = extract_text_from_pdf(file_path)
    return {"filename": file.filename, "message": "PDF processed successfully", "tax_data": extract_tax_data(extracted_text), "extracted_text": extracted_text}


@app.post("/upload-pdf-and-create-claim")
async def upload_pdf_and_create_claim(file: UploadFile = File(...), db: Session = Depends(get_db)):
    result = await upload_pdf(file)
    tax_data = result["tax_data"]
    if not tax_data["taxpayer_name"]:
        raise HTTPException(status_code=400, detail="Taxpayer name could not be extracted")
    recovery = calculate_recovery(tax_data["claimed_amount"], tax_data["recovered_amount"])
    priority = predict_priority(tax_amount=tax_data["tax_amount"], claimed_amount=tax_data["claimed_amount"], recovered_amount=tax_data["recovered_amount"], outstanding_amount=recovery["outstanding_amount"], previous_claims=0, previous_recoveries=0, claim_age_days=30, documents_complete=1, dispute_flag=0, risk_score=50)
    new_claim = models.TaxClaim(**tax_data, outstanding_amount=recovery["outstanding_amount"], recovery_percentage=recovery["recovery_percentage"], recovery_status=recovery["recovery_status"], priority=priority)
    db.add(new_claim)
    db.commit()
    db.refresh(new_claim)
    return {"message": "PDF processed successfully", "claim": claim_response(new_claim)}
