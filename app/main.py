from fastapi import FastAPI, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from . import models, crud, schemas
from .database import SessionLocal, engine
from .utils import fetch_countries, fetch_rates, extract_currency_code, compute_estimated_gdp, generate_summary_image
from datetime import datetime, timezone
import os

models.Base.metadata.create_all(bind=engine)

app = FastAPI()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post("/countries/refresh")
def refresh_countries(db: Session = Depends(get_db)):
    # Step 1: fetch both external APIs first. If either fails, return 503 and do not modify DB
    try:
        countries_raw = fetch_countries()
    except Exception as e:
        raise HTTPException(status_code=503, detail={"error": "External data source unavailable", "details": "Could not fetch data from Countries API"})
    try:
        rates = fetch_rates()
    except Exception as e:
        raise HTTPException(status_code=503, detail={"error": "External data source unavailable", "details": "Could not fetch data from Exchange Rates API"})

    processed = []
    now = datetime.now(timezone.utc)
    for c in countries_raw:
        name = c.get("name")
        capital = c.get("capital")
        region = c.get("region")
        population = c.get("population")
        flag = c.get("flag")
        currency_code = extract_currency_code(c)
        exchange_rate = None
        estimated_gdp = None

        if currency_code:
            # Rates are relative to USD. The API returns USD rates where 1 USD = rates["NGN"] ...
            # The user expectations: match currency -> rate (e.g., NGN -> 1600). We will look up rates[currency_code]
            exchange_rate = rates.get(currency_code)
            if exchange_rate is not None and population is not None:
                estimated_gdp = compute_estimated_gdp(population, exchange_rate)
        else:
            # currency_code is None per spec; set estimated_gdp = 0
            estimated_gdp = 0.0

        processed.append({
            "name": name,
            "capital": capital,
            "region": region,
            "population": population or 0,
            "currency_code": currency_code,
            "exchange_rate": exchange_rate,
            "estimated_gdp": estimated_gdp,
            "flag_url": flag,
            "last_refreshed_at": now,
        })

    # If we reach here both external APIs succeeded. Persist in DB in one transaction.
    try:
        crud.upsert_countries(db, processed, now)
    except Exception as e:
        raise HTTPException(status_code=500, detail={"error": "Internal server error"})

    # Generate summary image
    # Re-query top5
    all_countries = db.query(models.Country).filter(models.Country.estimated_gdp != None).order_by(models.Country.estimated_gdp.desc()).limit(5).all()
    top5 = [ {"name": c.name, "estimated_gdp": (c.estimated_gdp or 0)} for c in all_countries ]
    total = db.query(models.Country).count()
    image_path = generate_summary_image(total, top5, now.isoformat(), path="app/cache/summary.png")

    return {"status": "ok", "total_countries": total, "last_refreshed_at": now.isoformat(), "image": image_path}


@app.get("/countries", response_model=list[schemas.CountryOut])
def list_countries(region: str | None = Query(None), currency: str | None = Query(None), sort: str | None = Query(None), db: Session = Depends(get_db)):
    countries = crud.get_all_countries(db, region=region, currency=currency, sort=sort)
    return countries


@app.get("/countries/image")
def get_summary_image():
    path = "app/cache/summary.png"
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail={"error": "Summary image not found"})
    from fastapi.responses import FileResponse
    return FileResponse(path, media_type="image/png")


@app.get("/countries/{name}")
def get_country(name: str, db: Session = Depends(get_db)):
    c = crud.get_country_by_name(db, name)
    if not c:
        raise HTTPException(status_code=404, detail={"error": "Country not found"})
    return c


@app.delete("/countries/{name}")
def delete_country(name: str, db: Session = Depends(get_db)):
    ok = crud.delete_country_by_name(db, name)
    if not ok:
        raise HTTPException(status_code=404, detail={"error": "Country not found"})
    return {"status": "deleted"}


@app.get("/status")
def status(db: Session = Depends(get_db)):
    total = db.query(models.Country).count()
    meta = db.query(models.Meta).filter(models.Meta.key == "last_refreshed_at").first()
    last = meta.value if meta else None
    return {"total_countries": total, "last_refreshed_at": last}