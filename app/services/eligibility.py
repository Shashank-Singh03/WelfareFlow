from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from app.models import Scheme
from app.schemas import CitizenProfile, EligibleScheme
from typing import List


def check_eligibility(db: Session, citizen: CitizenProfile) -> List[EligibleScheme]:
    """
    Deterministic eligibility check using database query filters.
    
    A scheme is eligible if ALL these conditions are met:
    1. State matches citizen's state OR scheme is "All India" (Central)
    2. Age satisfies min_age/max_age bounds (NULL means no limit)
    3. Income <= max_income (NULL means no limit)
    4. Gender constraint matches or is NULL
    5. Category scope matches or is NULL/All
    """
    
    # Build query with all eligibility filters
    query = db.query(Scheme)
    
    # Filter 1: State matching (case-insensitive)
    query = query.filter(
        or_(
            Scheme.state.ilike(citizen.state),
            Scheme.state.ilike("All India")
        )
    )
    
    # Filter 2: Age constraints
    # min_age: if set, citizen age must be >= min_age
    # max_age: if set, citizen age must be <= max_age
    query = query.filter(
        and_(
            or_(Scheme.min_age.is_(None), Scheme.min_age <= citizen.age),
            or_(Scheme.max_age.is_(None), Scheme.max_age >= citizen.age)
        )
    )
    
    # Filter 3: Income constraint
    query = query.filter(
        or_(
            Scheme.max_income.is_(None),
            Scheme.max_income >= citizen.income
        )
    )
    
    # Filter 4: Gender constraint (case-insensitive match or NULL)
    query = query.filter(
        or_(
            Scheme.gender_constraint.is_(None),
            Scheme.gender_constraint.ilike(citizen.gender)
        )
    )
    
    # Execute query
    eligible_schemes_db = query.all()
    
    # Filter 5: Category scope (application-level filter for flexible matching)
    # This is done after DB query to allow partial matching logic
    eligible_schemes = []
    for scheme in eligible_schemes_db:
        if _matches_category(scheme.category_scope, citizen.category):
            reason = _build_reason(scheme, citizen)
            eligible_schemes.append(
                EligibleScheme(
                    name=scheme.name,
                    state=scheme.state,
                    benefit=scheme.benefit_value or "N/A",
                    reason=reason
                )
            )
    
    return eligible_schemes


def _matches_category(scheme_category: str, citizen_category: str) -> bool:
    """
    Check if citizen's category matches scheme's category scope.
    - NULL or empty scheme category means scheme is for all categories
    - "All" means scheme is for all categories
    - Otherwise, check if citizen category contains scheme category (case-insensitive)
    """
    if not scheme_category or scheme_category.strip() == "":
        return True
    
    if scheme_category.lower() == "all":
        return True
    
    # Flexible matching: check if scheme category appears in citizen category
    # This handles cases like "Landholding farmers" matching "Farmer"
    return (
        scheme_category.lower() in citizen_category.lower() or
        citizen_category.lower() in scheme_category.lower()
    )


def _build_reason(scheme: Scheme, citizen: CitizenProfile) -> str:
    """
    Build deterministic, human-readable reason string.
    Lists all matching criteria.
    """
    reasons = []
    
    # State match
    if scheme.state.lower() == "all india":
        reasons.append("Central scheme available nationwide")
    else:
        reasons.append(f"State matches ({citizen.state})")
    
    # Age match
    if scheme.min_age is not None and scheme.max_age is not None:
        reasons.append(f"Age within eligible range ({scheme.min_age}-{scheme.max_age})")
    elif scheme.min_age is not None:
        reasons.append(f"Age above minimum ({scheme.min_age}+)")
    elif scheme.max_age is not None:
        reasons.append(f"Age below maximum (up to {scheme.max_age})")
    else:
        reasons.append("No age restriction")
    
    # Income match
    if scheme.max_income is not None:
        reasons.append(f"Income below limit (₹{scheme.max_income:,.0f})")
    else:
        reasons.append("No income restriction")
    
    # Gender match
    if scheme.gender_constraint:
        reasons.append(f"Gender matches ({scheme.gender_constraint})")
    
    # Category match
    if scheme.category_scope and scheme.category_scope.lower() != "all":
        reasons.append(f"Category eligible ({scheme.category_scope})")
    
    return " and ".join(reasons)
