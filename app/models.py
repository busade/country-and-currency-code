from sqlalchemy import Column, Integer, String, Float, DateTime, func, Text
from sqlalchemy.sql import expression
from sqlalchemy.types import DateTime as DateTimeType
from .database import Base

class Country(Base):
    __tablename__ = "countries"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), unique=True, index=True, nullable=False)
    capital = Column(String(200), nullable=True)
    region = Column(String(100), nullable=True)
    population = Column(Integer, nullable=False)
    currency_code = Column(String(10), nullable=True)
    exchange_rate = Column(Float, nullable=True)
    estimated_gdp = Column(Float, nullable=True)
    flag_url = Column(Text, nullable=True)
    last_refreshed_at = Column(DateTime(timezone=True), nullable=True)

class Meta(Base):
    __tablename__ = "meta"
    key = Column(String(100), primary_key=True, index=True)
    value = Column(String(500), nullable=True)