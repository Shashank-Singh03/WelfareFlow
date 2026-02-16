from sqlalchemy import Column, Integer, String, Numeric, Date, Text
from app.db import Base


class Scheme(Base):
    """
    SQLAlchemy model for the schemes table.
    Mirrors the PostgreSQL table structure created in Part 2.
    """
    __tablename__ = "schemes"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(Text, nullable=False)
    state = Column(Text, nullable=False)
    category_scope = Column(Text, nullable=True)
    min_age = Column(Integer, nullable=True)
    max_age = Column(Integer, nullable=True)
    max_income = Column(Numeric, nullable=True)
    gender_constraint = Column(Text, nullable=True)
    benefit_type = Column(Text, nullable=True)
    benefit_value = Column(Text, nullable=True)
    application_mode = Column(Text, nullable=True)
    source_url = Column(Text, nullable=True)
    last_verified_at = Column(Date, nullable=True)
