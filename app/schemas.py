from pydantic import BaseModel, Field
from typing import List, Literal


class CitizenProfile(BaseModel):
    """
    Request schema for citizen eligibility check.
    """
    age: int = Field(..., ge=0, le=150, description="Age of the citizen")
    gender: Literal["male", "female", "other"] = Field(..., description="Gender of the citizen")
    state: str = Field(..., min_length=1, description="State of residence")
    income: float = Field(..., ge=0, description="Annual income in rupees")
    category: str = Field(..., description="Category (e.g., General, SC, ST, OBC, Farmer)")

    class Config:
        json_schema_extra = {
            "example": {
                "age": 45,
                "gender": "female",
                "state": "Karnataka",
                "income": 180000,
                "category": "General"
            }
        }


class EligibleScheme(BaseModel):
    """
    Schema for a single eligible scheme in the response.
    """
    name: str
    state: str
    benefit: str
    reason: str


class EligibilityResponse(BaseModel):
    """
    Response schema for eligibility check.
    """
    eligible_schemes: List[EligibleScheme]
    count: int

    class Config:
        json_schema_extra = {
            "example": {
                "eligible_schemes": [
                    {
                        "name": "Gruha Lakshmi Scheme",
                        "state": "Karnataka",
                        "benefit": "₹2000 per month",
                        "reason": "Income below limit and gender matches"
                    }
                ],
                "count": 1
            }
        }
