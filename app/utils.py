import requests
import random
from datetime import datetime, timezone
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont
import os

COUNTRIES_API = "https://restcountries.com/v2/all?fields=name,capital,region,population,flag,currencies"
RATES_API = "https://open.er-api.com/v6/latest/USD"


def fetch_countries():
    r = requests.get(COUNTRIES_API, timeout=15)
    r.raise_for_status()
    return r.json()


def fetch_rates():
    r = requests.get(RATES_API, timeout=15)
    r.raise_for_status()
    data = r.json()
    # rates present under data['rates'] per API
    return data.get("rates", {})


def extract_currency_code(country_item):
    currencies = country_item.get("currencies") or []
    if not currencies:
        return None
    # currencies is a list of objects, take first and its code
    first = currencies[0]
    return first.get("code")


def compute_estimated_gdp(population, exchange_rate):
    if population is None:
        return None
    if exchange_rate is None or exchange_rate == 0:
        return None
    multiplier = random.randint(1000, 2000)
    return float(population * multiplier / exchange_rate)


def generate_summary_image(total, top5, timestamp_iso, path="app/cache/summary.png"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    width, height = 1000, 600
    img = Image.new("RGB", (width, height), color=(255,255,255))
    d = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("arial.ttf", 20)
    except Exception:
        font = ImageFont.load_default()
    y = 30
    d.text((30, y), f"Countries Summary", font=font, fill=(0,0,0)); y += 40
    d.text((30, y), f"Total countries: {total}", font=font, fill=(0,0,0)); y += 30
    d.text((30, y), f"Last refreshed: {timestamp_iso}", font=font, fill=(0,0,0)); y += 40
    d.text((30, y), "Top 5 countries by estimated GDP:", font=font, fill=(0,0,0)); y += 30
    for i, c in enumerate(top5, start=1):
        line = f"{i}. {c['name']} — estimated_gdp: {c['estimated_gdp']:.2f}"
        d.text((50, y), line, font=font, fill=(0,0,0))
        y += 25
    img.save(path)
    return path