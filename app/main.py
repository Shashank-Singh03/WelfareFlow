from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db import get_db, engine
from app.models import Base
from app.schemas import CitizenProfile, EligibilityResponse
from app.services.eligibility import check_eligibility

# Create FastAPI application
app = FastAPI(
    title="Welfare Eligibility Engine",
    description="Deterministic eligibility checking for government welfare schemes",
    version="1.0.0"
)


@app.on_event("startup")
def startup_event():
    """
    Verify database connection on startup.
    """
    try:
        # Test connection
        with engine.connect() as connection:
            connection.execute("SELECT 1")
        print("✓ Database connection established")
    except Exception as e:
        print(f"✗ Database connection failed: {e}")
        raise


@app.get("/")
def root():
    """
    Health check endpoint.
    """
    return {
        "status": "online",
        "service": "Welfare Eligibility Engine",
        "version": "1.0.0"
    }


@app.post("/eligibility/check", response_model=EligibilityResponse)
def check_citizen_eligibility(
    citizen: CitizenProfile,
    db: Session = Depends(get_db)
):
    """
    Check eligibility for government welfare schemes.
    
    Given a citizen profile, returns all eligible schemes with reasoning.
    
    Eligibility is determined by:
    - State matching (or central schemes)
    - Age constraints (min/max)
    - Income limits
    - Gender requirements
    - Category requirements
    """
    try:
        # Call eligibility service
        eligible_schemes = check_eligibility(db, citizen)
        
        # Build response
        return EligibilityResponse(
            eligible_schemes=eligible_schemes,
            count=len(eligible_schemes)
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error checking eligibility: {str(e)}"
        )


@app.get("/health/db")
def database_health_check(db: Session = Depends(get_db)):
    """
    Verify database connectivity and scheme count.
    """
    try:
        from app.models import Scheme
        count = db.query(Scheme).count()
        return {
            "status": "healthy",
            "schemes_in_database": count
        }
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=f"Database unhealthy: {str(e)}"
        )
