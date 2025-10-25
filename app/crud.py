from sqlalchemy.orm import Session
from . import models
from datetime import datetime
from typing import Optional


def get_all_countries(db: Session, region: Optional[str] = None, currency: Optional[str] = None, sort: Optional[str] = None):
    q = db.query(models.Country)
    if region:
        q = q.filter(models.Country.region == region)
    if currency:
        q = q.filter(models.Country.currency_code == currency)
    if sort == "gdp_desc":
        q = q.order_by(models.Country.estimated_gdp.desc())
    return q.all()


def get_country_by_name(db: Session, name: str):
    return db.query(models.Country).filter(models.Country.name.ilike(name)).first()


def delete_country_by_name(db: Session, name: str):
    country = db.query(models.Country).filter(models.Country.name.ilike(name)).first()
    if not country:
        return False
    db.delete(country)
    db.commit()
    return True


def upsert_countries(db: Session, countries_data: list, last_refreshed_at: datetime):
    """
    countries_data: list of dicts matching Country model fields
    This runs in a single transaction (caller should manage rollback on failure)
    """
    for data in countries_data:
        existing = db.query(models.Country).filter(models.Country.name.ilike(data["name"])) .first()
        if existing:
            for k, v in data.items():
                setattr(existing, k, v)
        else:
            db.add(models.Country(**data))
    # update meta
    meta = db.query(models.Meta).filter(models.Meta.key == "last_refreshed_at").first()
    if meta:
        meta.value = last_refreshed_at.isoformat()
    else:
        db.add(models.Meta(key="last_refreshed_at", value=last_refreshed_at.isoformat()))
    db.commit()