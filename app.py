"""
Chathura Kadapa - The Real Travel Adventure  (v2 - premium UI)
A complete tourist-guide web app built with Streamlit.

Run:   streamlit run app.py
Pages: Home | Places | Facilities | Booking | Contact Us   (+ Admin at ?admin=1)

Everything you will want to edit later (brand, contact details, places,
packages, prices, vehicles, add-ons) lives in the CONFIG / DATA section at the
top of this file, so migrating to Flask / Django / Next.js later only means
moving that data + the pure functions (calc_quote, validators, save_row).
"""

from __future__ import annotations

import base64
import csv
import math
import os
import html as _html
import random
import re
import urllib.parse
from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd
import streamlit as st

# ════════════════════════════════════════════════════════════════════════════
# 1. CONFIG  (edit these)
# ════════════════════════════════════════════════════════════════════════════
BRAND = "Chathura Kadapa"
TAGLINE = "The Real Travel Adventure"

CONTACT = {
    "phone": "+91 90000 00000",              # TODO: put the real number
    "whatsapp": "919000000000",              # country code + number, no "+"
    "email": "hello@chathurakadapa.example",  # TODO: put the real email
    "address": "Kadapa (Cuddapah), Andhra Pradesh 516001, India",
    "hours": "Every day, 7:00 AM - 9:00 PM IST",
    "instagram": "https://instagram.com/",   # TODO
    "youtube": "https://youtube.com/",       # TODO
    "facebook": "https://facebook.com/",     # TODO
}
LANGUAGES = ["Telugu", "English", "Hindi"]
KADAPA_LAT, KADAPA_LON = 14.4673, 78.8242

DATA_DIR = Path(__file__).parent / "data"
BOOKINGS_CSV = DATA_DIR / "bookings.csv"
MESSAGES_CSV = DATA_DIR / "messages.csv"
ASSETS = Path(__file__).parent / "assets"
# Admin dashboard password: set env var CK_ADMIN_PASSWORD (or .streamlit/secrets.toml admin_password)
DEFAULT_ADMIN_PASSWORD = "change-me"
STATUSES = ["Received", "Contacted", "Confirmed", "Advance paid", "Completed", "Cancelled"]

PAGES = ["🏠 Home", "🗺️ Places", "🛎️ Facilities", "📅 Booking", "✉️ Contact Us"]
PG_HOME, PG_PLACES, PG_FAC, PG_BOOK, PG_CONTACT = PAGES

# ════════════════════════════════════════════════════════════════════════════
# 2. DATA  (edit these)
# ════════════════════════════════════════════════════════════════════════════
# Distances / coordinates are approximate - verify before publishing.
PLACES = [
    {
        "name": "Gandikota",
        "emoji": "🏜️",
        "category": "Adventure",
        "tagline": "The Grand Canyon of India",
        "desc": "A dramatic red-sandstone gorge carved by the Penna river, "
                "with a 12th-century hill fort perched on the rim. Sunrise "
                "and sunset over the canyon are unforgettable.",
        "highlights": ["Penna river gorge viewpoint", "Madhavaraya & Ranganatha temples",
                       "Jama Masjid inside the fort", "Sunrise / sunset photography",
                       "Camping under the stars"],
        "best_time": "Oct - Feb",
        "duration": "1 - 2 days",
        "distance_km": 90,
        "tips": "Carry water and a hat, wear sturdy shoes, and reach the viewpoint "
                "30 minutes before sunrise.",
        "grad": "linear-gradient(135deg,#c8553d 0%,#f08a24 55%,#f7c873 100%)",
        "lat": 14.8153, "lon": 78.2830,
    },
    {
        "name": "Vontimitta Kodandarama Temple",
        "emoji": "🛕",
        "category": "Spiritual",
        "tagline": "A Vijayanagara-era jewel for Lord Rama",
        "desc": "A grand 16th-century temple with soaring gopurams and finely "
                "carved pillars. Famous for its Sri Rama Navami celebrations "
                "and the unusual absence of Hanuman beside Rama.",
        "highlights": ["Intricate Vijayanagara sculpture", "Large temple tank",
                       "Sri Rama Navami festival", "Peaceful evening aarti"],
        "best_time": "Oct - Mar",
        "duration": "2 - 3 hours",
        "distance_km": 25,
        "tips": "Dress modestly. Festival days are crowded - start early.",
        "grad": "linear-gradient(135deg,#7b2d26 0%,#c8553d 60%,#f0a35e 100%)",
        "lat": 14.4086, "lon": 79.0536,
    },
    {
        "name": "Pushpagiri Temple Complex",
        "emoji": "⛰️",
        "category": "History",
        "tagline": "Ancient shrines on the banks of the Penna",
        "desc": "A cluster of Shaiva and Vaishnava temples beside the Penna, "
                "known for centuries-old stone carvings and a serene riverside "
                "setting just outside Kadapa.",
        "highlights": ["Chennakesava & Vaidyanatheswara temples", "Detailed stone sculpture",
                       "Riverside walks", "Quiet photography spots"],
        "best_time": "Oct - Feb",
        "duration": "2 hours",
        "distance_km": 15,
        "tips": "Combine with Devuni Kadapa for a half-day temple trail.",
        "grad": "linear-gradient(135deg,#1b5e57 0%,#2a9d8f 60%,#a8dadc 100%)",
        "lat": 14.5090, "lon": 78.8160,
    },
    {
        "name": "Devuni Kadapa",
        "emoji": "🙏",
        "category": "Spiritual",
        "tagline": "The traditional doorway to Tirumala",
        "desc": "The historic Lakshmi Venkateswara Swamy temple, where pilgrims "
                "have long paused for darshan before climbing to Tirumala - "
                "hence the name 'God's threshold'.",
        "highlights": ["Lakshmi Venkateswara Swamy temple", "Old pilgrim route heritage",
                       "Temple architecture", "Local prasadam"],
        "best_time": "All year",
        "duration": "1 - 2 hours",
        "distance_km": 3,
        "tips": "Weekday mornings are the calmest time to visit.",
        "grad": "linear-gradient(135deg,#3d348b 0%,#7678ed 60%,#f7b801 100%)",
        "lat": 14.4833, "lon": 78.8333,
    },
    {
        "name": "Ameen Peer Dargah (Peddadargah)",
        "emoji": "🕌",
        "category": "Spiritual",
        "tagline": "A shrine of unity, music and devotion",
        "desc": "One of South India's best-known dargahs, drawing people of "
                "every faith. The annual Urs festival fills the city with "
                "qawwali, lights and community meals.",
        "highlights": ["Annual Urs festival", "Evening qawwali (festival season)",
                       "Interfaith atmosphere", "Old-city street food nearby"],
        "best_time": "All year (Urs for festival feel)",
        "duration": "1 - 2 hours",
        "distance_km": 2,
        "tips": "Cover your head, remove footwear, and keep phones silent inside.",
        "grad": "linear-gradient(135deg,#14532d 0%,#16a34a 60%,#bbf7d0 100%)",
        "lat": 14.4660, "lon": 78.8230,
    },
    {
        "name": "Siddavatam Fort",
        "emoji": "🏰",
        "category": "History",
        "tagline": "A riverside fort with an ancient banyan",
        "desc": "A historic fort and temple site on the Penna, known for the "
                "Siddheswara Swamy temple and a sprawling old banyan tree "
                "that locals say has watched over the town for centuries.",
        "highlights": ["Fort ramparts & gateways", "Siddheswara Swamy temple",
                       "Giant banyan tree", "Penna river views"],
        "best_time": "Oct - Feb",
        "duration": "2 - 3 hours",
        "distance_km": 25,
        "tips": "Wear walking shoes - some stretches are uneven.",
        "grad": "linear-gradient(135deg,#44403c 0%,#a16207 60%,#fde68a 100%)",
        "lat": 14.4800, "lon": 79.0000,
    },
    {
        "name": "Mylavaram Dam",
        "emoji": "🌅",
        "category": "Nature",
        "tagline": "Calm waters and wide skies",
        "desc": "A scenic reservoir on the Penna river - a relaxed stop for "
                "sunset views, birdwatching and a picnic away from the city.",
        "highlights": ["Reservoir sunset views", "Birdwatching", "Picnic spots",
                       "Easy add-on to the Gandikota route"],
        "best_time": "Jul - Feb (after the rains)",
        "duration": "1 - 2 hours",
        "distance_km": 70,
        "tips": "Best after the monsoon when the reservoir is fuller.",
        "grad": "linear-gradient(135deg,#0c4a6e 0%,#0ea5e9 60%,#fde68a 100%)",
        "lat": 14.7500, "lon": 78.4500,
    },
    {
        "name": "Brahmamgari Matham",
        "emoji": "📜",
        "category": "Spiritual",
        "tagline": "Seat of the saint-poet Veerabrahmendra Swami",
        "desc": "The sacred site linked to Pothuluri Veerabrahmendra Swami, "
                "the 17th-century seer remembered for his Kalagnanam "
                "prophecies. A quiet place of pilgrimage and reflection.",
        "highlights": ["Samadhi shrine", "Kalagnanam heritage", "Annual aradhana",
                       "Peaceful village setting"],
        "best_time": "Oct - Mar",
        "duration": "2 hours",
        "distance_km": 65,
        "tips": "Check festival dates - the matham gets very busy then.",
        "grad": "linear-gradient(135deg,#78350f 0%,#d97706 60%,#fef3c7 100%)",
        "lat": 14.9300, "lon": 78.9000,
    },
]
CATEGORIES = sorted({p["category"] for p in PLACES})

# Sample prices in INR per person (stay + meals + guide). Transport is separate.
PACKAGES = [
    {
        "id": "heritage-1d", "name": "Kadapa Heritage Day", "emoji": "🏛️",
        "days": 1, "nights": 0, "price": 1499,
        "blurb": "A relaxed city-and-temples day with a local guide.",
        "places": ["Devuni Kadapa", "Ameen Peer Dargah (Peddadargah)", "Pushpagiri Temple Complex"],
        "itinerary": [
            ("Day 1", "Morning darshan at Devuni Kadapa → Pushpagiri temples by the Penna → "
                      "lunch of Rayalaseema specials → evening at Ameen Peer Dargah."),
        ],
        "tag": "Great for families",
    },
    {
        "id": "gandikota-2d", "name": "Gandikota Canyon Weekender", "emoji": "🏜️",
        "days": 2, "nights": 1, "price": 3999,
        "blurb": "Sunset, stargazing, sunrise - the canyon at its best.",
        "places": ["Gandikota", "Mylavaram Dam"],
        "itinerary": [
            ("Day 1", "Drive to Gandikota via Mylavaram Dam → fort & temples walk → "
                      "sunset at the gorge → bonfire dinner & stargazing."),
            ("Day 2", "Sunrise at the canyon viewpoint → breakfast → boating / free time "
                      "→ return to Kadapa."),
        ],
        "tag": "Most popular",
    },
    {
        "id": "temple-2d", "name": "Temple & Fort Trail", "emoji": "🛕",
        "days": 2, "nights": 1, "price": 3499,
        "blurb": "Vijayanagara art, riverside forts and quiet shrines.",
        "places": ["Vontimitta Kodandarama Temple", "Siddavatam Fort",
                   "Pushpagiri Temple Complex", "Devuni Kadapa"],
        "itinerary": [
            ("Day 1", "Devuni Kadapa → Pushpagiri → overnight in Kadapa."),
            ("Day 2", "Vontimitta Kodandarama Temple → Siddavatam Fort & banyan → return."),
        ],
        "tag": "History lovers",
    },
    {
        "id": "grand-3d", "name": "Kadapa Grand Circuit", "emoji": "🧭",
        "days": 3, "nights": 2, "price": 5999,
        "blurb": "Canyon, culture and spirituality in one unhurried loop.",
        "places": ["Gandikota", "Vontimitta Kodandarama Temple", "Pushpagiri Temple Complex",
                   "Devuni Kadapa", "Ameen Peer Dargah (Peddadargah)"],
        "itinerary": [
            ("Day 1", "Kadapa city temples & dargah → Pushpagiri → evening free."),
            ("Day 2", "Drive to Gandikota → fort walk → sunset at the gorge → bonfire dinner."),
            ("Day 3", "Sunrise canyon walk → Vontimitta Kodandarama Temple on the way back."),
        ],
        "tag": "Best value",
    },
]
CUSTOM = "✨ Custom trip - pick your own places"
CUSTOM_RATE_PER_PERSON_DAY = 2200

STAY_LEVELS = {  # extra INR per person per night on top of the package (Standard is included)
    "Standard (clean & comfortable)": 0,
    "Comfort (AC rooms, better location)": 600,
    "Premium (best available hotel / resort)": 1500,
}
VEHICLES = {  # INR per day for the whole group
    "Sedan / Hatchback - up to 4": {"cap": 4, "per_day": 3000},
    "SUV / Innova - up to 7": {"cap": 7, "per_day": 4500},
    "Tempo Traveller - up to 12": {"cap": 12, "per_day": 7000},
    "Mini Bus - up to 20": {"cap": 20, "per_day": 11000},
    "I'll arrange my own transport": {"cap": 999, "per_day": 0},
}
ADDONS = {  # name: (price, per_person?)
    "📸 Professional photographer (1 day)": (2500, False),
    "🎥 Drone video shoot": (3000, False),
    "⛺ Canyon camping tent": (1200, True),
    "🔥 Bonfire & BBQ night": (800, True),
    "🚉 Railway / bus station pickup & drop": (800, False),
}
CHILD_DISCOUNT = 0.5  # children 5-12 pay 50%, under 5 free


def group_discount(n_people: int) -> float:
    if n_people >= 10:
        return 0.10
    if n_people >= 6:
        return 0.05
    return 0.0


FACILITIES_DATA = [
    ("🚗", "Comfortable Transport", "Sedans, SUVs, Tempo Travellers and mini buses with experienced local drivers who know every road to Gandikota and back."),
    ("🏨", "Handpicked Stays", "From clean budget lodges to AC comfort rooms and premium resorts - all personally checked, with canyon-view options at Gandikota."),
    ("🍛", "Authentic Local Food", "Rayalaseema flavours: ragi sangati with natu kodi curry, jonna rotte, pulihora and fresh filter coffee - veg and non-veg options."),
    ("🧑‍🏫", "Local Expert Guide", "Chathura personally leads or assigns trained local guides who tell the stories behind every fort, temple and viewpoint."),
    ("📸", "Photo & Drone Shoots", "Golden-hour spots, a professional photographer and optional drone video to take the trip home with you."),
    ("⛺", "Camping & Bonfire", "Canyon-side camping, bonfire nights, BBQ and stargazing at Gandikota - guided and supervised."),
    ("🛡️", "Safety & First Aid", "First-aid kit on every trip, safe-route planning, 24x7 phone support during travel, and safe-viewpoint briefings."),
    ("🗣️", "Multilingual Support", f"Guiding in {', '.join(LANGUAGES)} so every traveller and family member feels at home."),
    ("🧳", "Custom Itineraries", "Short on time? Love photography? Travelling with elders? Tell us - we design the trip around you."),
    ("♿", "Family & Senior Friendly", "Slow-paced options, minimal-walk routes, rest stops and vehicles with comfortable seating for elders and kids."),
    ("🌿", "Responsible Travel", "No-plastic water refills, litter pick-ups at viewpoints and support for local artisans and family-run eateries."),
    ("💳", "Easy Payments", "Pay a small advance to confirm; settle the rest by UPI, card or cash - clear, itemised quotes with no hidden charges."),
]

FAQ = [
    ("What is the best time to visit Kadapa?",
     "October to February is the most pleasant - cool mornings and clear skies. March to May is very hot, so we shift sightseeing to early morning and evening. June to September brings light-to-moderate rain and green landscapes."),
    ("How do I reach Kadapa?",
     "Kadapa has a railway station and bus services from Bengaluru, Chennai, Hyderabad and Tirupati. We can arrange pickup and drop from the station for a small fee."),
    ("Is Gandikota safe for families and kids?",
     "Yes, with basic care. Our guides brief everyone on safe viewpoints, keep kids away from unfenced edges and plan the day around heat and light."),
    ("How much advance do I need to pay?",
     "Usually 25% of the estimate confirms your dates. The rest is settled before or on the first day of the trip."),
    ("Can you customise the itinerary?",
     "Absolutely. Choose 'Custom trip' on the Booking page, pick your places and we will design the route, timing and stays."),
    ("What is your cancellation policy?",
     "Free rescheduling up to 7 days before the trip. Cancellations within 7 days may retain part of the advance to cover bookings already made."),
]

# ════════════════════════════════════════════════════════════════════════════
# 3. PURE LOGIC  (easy to port to any backend)
# ════════════════════════════════════════════════════════════════════════════
def place_by_name(name: str) -> dict | None:
    return next((p for p in PLACES if p["name"] == name), None)


def package_by_name(name: str) -> dict | None:
    return next((p for p in PACKAGES if p["name"] == name), None)


def inr(x: float) -> str:
    return "₹{:,.0f}".format(x)


def recommend_vehicle(n_people: int) -> str:
    for label, v in VEHICLES.items():
        if v["per_day"] > 0 and n_people <= v["cap"]:
            return label
    return list(VEHICLES)[-2]


def calc_quote(*, package: str, custom_days: int, adults: int, children: int,
               infants: int, stay: str, vehicle: str, addons: list[str]) -> dict:
    """Return an itemised estimate. All amounts in INR."""
    pkg = package_by_name(package)
    days = pkg["days"] if pkg else custom_days
    nights = pkg["nights"] if pkg else max(custom_days - 1, 0)
    per_person = pkg["price"] if pkg else CUSTOM_RATE_PER_PERSON_DAY * custom_days
    paying_units = adults + children * CHILD_DISCOUNT          # infants free
    n_people = adults + children + infants

    items: list[tuple[str, float]] = []
    base = per_person * paying_units
    items.append((f"Trip: {pkg['name'] if pkg else 'Custom trip'} "
                  f"({adults} adult{'s' if adults != 1 else ''}"
                  f"{f', {children} child' if children else ''}"
                  f"{f', {infants} infant' if infants else ''})", base))

    stay_extra = STAY_LEVELS.get(stay, 0) * paying_units * nights
    if stay_extra:
        items.append((f"Stay upgrade: {stay.split(' (')[0]} × {nights} night(s)", stay_extra))

    v = VEHICLES.get(vehicle, {"per_day": 0, "cap": 999})
    veh = v["per_day"] * days
    if veh:
        items.append((f"Vehicle: {vehicle.split(' - ')[0]} × {days} day(s)", veh))

    for a in addons:
        price, per_person_flag = ADDONS[a]
        amt = price * (n_people - infants if per_person_flag else 1)
        items.append((a, amt))

    subtotal = sum(x for _, x in items)
    disc_pct = group_discount(n_people)
    discount = round(subtotal * disc_pct)
    if discount:
        items.append((f"Group discount ({int(disc_pct * 100)}%)", -discount))
    total = subtotal - discount
    return {
        "items": items, "subtotal": subtotal, "discount": discount, "total": total,
        "advance": round(total * 0.25), "days": days, "nights": nights,
        "n_people": n_people, "over_capacity": n_people > v["cap"],
    }


PHONE_RE = re.compile(r"^(\+?91[\s-]?)?[6-9]\d{9}$")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def valid_phone(s: str) -> bool:
    return bool(PHONE_RE.match(s.strip().replace(" ", "")))


def valid_email(s: str) -> bool:
    return bool(EMAIL_RE.match(s.strip()))


def new_booking_id() -> str:
    return f"CKA-{datetime.now():%y%m%d}-{random.randint(1000, 9999)}"


def save_row(path: Path, row: dict) -> None:
    """Append a dict as a CSV row (creates the file + header on first use).
    Swap this one function for a DB insert when you migrate."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    new = not path.exists()
    with path.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(row))
        if new:
            w.writeheader()
        w.writerow(row)


def haversine_km(a: tuple, b: tuple) -> float:
    lat1, lon1, lat2, lon2 = map(math.radians, (*a, *b))
    d = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(d)) * 1.3   # x1.3 ~ road winding factor


def hours_of(duration: str) -> float:
    """'1 - 2 days' -> 10, '2 - 3 hours' -> 3, '2 hours' -> 2 (rough on-site time)."""
    nums = [float(n) for n in re.findall(r"\d+(?:\.\d+)?", duration)] or [2]
    top = max(nums)
    return min(top * 5, 10) if "day" in duration else top


def plan_route(place_names: list[str], days: int) -> list[dict]:
    """Greedy nearest-neighbour route from Kadapa, split into days of ~9 travel+visit hours."""
    left = [place_by_name(n) for n in place_names if place_by_name(n)]
    here, route = (KADAPA_LAT, KADAPA_LON), []
    while left:
        nxt = min(left, key=lambda p: haversine_km(here, (p["lat"], p["lon"])))
        km = haversine_km(here, (nxt["lat"], nxt["lon"]))
        route.append({"place": nxt, "km": km, "hours": km / 45 + hours_of(nxt["duration"])})
        here = (nxt["lat"], nxt["lon"])
        left.remove(nxt)
    budget = 9.0
    day, used = 1, 0.0
    for stop in route:
        if used and used + stop["hours"] > budget and day < max(days, 1):
            day, used = day + 1, 0.0
        stop["day"], used = day, used + stop["hours"]
    return route


def load_messages() -> pd.DataFrame:
    if MESSAGES_CSV.exists():
        return pd.read_csv(MESSAGES_CSV, dtype=str).fillna("")
    return pd.DataFrame()


def load_bookings() -> pd.DataFrame:
    if BOOKINGS_CSV.exists():
        return pd.read_csv(BOOKINGS_CSV, dtype=str).fillna("")
    return pd.DataFrame()


# ════════════════════════════════════════════════════════════════════════════
# 4. BRAND ASSETS + STYLING
# ════════════════════════════════════════════════════════════════════════════
def _svg_uri(name: str) -> str:
    p = ASSETS / name
    if not p.exists():
        return ""
    return "data:image/svg+xml;base64," + base64.b64encode(p.read_bytes()).decode()


LOGO_MARK = _svg_uri("logo_mark.svg")
LOGO_FULL = _svg_uri("logo_full.svg")
LOGO_WHITE = _svg_uri("logo_full_white.svg")
LOGO_BADGE = _svg_uri("logo_badge.svg") or LOGO_MARK
FAVICON = str(ASSETS / "logo_mark.png") if (ASSETS / "logo_mark.png").exists() else "🧭"

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,600;0,700;0,800;1,700&family=Poppins:wght@300;400;500;600;700&display=swap');

:root{
  --forest:#0b2f30; --forest2:#0f3d3e; --teal:#1b7f79; --teal-soft:#dcefeb;
  --saffron:#f08a24; --terra:#c8553d; --gold:#ffd58a;
  --sand:#fbf6ec; --ink:#16282a; --muted:#5f6e70; --line:rgba(15,61,62,.10);
  --glass:rgba(255,255,255,.72); --r:24px;
  --sh:0 1px 2px rgba(11,47,48,.04), 0 12px 32px rgba(11,47,48,.08);
  --sh-lg:0 2px 4px rgba(11,47,48,.05), 0 30px 60px rgba(11,47,48,.18);
  --grad-sun:linear-gradient(135deg,#ffb14a 0%,#f08a24 45%,#c8553d 100%);
  --grad-deep:linear-gradient(135deg,#0b2f30 0%,#0f3d3e 45%,#1b7f79 100%);
}
html, body, .stApp, [class*="css"]{ font-family:'Poppins',sans-serif; color:var(--ink); }
.stApp{ background:
   radial-gradient(1200px 600px at 110% -20%, rgba(240,138,36,.12), transparent 60%),
   radial-gradient(900px 600px at -20% 20%, rgba(27,127,121,.10), transparent 60%), var(--sand); }
#MainMenu, footer, header[data-testid="stHeader"]{ visibility:hidden; height:0; }
.block-container{ padding-top:.6rem !important; max-width:1240px; padding-bottom:2rem; }
h1,h2,h3,h4,.serif{ font-family:'Playfair Display',serif !important; color:var(--forest2); letter-spacing:-.01em; }
::selection{ background:var(--gold); }

@keyframes rise{ from{opacity:0; transform:translateY(18px)} to{opacity:1; transform:none} }
@keyframes floaty{ 0%,100%{transform:translateY(0)} 50%{transform:translateY(-10px)} }
@keyframes drift{ from{transform:translateX(0)} to{transform:translateX(-50%)} }
@keyframes glow{ 0%,100%{transform:scale(1);opacity:.9} 50%{transform:scale(1.08);opacity:1} }
@keyframes fly{ from{transform:translate(-10%,0)} to{transform:translate(120%,-30px)} }
.rise{ animation:rise .7s cubic-bezier(.2,.7,.2,1) both; }
.d1{animation-delay:.08s}.d2{animation-delay:.16s}.d3{animation-delay:.24s}.d4{animation-delay:.32s}

/* ---------- sticky glass nav ---------- */
.st-key-navbar{ position:sticky; top:.5rem; z-index:999; background:var(--glass); backdrop-filter:saturate(1.6) blur(14px);
  -webkit-backdrop-filter:saturate(1.6) blur(14px); border:1px solid rgba(255,255,255,.7); border-radius:22px;
  padding:.55rem .9rem; box-shadow:var(--sh); }
.navlogo img{ height:62px; display:block; }
.basket{ display:inline-flex; align-items:center; gap:.4rem; background:#fff; border:1px solid var(--line);
  padding:.35rem .8rem; border-radius:999px; font-size:.8rem; font-weight:600; color:var(--forest2); }
.basket b{ background:var(--terra); color:#fff; border-radius:999px; padding:0 .5rem; font-size:.72rem; }

div[data-testid="stRadio"] > div[role="radiogroup"]{ gap:.3rem; justify-content:center; flex-wrap:wrap; }
div[data-testid="stRadio"] label{ background:transparent; border:1px solid transparent; padding:.45rem 1rem; border-radius:999px;
  cursor:pointer; transition:all .2s ease; margin:0 !important; }
div[data-testid="stRadio"] label:hover{ background:rgba(240,138,36,.10); }
div[data-testid="stRadio"] label > div:first-child{ display:none; }
div[data-testid="stRadio"] label p{ margin:0; font-weight:600; font-size:.88rem; color:var(--forest2); }
div[data-testid="stRadio"] label:has(input:checked){ background:var(--grad-deep); box-shadow:0 6px 16px rgba(15,61,62,.25); }
div[data-testid="stRadio"] label:has(input:checked) p{ color:#fff; }

/* ---------- hero ---------- */
.hero{ position:relative; overflow:hidden; border-radius:34px; margin:1rem 0 1.2rem; color:#fff; min-height:560px;
  background:linear-gradient(180deg,#082526 0%,#0f3d3e 30%,#1b7f79 58%,#f0a35e 82%,#ffd58a 100%); box-shadow:var(--sh-lg); }
.hero .grain{ position:absolute; inset:0; z-index:1; opacity:.12; mix-blend-mode:overlay;
  background-image:radial-gradient(rgba(255,255,255,.6) 1px, transparent 1px); background-size:4px 4px; }
.hero .stars{ position:absolute; inset:0 0 50% 0; z-index:1; opacity:.55;
  background-image:radial-gradient(1.5px 1.5px at 10% 20%,#fff,transparent),radial-gradient(1px 1px at 30% 8%,#fff,transparent),
  radial-gradient(1.5px 1.5px at 55% 15%,#fff,transparent),radial-gradient(1px 1px at 72% 30%,#fff,transparent),
  radial-gradient(1px 1px at 88% 12%,#fff,transparent),radial-gradient(1.5px 1.5px at 42% 32%,#fff,transparent); }
.hero .sun{ position:absolute; right:36%; top:50%; width:210px; height:210px; border-radius:50%; z-index:1;
  background:radial-gradient(circle,#fff8e1 0%,#ffd58a 40%,rgba(255,177,74,.5) 60%,rgba(255,177,74,0) 72%); animation:glow 7s ease-in-out infinite; }
.hero .birds{ position:absolute; left:0; top:26%; z-index:2; width:100%; animation:fly 26s linear infinite; opacity:.7; }
.hero svg.land{ position:absolute; left:0; bottom:0; width:100%; height:52%; z-index:2; }
.hero .inner{ position:relative; z-index:3; padding:3.6rem 3.4rem 9rem; display:grid; grid-template-columns:1.25fr .85fr; gap:2rem; align-items:start; }
.eyebrow{ display:inline-flex; gap:.5rem; align-items:center; padding:.4rem 1rem; border-radius:999px; background:rgba(255,255,255,.12);
  border:1px solid rgba(255,255,255,.25); backdrop-filter:blur(8px); font-size:.74rem; letter-spacing:.16em; text-transform:uppercase; font-weight:600; }
.eyebrow i{ width:8px; height:8px; border-radius:50%; background:#4ade80; box-shadow:0 0 0 4px rgba(74,222,128,.25); }
.hero h1{ color:#fff !important; font-size:4rem; line-height:1.02; margin:1.1rem 0 1rem; font-weight:800; }
.hero h1 em{ font-style:italic; background:linear-gradient(90deg,#ffe3a8,#ffb14a); -webkit-background-clip:text; background-clip:text; color:transparent; }
.hero p.lead{ font-size:1.06rem; line-height:1.75; opacity:.92; max-width:560px; font-weight:300; }
.trust{ display:flex; gap:1.4rem; margin-top:1.6rem; flex-wrap:wrap; }
.trust div{ font-size:.8rem; opacity:.9; } .trust b{ display:block; font-family:'Playfair Display',serif; font-size:1.6rem; color:var(--gold); }
.glasscard{ background:rgba(255,255,255,.12); border:1px solid rgba(255,255,255,.28); backdrop-filter:blur(16px);
  -webkit-backdrop-filter:blur(16px); border-radius:24px; padding:1.3rem 1.3rem 1.1rem; box-shadow:0 20px 50px rgba(0,0,0,.18); animation:floaty 7s ease-in-out infinite; }
.glasscard h4{ color:#fff !important; margin:0 0 .8rem; font-size:1.15rem; }
.dep{ display:flex; align-items:center; gap:.8rem; padding:.6rem 0; border-top:1px solid rgba(255,255,255,.15); }
.dep .dt{ width:48px; text-align:center; background:rgba(255,255,255,.14); border-radius:12px; padding:.3rem 0; line-height:1.1; }
.dep .dt b{ display:block; font-size:1.15rem; } .dep .dt span{ font-size:.62rem; letter-spacing:.1em; text-transform:uppercase; }
.dep .tx{ flex:1; font-size:.86rem; } .dep .tx small{ display:block; opacity:.75; font-size:.74rem; }
.dep .sp{ font-size:.7rem; background:rgba(74,222,128,.22); color:#d1fae5; padding:.2rem .55rem; border-radius:999px; white-space:nowrap; }

/* ---------- marquee ---------- */
.marquee{ overflow:hidden; border-radius:999px; background:var(--grad-deep); color:#fff; padding:.75rem 0; margin:.4rem 0 1.4rem; box-shadow:var(--sh); }
.marquee .track{ display:flex; gap:2.6rem; width:max-content; animation:drift 38s linear infinite; }
.marquee span{ font-weight:500; font-size:.92rem; white-space:nowrap; opacity:.95; }
.marquee span:after{ content:"✦"; margin-left:2.6rem; color:var(--gold); }

/* ---------- page head ---------- */
.pagehead{ border-radius:30px; padding:2.6rem 2.8rem; margin:1rem 0 1.6rem; color:#fff; position:relative; overflow:hidden;
  background:var(--grad-deep); box-shadow:var(--sh-lg); }
.pagehead:before{ content:""; position:absolute; right:-80px; top:-80px; width:320px; height:320px; border-radius:50%;
  background:radial-gradient(circle,rgba(240,138,36,.6),transparent 70%); }
.pagehead:after{ content:""; position:absolute; right:40px; bottom:-40px; width:180px; height:180px; opacity:.16;
  background:var(--mark) center/contain no-repeat; }
.pagehead .crumb{ font-size:.75rem; letter-spacing:.16em; text-transform:uppercase; color:var(--gold); font-weight:600; }
.pagehead h1{ color:#fff !important; margin:.3rem 0 .4rem; font-size:2.8rem; position:relative; z-index:1; }
.pagehead p{ margin:0; opacity:.9; font-weight:300; max-width:640px; position:relative; z-index:1; }

/* ---------- sections ---------- */
.sec{ margin:3rem 0 1.2rem; }
.sec .kicker{ display:inline-flex; align-items:center; gap:.5rem; color:var(--terra); font-weight:600; letter-spacing:.18em; font-size:.74rem; text-transform:uppercase; }
.sec .kicker:before{ content:""; width:26px; height:2px; background:var(--saffron); border-radius:2px; }
.sec h2{ margin:.35rem 0 .35rem; font-size:2.35rem; }
.sec p{ color:var(--muted); max-width:660px; margin:0; line-height:1.7; }

.card{ background:#fff; border:1px solid var(--line); border-radius:var(--r); padding:1.5rem; height:100%;
  box-shadow:var(--sh); transition:transform .3s cubic-bezier(.2,.7,.2,1), box-shadow .3s; position:relative; overflow:hidden; }
.card:before{ content:""; position:absolute; inset:0 0 auto 0; height:4px; background:var(--grad-sun); transform:scaleX(0); transform-origin:left; transition:transform .35s; }
.card:hover{ transform:translateY(-6px); box-shadow:var(--sh-lg); } .card:hover:before{ transform:scaleX(1); }
.card .ico{ width:56px;height:56px;border-radius:18px;display:grid;place-items:center;font-size:1.65rem;margin-bottom:.9rem;
  background:linear-gradient(135deg,#e3f3ef,#fff1dc); }
.card h3{ font-size:1.2rem; margin:.1rem 0 .45rem; } .card p{ color:var(--muted); font-size:.9rem; line-height:1.68; margin:0; }

/* destination card */
.pcard{ background:#fff; border-radius:26px; overflow:hidden; box-shadow:var(--sh); border:1px solid var(--line);
  transition:transform .35s cubic-bezier(.2,.7,.2,1), box-shadow .35s; }
.pcard:hover{ transform:translateY(-8px); box-shadow:var(--sh-lg); }
.pcard .top{ height:200px; position:relative; overflow:hidden; }
.pcard .top svg{ position:absolute; inset:auto 0 0 0; width:100%; height:62%; }
.pcard .top .emo{ position:absolute; right:18px; bottom:16px; font-size:2.6rem; filter:drop-shadow(0 6px 12px rgba(0,0,0,.25)); transition:transform .4s; }
.pcard:hover .top .emo{ transform:scale(1.15) rotate(-6deg); }
.pcard .top .badge{ position:absolute; left:14px; top:14px; background:rgba(255,255,255,.95); color:var(--forest2);
  font-size:.68rem; font-weight:700; padding:.28rem .75rem; border-radius:999px; letter-spacing:.08em; text-transform:uppercase; }
.pcard .top .km{ position:absolute; right:14px; top:14px; background:rgba(0,0,0,.3); color:#fff; font-size:.72rem; padding:.28rem .75rem; border-radius:999px; backdrop-filter:blur(6px); }
.pcard .top .ttl{ position:absolute; left:18px; bottom:14px; color:#fff; z-index:2; }
.pcard .top .ttl h3{ color:#fff !important; margin:0; font-size:1.35rem; text-shadow:0 2px 12px rgba(0,0,0,.35); }
.pcard .top .ttl small{ font-size:.78rem; opacity:.95; }
.pcard .body{ padding:1rem 1.2rem 1.2rem; }
.pcard p{ color:var(--muted); font-size:.87rem; line-height:1.62; margin:0 0 .8rem; }
.meta{ display:flex; gap:.45rem; flex-wrap:wrap; }
.meta span{ background:var(--sand); border:1px solid var(--line); padding:.26rem .66rem; border-radius:999px; font-size:.74rem; font-weight:500; }

/* packages */
.pkg{ background:#fff; border:1px solid var(--line); border-radius:28px; padding:1.5rem 1.4rem; height:100%; box-shadow:var(--sh);
  position:relative; transition:transform .3s; }
.pkg:hover{ transform:translateY(-6px); }
.pkg.feat{ background:var(--grad-deep); color:#fff; border:0; box-shadow:var(--sh-lg); }
.pkg.feat h3,.pkg.feat .price{ color:#fff !important; } .pkg.feat .muted, .pkg.feat ul{ color:#cfe3e0 !important; }
.pkg .ribbon{ position:absolute; right:18px; top:-13px; background:var(--grad-sun); color:#fff; padding:.32rem .85rem; border-radius:999px;
  font-size:.68rem; font-weight:700; letter-spacing:.06em; box-shadow:0 8px 18px rgba(200,85,61,.35); }
.pkg .emo{ font-size:2.3rem; } .pkg h3{ margin:.35rem 0 .15rem; font-size:1.28rem; }
.pkg .dur{ color:var(--saffron); font-weight:600; font-size:.8rem; letter-spacing:.04em; }
.pkg .muted{ color:var(--muted); font-size:.86rem; margin:.45rem 0 0; line-height:1.6; }
.pkg .price{ font-family:'Playfair Display',serif; font-size:2.2rem; color:var(--forest2); margin:.7rem 0 0; font-weight:800; }
.pkg .price small{ font-family:'Poppins',sans-serif; font-size:.74rem; opacity:.7; font-weight:400; }
.pkg ul{ padding-left:0; list-style:none; color:var(--muted); font-size:.85rem; line-height:1.9; margin:.7rem 0 0; }
.pkg li:before{ content:"✓ "; color:var(--saffron); font-weight:700; }

/* steps */
.steps{ display:grid; grid-template-columns:repeat(4,1fr); gap:1.1rem; counter-reset:s; }
.step{ background:#fff; border:1px solid var(--line); border-radius:24px; padding:1.4rem; position:relative; box-shadow:var(--sh); }
.step .n{ width:42px;height:42px;border-radius:14px;display:grid;place-items:center; background:var(--grad-sun); color:#fff; font-weight:700; box-shadow:0 8px 18px rgba(240,138,36,.35); }
.step h4{ margin:.8rem 0 .3rem; } .step p{ margin:0; color:var(--muted); font-size:.86rem; line-height:1.6; }

/* seasons */
.season{ display:grid; grid-template-columns:repeat(3,1fr); gap:1.1rem; }
.season .s{ border-radius:24px; padding:1.4rem; color:#fff; box-shadow:var(--sh); position:relative; overflow:hidden; }
.season .s .big{ position:absolute; right:-6px; bottom:-18px; font-size:5.5rem; opacity:.22; }
.season .s h4{ color:#fff !important; margin:0 0 .3rem; } .season .s p{ margin:0; opacity:.95; font-size:.87rem; line-height:1.6; max-width:85%; }

/* split feature */
.split{ display:grid; grid-template-columns:1fr 1fr; gap:0; border-radius:32px; overflow:hidden; box-shadow:var(--sh-lg); margin-top:1rem; }
.split .l{ background:var(--grad-deep); color:#fff; padding:2.6rem; }
.split .l h2{ color:#fff !important; font-size:2.2rem; margin:.3rem 0 .8rem; }
.split .l p{ opacity:.9; line-height:1.8; font-weight:300; }
.split .r{ background:linear-gradient(160deg,#ffe3a8,#f0a35e 50%,#c8553d); display:grid; place-items:center; padding:2rem; }
.split .r img{ width:72%; max-width:300px; filter:drop-shadow(0 24px 40px rgba(0,0,0,.25)); animation:floaty 8s ease-in-out infinite; }
.quoteblk{ border-left:3px solid var(--gold); padding:.4rem 0 .4rem 1rem; margin-top:1.2rem; font-family:'Playfair Display',serif; font-style:italic; font-size:1.1rem; }

.cta{ margin:3rem 0 1rem; border-radius:32px; padding:3rem 2rem; text-align:center; color:#fff; position:relative; overflow:hidden;
  background:var(--grad-sun); box-shadow:var(--sh-lg); }
.cta:before{ content:""; position:absolute; left:-60px; bottom:-90px; width:300px; height:300px; border-radius:50%; background:rgba(255,255,255,.12); }
.cta:after{ content:""; position:absolute; right:-40px; top:-70px; width:220px; height:220px; border-radius:50%; background:rgba(255,255,255,.10); }
.cta h2{ color:#fff !important; margin:0 0 .5rem; font-size:2.5rem; position:relative; z-index:1; } .cta p{ margin:0; opacity:.95; position:relative; z-index:1; }

/* booking */
.stepper{ display:flex; gap:.5rem; margin:.2rem 0 1.2rem; }
.stepper .st{ flex:1; background:#fff; border:1px solid var(--line); border-radius:16px; padding:.7rem .9rem; font-size:.8rem; font-weight:600; color:var(--muted); display:flex; gap:.55rem; align-items:center; }
.stepper .st i{ font-style:normal; width:24px; height:24px; border-radius:50%; display:grid; place-items:center; background:var(--sand); font-size:.75rem; }
.stepper .st.done{ color:var(--forest2); border-color:rgba(27,127,121,.35); } .stepper .st.done i{ background:var(--teal); color:#fff; }
.bar{ height:6px; border-radius:6px; background:rgba(15,61,62,.08); overflow:hidden; margin-bottom:1rem; }
.bar div{ height:100%; background:var(--grad-sun); border-radius:6px; transition:width .5s; }
.quote{ background:#fff; border:1px solid var(--line); border-radius:26px; padding:1.4rem 1.5rem; box-shadow:var(--sh-lg); position:relative; overflow:hidden; }
.quote:before{ content:""; position:absolute; inset:0 0 auto 0; height:5px; background:var(--grad-sun); }
.quote .row{ display:flex; justify-content:space-between; gap:1rem; padding:.5rem 0; border-bottom:1px dashed var(--line); font-size:.86rem; }
.quote .row span:last-child{ font-weight:600; white-space:nowrap; } .quote .row.neg span:last-child{ color:#15803d; }
.quote .tot{ display:flex; justify-content:space-between; align-items:baseline; margin-top:.9rem; }
.quote .tot b{ font-family:'Playfair Display',serif; font-size:2.3rem; color:var(--forest2); }
.quote .adv{ background:var(--teal-soft); border-radius:14px; padding:.65rem .95rem; margin-top:.6rem; font-size:.85rem; color:var(--forest2); }
.timeline{ position:relative; margin:.4rem 0 0 .4rem; padding-left:1.4rem; border-left:2px dashed rgba(240,138,36,.5); }
.timeline .tl{ position:relative; margin-bottom:.9rem; } .timeline .tl:before{ content:""; position:absolute; left:-1.86rem; top:.25rem; width:14px; height:14px; border-radius:50%; background:var(--saffron); box-shadow:0 0 0 4px #fff3df; }
.timeline .tl b{ color:var(--forest2); } .timeline .tl small{ display:block; color:var(--muted); }
.timeline .day{ font-size:.7rem; font-weight:700; letter-spacing:.14em; color:var(--terra); text-transform:uppercase; margin:.4rem 0 .5rem -0.2rem; }

.ticket{ display:grid; grid-template-columns:1fr auto; background:#fff; border-radius:26px; overflow:hidden; box-shadow:var(--sh-lg); margin:.4rem 0 1rem; }
.ticket .main{ padding:1.5rem 1.8rem; border-right:2px dashed var(--line); position:relative; }
.ticket .main:before{ content:"🎉"; font-size:1.6rem; }
.ticket .id{ font-family:'Playfair Display',serif; font-size:2rem; color:var(--terra); font-weight:800; margin:.2rem 0; }
.ticket .stub{ background:var(--grad-deep); color:#fff; padding:1.5rem 1.8rem; display:grid; place-items:center; text-align:center; min-width:190px; }
.ticket .stub b{ font-family:'Playfair Display',serif; font-size:1.7rem; color:var(--gold); display:block; }

.infocard{ display:flex; gap:1rem; align-items:center; background:#fff; border:1px solid var(--line); border-radius:20px; padding:1rem 1.15rem; margin-bottom:.75rem; box-shadow:var(--sh); transition:transform .25s; }
.infocard:hover{ transform:translateX(4px); }
.infocard .i{ font-size:1.4rem; width:50px; height:50px; display:grid; place-items:center; border-radius:16px; background:var(--grad-deep); flex:none; }
.infocard b{ display:block; color:var(--forest2); font-size:.82rem; letter-spacing:.08em; text-transform:uppercase; }
.infocard span{ color:var(--ink); font-size:.92rem; }

.kpis{ display:grid; grid-template-columns:repeat(4,1fr); gap:1rem; margin:.4rem 0 1rem; }
.kpi{ background:#fff; border:1px solid var(--line); border-radius:22px; padding:1.1rem 1.2rem; box-shadow:var(--sh); }
.kpi span{ font-size:.75rem; color:var(--muted); letter-spacing:.08em; text-transform:uppercase; font-weight:600; }
.kpi b{ display:block; font-family:'Playfair Display',serif; font-size:2rem; color:var(--forest2); }

.footer{ margin-top:3.4rem; border-radius:32px; padding:2.6rem 2.6rem 1.4rem; color:#cfe3e0; background:linear-gradient(135deg,#061f20,#0b2f30 60%,#0f3d3e); position:relative; overflow:hidden; }
.footer:after{ content:""; position:absolute; right:-120px; top:-120px; width:360px; height:360px; border-radius:50%; background:radial-gradient(circle,rgba(240,138,36,.25),transparent 70%); }
.footer .grid{ display:grid; grid-template-columns:1.7fr 1fr 1fr 1.2fr; gap:1.6rem; position:relative; z-index:1; }
.footer img{ height:64px; margin-bottom:.6rem; }
.footer h4{ color:#fff !important; margin:0 0 .7rem; font-size:1.05rem; }
.footer p, .footer a{ color:#a9c6c2; font-size:.86rem; line-height:1.9; text-decoration:none; margin:0; }
.footer a:hover{ color:var(--gold); }
.footer .soc{ display:flex; gap:.5rem; margin-top:.6rem; }
.footer .soc a{ width:38px; height:38px; display:grid; place-items:center; border-radius:12px; background:rgba(255,255,255,.08); font-size:.8rem; font-weight:700; color:#fff; }
.footer .soc a:hover{ background:var(--saffron); color:#fff; }
.footer .copy{ border-top:1px solid rgba(255,255,255,.1); margin-top:1.6rem; padding-top:1rem; font-size:.76rem; color:#7fa29e; display:flex; justify-content:space-between; flex-wrap:wrap; gap:.5rem; position:relative; z-index:1; }

/* ---------- widget polish ---------- */
.stButton > button, .stFormSubmitButton > button, .stDownloadButton > button, .stLinkButton > a{
  border-radius:999px !important; padding:.62rem 1.4rem !important; font-weight:600 !important; border:0 !important; color:#fff !important;
  background:var(--grad-sun) !important; box-shadow:0 10px 22px rgba(200,85,61,.28) !important; transition:transform .15s, box-shadow .15s !important; }
.stButton > button:hover, .stFormSubmitButton > button:hover, .stDownloadButton > button:hover, .stLinkButton > a:hover{
  transform:translateY(-2px); box-shadow:0 14px 28px rgba(200,85,61,.38) !important; }
.stButton > button[kind="secondary"].ghost{ background:#fff !important; }
.st-key-ghost button, [class*="st-key-ghost"] button{ background:#fff !important; color:var(--forest2) !important; border:1px solid var(--line) !important; box-shadow:var(--sh) !important; }
div[data-baseweb="input"], div[data-baseweb="select"] > div, div[data-baseweb="textarea"], div[data-baseweb="base-input"]{ border-radius:14px !important; }
div[data-testid="stForm"]{ background:#fff; border:1px solid var(--line); border-radius:26px; padding:1.4rem 1.5rem; box-shadow:var(--sh); }
button[data-baseweb="tab"]{ font-weight:600; font-size:.95rem; }
div[data-testid="stExpander"]{ border:1px solid var(--line) !important; border-radius:18px !important; background:#fff; box-shadow:var(--sh); }
div[data-testid="stDataFrame"]{ border-radius:18px; overflow:hidden; box-shadow:var(--sh); }
div[data-testid="stMap"], .stDeckGlJsonChart{ border-radius:24px; overflow:hidden; box-shadow:var(--sh); }

@media (max-width:900px){
  .hero .inner{ grid-template-columns:1fr; padding:2.2rem 1.5rem 8rem; } .hero h1{ font-size:2.6rem; }
  .steps,.season,.kpis{ grid-template-columns:1fr 1fr; } .footer .grid{ grid-template-columns:1fr 1fr; }
  .split{ grid-template-columns:1fr; } .pagehead{ padding:1.7rem; } .pagehead h1{ font-size:2rem; }
  .ticket{ grid-template-columns:1fr; } .stepper{ flex-wrap:wrap; }
}
@media (max-width:560px){ .steps,.season,.kpis,.footer .grid{ grid-template-columns:1fr; } .hero h1{ font-size:2.1rem; } }
</style>
"""


def H(markup: str) -> None:
    """Render HTML (leading whitespace stripped so Markdown never makes code blocks)."""
    st.markdown("\n".join(line.strip() for line in markup.splitlines() if line.strip()), unsafe_allow_html=True)


def esc(x) -> str:
    return _html.escape(str(x))


def goto(page: str, **state) -> None:
    st.session_state["page"] = page
    for k, v in state.items():
        st.session_state[k] = v


def add_to_trip(name: str) -> None:
    basket = st.session_state.setdefault("basket", [])
    if name not in basket:
        basket.append(name)
        st.toast(f"Added {name} to your trip 🧳")
    else:
        st.toast(f"{name} is already in your trip")


def go_book_basket() -> None:
    goto(PG_BOOK, bk_package=CUSTOM, bk_places=list(st.session_state.get("basket", [])))


# ════════════════════════════════════════════════════════════════════════════
# 5. SHARED UI COMPONENTS
# ════════════════════════════════════════════════════════════════════════════
def landscape(c1="#c8553d", c2="#7b2d26", c3="#0f3d3e", o1=".55", o2=".8") -> str:
    return f"""<svg class="land" viewBox="0 0 1440 320" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">
      <path fill="{c1}" fill-opacity="{o1}" d="M0,200 L120,150 L220,180 L360,96 L470,150 L560,120 L660,170 L760,90 L860,150 L980,110 L1100,170 L1220,100 L1330,150 L1440,120 L1440,320 L0,320Z"/>
      <path fill="{c2}" fill-opacity="{o2}" d="M0,250 L140,210 L260,236 L400,190 L520,226 L640,196 L720,240 L800,196 L920,226 L1060,186 L1200,230 L1320,206 L1440,236 L1440,320 L0,320Z"/>
      <path fill="{c3}" d="M0,290 C240,262 480,270 720,282 C960,294 1200,272 1440,284 L1440,320 L0,320Z"/>
    </svg>"""


def navbar() -> None:
    with st.container(key="navbar"):
        c1, c2, c3 = st.columns([1.05, 2.7, .95], vertical_alignment="center")
        with c1:
            logo = f'<img src="{LOGO_FULL}" alt="{esc(BRAND)}">' if LOGO_FULL else f"<b>🧭 {esc(BRAND)}</b>"
            H(f'<div class="navlogo">{logo}</div>')
        with c2:
            st.radio("Navigation", PAGES, key="page", horizontal=True, label_visibility="collapsed")
        with c3:
            n = len(st.session_state.get("basket", []))
            if n:
                st.button(f"🧳 My trip · {n}", on_click=go_book_basket, use_container_width=True, key="nav_basket")
            else:
                st.button("Book now →", on_click=goto, args=(PG_BOOK,), use_container_width=True, key="nav_book")


def page_head(crumb: str, title: str, sub: str) -> None:
    H(f"""<div class="pagehead rise" style="--mark:url('{LOGO_MARK}')"><div class="crumb">{crumb}</div>
      <h1>{title}</h1><p>{sub}</p></div>""")


def section(kicker: str, title: str, sub: str = "") -> None:
    H(f"""<div class="sec rise"><div class="kicker">{kicker}</div><h2>{title}</h2>{f'<p>{sub}</p>' if sub else ''}</div>""")


def footer() -> None:
    logo = f'<img src="{LOGO_WHITE}" alt="logo">' if LOGO_WHITE else f"<h4>🧭 {esc(BRAND)}</h4>"
    H(f"""<div class="footer"><div class="grid">
      <div>{logo}<p>Local-guided journeys through Kadapa's canyons, forts, temples and riverbanks - told by someone who grew up here.</p>
        <div class="soc"><a href="{esc(CONTACT['instagram'])}" target="_blank">IG</a><a href="{esc(CONTACT['youtube'])}" target="_blank">YT</a>
        <a href="{esc(CONTACT['facebook'])}" target="_blank">FB</a><a href="https://wa.me/{esc(CONTACT['whatsapp'])}" target="_blank">WA</a></div></div>
      <div><h4>Destinations</h4><p>{'<br>'.join(esc(p['name'].split(' (')[0]) for p in PLACES[:5])}</p></div>
      <div><h4>Packages</h4><p>{'<br>'.join(esc(p['name']) for p in PACKAGES)}</p></div>
      <div><h4>Reach us</h4><p>📞 {esc(CONTACT['phone'])}<br>✉️ {esc(CONTACT['email'])}<br>📍 {esc(CONTACT['address'])}<br>🕒 {esc(CONTACT['hours'])}</p></div>
    </div><div class="copy"><span>© {date.today().year} {esc(BRAND)} · {esc(TAGLINE)}</span><span>Made with ❤️ in Andhra Pradesh</span></div></div>""")


def place_card(p: dict, delay: int = 0) -> None:
    g = p["grad"]
    H(f"""<div class="pcard rise d{delay % 4 + 1}">
      <div class="top" style="background:{g}">
        <span class="badge">{esc(p['category'])}</span><span class="km">~{p['distance_km']} km</span>
        {landscape('#ffffff', '#000000', 'rgba(0,0,0,.35)', '.12', '.18')}
        <div class="ttl"><h3>{esc(p['name'].split(' (')[0])}</h3><small>{esc(p['tagline'])}</small></div>
        <span class="emo">{p['emoji']}</span></div>
      <div class="body"><p>{esc(p['desc'])}</p>
        <div class="meta"><span>🕒 {esc(p['duration'])}</span><span>🌤️ {esc(p['best_time'])}</span></div></div></div>""")


def _place_dialog_body(p: dict) -> None:
    H(f"""<div style="height:150px;border-radius:20px;background:{p['grad']};position:relative;overflow:hidden;margin-bottom:.8rem">
      {landscape('#ffffff', '#000000', 'rgba(0,0,0,.35)', '.12', '.18')}
      <span style="position:absolute;right:18px;bottom:10px;font-size:3rem">{p['emoji']}</span>
      <span style="position:absolute;left:18px;bottom:16px;color:#fff;font-weight:600">{esc(p['tagline'])}</span></div>""")
    st.write(p["desc"])
    a, b, c = st.columns(3)
    a.metric("Distance", f"~{p['distance_km']} km")
    b.metric("Time needed", p["duration"])
    c.metric("Best time", p["best_time"])
    st.markdown("**Highlights**")
    for h in p["highlights"]:
        st.markdown(f"- {h}")
    st.info(f"💡 {p['tips']}")
    in_pkgs = [pk["name"] for pk in PACKAGES if p["name"] in pk["places"]]
    if in_pkgs:
        st.caption("Included in: " + ", ".join(in_pkgs))
    maps = f"https://www.google.com/maps/search/?api=1&query={p['lat']},{p['lon']}"
    x, y = st.columns(2)
    if x.button("🧳 Add to my trip", key=f"dlg_add_{p['name']}", use_container_width=True):
        add_to_trip(p["name"])
        st.rerun()
    y.link_button("📍 Open in Google Maps", maps, use_container_width=True)


if hasattr(st, "dialog"):
    @st.dialog("Destination details", width="large")
    def place_dialog(p: dict) -> None:
        _place_dialog_body(p)
else:  # older Streamlit fallback
    def place_dialog(p: dict) -> None:
        with st.expander(p["name"], expanded=True):
            _place_dialog_body(p)


def next_departures(n: int = 3) -> list[tuple[date, dict]]:
    """Upcoming Saturdays, rotating through packages (display only)."""
    d = date.today() + timedelta(days=(5 - date.today().weekday()) % 7 or 7)
    return [(d + timedelta(days=7 * i), PACKAGES[(i + 1) % len(PACKAGES)]) for i in range(n)]


# ════════════════════════════════════════════════════════════════════════════
# 6. PAGES
# ════════════════════════════════════════════════════════════════════════════
def page_home() -> None:
    deps = "".join(
        f"""<div class="dep"><div class="dt"><b>{d.day}</b><span>{d:%b}</span></div>
        <div class="tx">{esc(pk['name'])}<small>{pk['days']} day{'s' if pk['days'] > 1 else ''} · from {inr(pk['price'])}</small></div>
        <span class="sp">Open</span></div>""" for d, pk in next_departures())
    birds = """<svg class="birds" viewBox="0 0 400 60" width="400" height="60"><g fill="none" stroke="#0b2f30" stroke-width="2" stroke-linecap="round">
      <path d="M10 30 q8 -8 16 0 q8 -8 16 0"/><path d="M60 18 q6 -6 12 0 q6 -6 12 0"/><path d="M100 36 q5 -5 10 0 q5 -5 10 0"/></g></svg>"""
    H(f"""<div class="hero"><div class="stars"></div><div class="sun"></div>{birds}<div class="grain"></div>
      <div class="inner">
        <div class="rise">
          <span class="eyebrow"><i></i> Now booking · Winter season {date.today().year}-{str(date.today().year + 1)[-2:]}</span>
          <h1>Discover the <em>real</em><br>Kadapa.</h1>
          <p class="lead">Red-rock canyons, Vijayanagara temples and forts on the Penna - explored with
          {esc(BRAND.split()[0])}, a local guide who knows every road, viewpoint and story.</p>
          <div class="trust"><div><b>{len(PLACES)}</b>destinations</div><div><b>{len(PACKAGES)}</b>signature trips</div>
          <div><b>{len(LANGUAGES)}</b>languages</div><div><b>24×7</b>on-trip support</div></div>
        </div>
        <div class="glasscard rise d2"><h4>🗓️ Upcoming departures</h4>{deps}
          <div style="font-size:.72rem;opacity:.75;margin-top:.5rem">Private trips run any day - pick your own date.</div></div>
      </div>{landscape()}</div>""")

    b1, b2, b3, _ = st.columns([1, 1, 1, 1.5])
    b1.button("📅 Plan my trip", on_click=goto, args=(PG_BOOK,), use_container_width=True, key="h_b1")
    with b2:
        st.button("🗺️ Explore places", on_click=goto, args=(PG_PLACES,), use_container_width=True, key="ghost_h_b2")
    with b3:
        st.button("💬 Talk to Chathura", on_click=goto, args=(PG_CONTACT,), use_container_width=True, key="ghost_h_b3")

    items = "".join(f"<span>{p['emoji']} {esc(p['name'].split(' (')[0])}</span>" for p in PLACES) * 2
    H(f'<div class="marquee"><div class="track">{items}</div></div>')

    section("Why travel with us", "Travel like a local, not a tourist",
            "No rushed checklists - honest, well-paced journeys with stories you'll actually remember.")
    why = [("🧑‍🏫", "Born-here guide", "History, food and folklore, first-hand from someone who grew up around these hills."),
           ("💎", "Hidden-gem routes", "Sunrise spots, quiet shrines and riverside corners most itineraries skip."),
           ("🛡️", "Safe & comfortable", "Vetted drivers, checked stays, first-aid and 24×7 phone support."),
           ("🧾", "Honest pricing", "Itemised live estimate, small advance, no surprise charges.")]
    for i, (c, (ic, t, d)) in enumerate(zip(st.columns(4), why)):
        with c:
            H(f'<div class="card rise d{i + 1}"><div class="ico">{ic}</div><h3>{t}</h3><p>{d}</p></div>')

    section("Top destinations", "Where will you wander first?", "Tap a card for details, or add it straight to your trip.")
    for i, (c, name) in enumerate(zip(st.columns(3), ["Gandikota", "Vontimitta Kodandarama Temple", "Mylavaram Dam"])):
        p = place_by_name(name)
        with c:
            place_card(p, i)
            x, y = st.columns(2)
            with x:
                if st.button("Details", key=f"ghost_hd_{i}", use_container_width=True):
                    place_dialog(p)
            y.button("＋ Add", key=f"ha_{i}", on_click=add_to_trip, args=(p["name"],), use_container_width=True)

    H(f"""<div class="split rise"><div class="l"><div class="sec" style="margin:0"><div class="kicker" style="color:var(--gold)">Meet your guide</div></div>
      <h2>Hi, I'm {esc(BRAND.split()[0])} 👋</h2>
      <p>I was born in Kadapa and grew up exploring the Penna's gorges, old forts and temple towns. I started
      {esc(BRAND)} to show travellers the region the way locals know it - the right viewpoint at the right hour,
      the best plate of ragi sangati, and the stories behind every stone.</p>
      <div class="quoteblk">"Don't just see Gandikota - feel the canyon wake up at sunrise."</div></div>
      <div class="r"><img src="{LOGO_BADGE}" alt="Chathura Kadapa badge"></div></div>""")

    section("Signature trips", "Packages crafted around your time",
            "Per-person prices include stay, meals & guide. Vehicle and extras are added in your live estimate.")
    for i, (c, pkg) in enumerate(zip(st.columns(4), PACKAGES)):
        stops = "".join(f"<li>{esc(x.split(' (')[0])}</li>" for x in pkg["places"][:4])
        feat = " feat" if pkg["tag"] == "Most popular" else ""
        with c:
            H(f"""<div class="pkg{feat} rise d{i + 1}"><span class="ribbon">{esc(pkg['tag'])}</span>
              <div class="emo">{pkg['emoji']}</div><h3>{esc(pkg['name'])}</h3>
              <div class="dur">{pkg['days']} DAY{'S' if pkg['days'] > 1 else ''}{f" · {pkg['nights']} NIGHT{'S' if pkg['nights'] > 1 else ''}" if pkg['nights'] else ''}</div>
              <p class="muted">{esc(pkg['blurb'])}</p>
              <div class="price">{inr(pkg['price'])} <small>/ person</small></div><ul>{stops}</ul></div>""")
            st.button("Book this trip", key=f"home_pkg_{pkg['id']}", on_click=goto, args=(PG_BOOK,),
                      kwargs={"bk_package": pkg["name"]}, use_container_width=True)

    section("How it works", "From idea to adventure in 4 steps")
    H("""<div class="steps">
      <div class="step rise d1"><div class="n">1</div><h4>Pick</h4><p>Choose a signature trip, or add places to build your own.</p></div>
      <div class="step rise d2"><div class="n">2</div><h4>Plan</h4><p>Get an auto-planned route and a live, itemised estimate.</p></div>
      <div class="step rise d3"><div class="n">3</div><h4>Confirm</h4><p>Send your request - we call back to finalise and take a 25% advance.</p></div>
      <div class="step rise d4"><div class="n">4</div><h4>Explore</h4><p>Meet your guide and enjoy the real Kadapa, stress-free.</p></div></div>""")

    section("When to go", "Kadapa through the seasons")
    H("""<div class="season">
      <div class="s rise d1" style="background:linear-gradient(135deg,#0f3d3e,#1b7f79)"><span class="big">❄️</span><h4>Oct - Feb · Best</h4><p>Cool mornings and clear skies - perfect for Gandikota, forts and long temple walks.</p></div>
      <div class="s rise d2" style="background:linear-gradient(135deg,#c8553d,#f08a24)"><span class="big">☀️</span><h4>Mar - May · Hot</h4><p>Very warm days. We plan sunrise and sunset sightseeing with long midday breaks.</p></div>
      <div class="s rise d3" style="background:linear-gradient(135deg,#0c4a6e,#0ea5e9)"><span class="big">🌧️</span><h4>Jun - Sep · Green</h4><p>Fresh showers, greener hills and fuller reservoirs and rivers.</p></div></div>""")

    H("""<div class="cta"><h2>Ready for your Kadapa adventure?</h2><p>Tell us your dates - we'll handle everything else.</p></div>""")
    _, c, _ = st.columns([1.3, 1, 1.3])
    c.button("📅 Start planning", on_click=goto, args=(PG_BOOK,), use_container_width=True, key="h_cta")


def page_places() -> None:
    page_head("Destinations", "Places to explore",
              f"{len(PLACES)} handpicked stops across Kadapa district - canyons, forts, temples and calm waters.")
    f1, f2, f3 = st.columns([2, 2.2, 1.3])
    q = f1.text_input("Search", placeholder="🔎  temple, sunrise, fort…")
    cats = f2.pills("Category", CATEGORIES, selection_mode="multi", default=CATEGORIES) if hasattr(st, "pills") \
        else f2.multiselect("Category", CATEGORIES, default=CATEGORIES)
    sort = f3.selectbox("Sort by", ["Nearest first", "A - Z", "Farthest first"])
    cats = cats or CATEGORIES

    items = [p for p in PLACES if p["category"] in cats and (
        not q or q.lower() in (p["name"] + p["desc"] + p["tagline"] + " ".join(p["highlights"])).lower())]
    items.sort(key=lambda p: p["name"] if sort == "A - Z" else p["distance_km"], reverse=(sort == "Farthest first"))
    st.caption(f"Showing {len(items)} of {len(PLACES)} · approximate road distance from Kadapa city")
    if not items:
        st.info("No places match - try clearing the search.")
        footer()
        return

    basket = st.session_state.get("basket", [])
    for start in range(0, len(items), 3):
        for j, (c, p) in enumerate(zip(st.columns(3), items[start:start + 3])):
            with c:
                place_card(p, j)
                x, y = st.columns(2)
                with x:
                    if st.button("Details", key=f"ghost_pd_{p['name']}", use_container_width=True):
                        place_dialog(p)
                added = p["name"] in basket
                y.button("✓ Added" if added else "＋ Add to trip", key=f"pa_{p['name']}", on_click=add_to_trip,
                         args=(p["name"],), use_container_width=True, disabled=added)
                st.write("")

    if basket:
        st.success(f"🧳 Your trip: {', '.join(n.split(' (')[0] for n in basket)}")
        a, b, _ = st.columns([1, 1, 2])
        a.button("Plan & price this trip →", on_click=go_book_basket, use_container_width=True, key="pl_go")
        with b:
            st.button("Clear trip", on_click=lambda: st.session_state.update(basket=[]), use_container_width=True, key="ghost_clear")

    section("On the map", "See how it all connects", "Approximate locations · Kadapa city (orange) is the base for most routes.")
    df = pd.DataFrame([{"lat": p["lat"], "lon": p["lon"], "color": "#1b7f79", "size": 2200} for p in items]
                      + [{"lat": KADAPA_LAT, "lon": KADAPA_LON, "color": "#f08a24", "size": 3600}])
    st.map(df, latitude="lat", longitude="lon", color="color", size="size", zoom=8)
    footer()


def page_facilities() -> None:
    page_head("Services", "Facilities & services", "Everything handled - so you can focus on the view.")
    for start in range(0, len(FACILITIES_DATA), 4):
        for i, (c, (ic, t, d)) in enumerate(zip(st.columns(4), FACILITIES_DATA[start:start + 4])):
            with c:
                H(f'<div class="card rise d{i + 1}"><div class="ico">{ic}</div><h3>{esc(t)}</h3><p>{esc(d)}</p></div>')
        st.write("")

    section("Compare", "Which trip suits you?", "Side-by-side view of our signature packages.")
    cmp = pd.DataFrame({
        pk["name"]: {
            "Duration": f"{pk['days']}D / {pk['nights']}N",
            "Price / person": inr(pk["price"]),
            "Stops": str(len(pk["places"])),
            "Gandikota canyon": "✅" if "Gandikota" in pk["places"] else "—",
            "Temple trail": "✅" if any(place_by_name(x)["category"] == "Spiritual" for x in pk["places"]) else "—",
            "Overnight stay": "✅" if pk["nights"] else "—",
            "Best for": pk["tag"],
        } for pk in PACKAGES})
    st.dataframe(cmp, use_container_width=True)

    c1, c2 = st.columns(2, gap="large")
    with c1:
        section("Transport", "Our vehicles", "Per day for the whole group, with driver (sample rates).")
        st.dataframe(pd.DataFrame([{"Vehicle": k.split(" - ")[0], "Seats": "-" if v["per_day"] == 0 else str(v["cap"]),
                                    "Rate / day": "Your own" if v["per_day"] == 0 else inr(v["per_day"])}
                                   for k, v in VEHICLES.items()]), hide_index=True, use_container_width=True)
    with c2:
        section("Stays", "Where you'll rest", "Standard is included in every package.")
        st.dataframe(pd.DataFrame([{"Level": k.split(" (")[0], "What you get": k.split("(")[1].rstrip(")"),
                                    "Extra / person / night": "Included" if v == 0 else inr(v)}
                                   for k, v in STAY_LEVELS.items()]), hide_index=True, use_container_width=True)

    section("Good to know", "Travel smart")
    t1, t2 = st.columns(2)
    with t1:
        with st.expander("🎒 What to pack", expanded=True):
            st.markdown("- Light cotton clothes + a warm layer for winter mornings\n- Comfortable walking shoes\n"
                        "- Hat, sunglasses, sunscreen\n- Reusable water bottle\n- Power bank & ID proof\n"
                        "- Modest clothing for temples and dargahs")
        with st.expander("🛕 Temple & dargah etiquette"):
            st.markdown("- Dress modestly; cover shoulders and knees\n- Remove footwear before entering\n"
                        "- Cover your head at the dargah\n- Ask before photographing inside shrines")
    with t2:
        with st.expander("🌿 Responsible travel", expanded=True):
            st.markdown("- Carry your litter out\n- Stay behind safety barriers at viewpoints\n"
                        "- Support local, family-run eateries\n- Respect local customs and festivals")
        with st.expander("🩺 Health & safety"):
            st.markdown("- Hydrate often, especially Mar - May\n- Carry personal medicines\n"
                        "- Share your itinerary with family\n- Save our 24×7 support number")
    footer()


def render_quote(q: dict) -> None:
    rows = "".join(f"""<div class="row {'neg' if amt < 0 else ''}"><span>{esc(label)}</span>
                   <span>{'-' if amt < 0 else ''}{inr(abs(amt))}</span></div>""" for label, amt in q["items"])
    pp = q["total"] / max(q["n_people"], 1)
    H(f"""<div class="quote"><h3 style="margin:.2rem 0 .6rem">🧾 Live estimate</h3>{rows}
      <div class="tot"><span>Estimated total<br><small style="color:var(--muted)">≈ {inr(pp)} per traveller</small></span><b>{inr(q['total'])}</b></div>
      <div class="adv">💳 Advance to confirm (25%): <b>{inr(q['advance'])}</b></div>
      <p style="color:var(--muted);font-size:.74rem;margin:.7rem 0 0">Estimate only · entry tickets extra · final quote confirmed by phone.</p></div>""")


def render_route(route: list[dict]) -> None:
    if not route:
        return
    out, cur = [], None
    for s in route:
        if s["day"] != cur:
            cur = s["day"]
            out.append(f'<div class="day">Day {cur}</div>')
        out.append(f"""<div class="tl"><b>{s['place']['emoji']} {esc(s['place']['name'].split(' (')[0])}</b>
          <small>~{s['km']:.0f} km drive · {esc(s['place']['duration'])} on site</small></div>""")
    H(f'<div class="timeline">{"".join(out)}</div>')


def booking_text(b: dict) -> str:
    return (f"{BRAND} - Booking request\n{'=' * 40}\n"
            f"Booking ID : {b['booking_id']}\nName       : {b['name']}\nPhone      : {b['phone']}\n"
            f"Trip       : {b['package']}\nPlaces     : {b['places']}\nStart date : {b['start_date']}\n"
            f"Travellers : {b['adults']} adults, {b['children']} children, {b['infants']} infants\n"
            f"Stay       : {b['stay']}\nVehicle    : {b['vehicle']}\nAdd-ons    : {b['addons'] or 'None'}\n"
            f"Pickup     : {b['pickup']}\nEstimate   : {inr(float(b['estimate']))}\n"
            f"Advance    : {inr(float(b['advance']))}\nStatus     : {b['status']}\n")


def tab_new_booking() -> None:
    last = st.session_state.get("last_booking")
    if last:
        H(f"""<div class="ticket rise"><div class="main"><div style="color:var(--muted);font-size:.8rem;letter-spacing:.12em">BOOKING REQUEST RECEIVED</div>
          <div class="id">{esc(last['booking_id'])}</div>
          <div>Thank you, <b>{esc(last['name'])}</b>! {esc(BRAND.split()[0])} will call <b>{esc(last['phone'])}</b> within 24 hours.</div>
          <div style="color:var(--muted);font-size:.86rem;margin-top:.4rem">{esc(last['package'])} · starts {esc(last['start_date'])}</div></div>
          <div class="stub"><div><small>ADVANCE</small><b>{inr(float(last['advance']))}</b><small>of {inr(float(last['estimate']))}</small></div></div></div>""")
        msg = f"Hi {BRAND}! Booking ID {last['booking_id']} for {last['package']} on {last['start_date']}. Please confirm."
        d1, d2, d3, _ = st.columns([1, 1, 1, 1])
        d1.download_button("⬇️ Download", booking_text(last), file_name=f"{last['booking_id']}.txt", use_container_width=True)
        d2.link_button("💬 WhatsApp", f"https://wa.me/{CONTACT['whatsapp']}?text={urllib.parse.quote(msg)}", use_container_width=True)
        with d3:
            if st.button("➕ New booking", key="ghost_newbk", use_container_width=True):
                st.session_state.pop("last_booking")
                st.rerun()
        st.divider()

    pkg_names = [p["name"] for p in PACKAGES] + [CUSTOM]
    st.session_state.setdefault("bk_package", PACKAGES[1]["name"])
    left, right = st.columns([1.4, 1], gap="large")

    with left:
        progress = st.empty()
        st.markdown("##### 🧭 1 · Choose your trip")
        package = st.selectbox("Package", pkg_names, key="bk_package")
        pkg = package_by_name(package)
        custom_days = 1
        if pkg:
            places_sel = pkg["places"]
            st.caption(f"**{pkg['days']} day(s)** · {pkg['blurb']}")
            with st.expander("📜 View day-by-day itinerary"):
                for d, txt in pkg["itinerary"]:
                    st.markdown(f"**{d}** - {txt}")
        else:
            c1, c2 = st.columns([2.3, 1])
            places_sel = c1.multiselect("Places to visit", [p["name"] for p in PLACES], key="bk_places",
                                        placeholder="Pick places…")
            suggested = max(1, round(sum(hours_of(place_by_name(n)["duration"]) + place_by_name(n)["distance_km"] / 45
                                         for n in places_sel) / 9)) if places_sel else 2
            custom_days = c2.number_input("Days", 1, 10, min(suggested, 10), key=f"bk_days_{suggested}",
                                          help=f"Suggested: {suggested} day(s) for these places")

        d1, d2 = st.columns(2)
        start = d1.date_input("Start date", value=date.today() + timedelta(days=7), min_value=date.today(), key="bk_date")
        pickup = d2.text_input("Pickup location", value="Kadapa Railway Station", key="bk_pickup")

        st.markdown("##### 👨‍👩‍👧 2 · Who's travelling?")
        t1, t2, t3 = st.columns(3)
        adults = t1.number_input("Adults", 1, 30, 2, key="bk_adults")
        children = t2.number_input("Children 5-12", 0, 20, 0, key="bk_children", help="50% of adult price")
        infants = t3.number_input("Infants <5", 0, 10, 0, key="bk_infants", help="Free")
        n_people = int(adults + children + infants)

        st.markdown("##### 🛎️ 3 · Comfort & extras")
        s1, s2 = st.columns(2)
        stay = s1.selectbox("Stay level", list(STAY_LEVELS), key="bk_stay")
        veh_opts = list(VEHICLES)
        vehicle = s2.selectbox("Vehicle", veh_opts, index=veh_opts.index(recommend_vehicle(n_people)),
                               key=f"bk_vehicle_{n_people}", help="Auto-suggested for your group size")
        addons = st.multiselect("Add-ons", list(ADDONS), key="bk_addons", placeholder="Optional extras…",
                                format_func=lambda a: f"{a} · {inr(ADDONS[a][0])}{'/person' if ADDONS[a][1] else ''}")

    q = calc_quote(package=package, custom_days=int(custom_days), adults=int(adults), children=int(children),
                   infants=int(infants), stay=stay, vehicle=vehicle, addons=addons)
    with right:
        render_quote(q)
        if q["over_capacity"]:
            st.warning(f"A group of {n_people} won't fit the selected vehicle - pick a bigger one or we'll arrange two.")
        if group_discount(n_people):
            st.success(f"🎁 {int(group_discount(n_people) * 100)}% group discount applied!")
        else:
            st.caption("🎁 Groups of 6+ get 5% off, 10+ get 10% off.")
        if places_sel:
            st.markdown("##### 🗺️ Your route")
            render_route(plan_route(places_sel, q["days"]))

    st.markdown("##### ✍️ 4 · Your details")
    with st.form("booking_form"):
        f1, f2 = st.columns(2)
        name = f1.text_input("Full name *")
        phone = f2.text_input("Mobile number *", placeholder="98765 43210")
        email = st.text_input("Email (optional)")
        notes = st.text_area("Special requests", placeholder="Dietary needs, elders travelling, photography interests…")
        agree = st.checkbox("I understand this is a request; the final quote is confirmed by phone.")
        submitted = st.form_submit_button("🚀 Send booking request", use_container_width=True)

    done = [bool(pkg or places_sel), n_people > 0, True, False]
    labels = ["Trip", "Travellers", "Extras", "Details"]
    pct = int(sum(done) / len(done) * 100)
    progress.markdown("".join([
        '<div class="stepper">',
        *[f'<div class="st {"done" if ok else ""}"><i>{"✓" if ok else i + 1}</i>{lab}</div>'
          for i, (ok, lab) in enumerate(zip(done, labels))],
        f'</div><div class="bar"><div style="width:{pct}%"></div></div>']), unsafe_allow_html=True)

    if submitted:
        errors = []
        if len(name.strip()) < 2:
            errors.append("Please enter your name.")
        if not valid_phone(phone):
            errors.append("Enter a valid 10-digit Indian mobile number.")
        if email and not valid_email(email):
            errors.append("That email address doesn't look right.")
        if not pkg and not places_sel:
            errors.append("Pick at least one place for your custom trip.")
        if not agree:
            errors.append("Please tick the confirmation box.")
        for e in errors:
            st.error(e)
        if not errors:
            row = {"booking_id": new_booking_id(), "created_at": datetime.now().isoformat(timespec="seconds"),
                   "name": name.strip(), "phone": phone.strip(), "email": email.strip(), "package": package,
                   "places": "; ".join(places_sel), "start_date": start.isoformat(), "adults": int(adults),
                   "children": int(children), "infants": int(infants), "stay": stay, "vehicle": vehicle,
                   "addons": "; ".join(addons), "pickup": pickup, "estimate": q["total"], "advance": q["advance"],
                   "notes": notes.strip(), "status": "Received"}
            save_row(BOOKINGS_CSV, row)
            st.session_state["last_booking"] = row
            st.session_state["basket"] = []
            st.balloons()
            st.rerun()


def tab_track() -> None:
    c1, c2, c3 = st.columns([1.3, 1.3, .8], vertical_alignment="bottom")
    bid = c1.text_input("Booking ID", placeholder="CKA-261209-1234")
    ph = c2.text_input("Mobile number used", key="track_phone")
    if c3.button("Check status", use_container_width=True):
        df = load_bookings()
        hit = pd.DataFrame()
        if not df.empty:
            hit = df[(df["booking_id"] == bid.strip().upper()) &
                     (df["phone"].str.replace(" ", "") == ph.strip().replace(" ", ""))]
        if hit.empty:
            st.error("No booking found - check the ID and phone number.")
            return
        r = hit.iloc[0]
        stage = STATUSES.index(r["status"]) if r["status"] in STATUSES else 0
        if r["status"] == "Cancelled":
            st.error(f"**{r['booking_id']}** has been cancelled. Contact us if this is unexpected.")
            return
        flow = STATUSES[:-1]
        H('<div class="stepper">' + "".join(
            f'<div class="st {"done" if i <= stage else ""}"><i>{"✓" if i <= stage else i + 1}</i>{s}</div>'
            for i, s in enumerate(flow)) + "</div>")
        st.success(f"**{r['booking_id']}** · {r['package']} · starts {r['start_date']} · "
                   f"{r['adults']} adults, {r['children']} children · estimate {inr(float(r['estimate']))}")


def page_booking() -> None:
    page_head("Booking", "Plan & book your adventure",
              "Build your trip, get an auto-planned route and a live estimate - no payment needed now.")
    t1, t2 = st.tabs(["📅  New booking", "🔎  Track booking"])
    with t1:
        tab_new_booking()
    with t2:
        tab_track()
    footer()


def page_contact() -> None:
    page_head("Contact", "Let's plan something great",
              f"Questions, custom plans or just want to say hello? {BRAND.split()[0]} would love to hear from you.")
    left, right = st.columns([1, 1.3], gap="large")
    wa = f"https://wa.me/{CONTACT['whatsapp']}?text={urllib.parse.quote('Hi! I want to know more about Kadapa trips.')}"
    with left:
        for icon, title, val in [("📞", "Call", CONTACT["phone"]), ("✉️", "Email", CONTACT["email"]),
                                 ("📍", "Base", CONTACT["address"]), ("🕒", "Hours", CONTACT["hours"]),
                                 ("🗣️", "Languages", ", ".join(LANGUAGES))]:
            H(f'<div class="infocard"><div class="i">{icon}</div><div><b>{title}</b><span>{esc(val)}</span></div></div>')
        st.link_button("💬 Chat on WhatsApp", wa, use_container_width=True)
    with right:
        with st.form("contact_form", clear_on_submit=True):
            st.markdown("#### ✉️ Send a message")
            c1, c2 = st.columns(2)
            name = c1.text_input("Your name *")
            phone = c2.text_input("Phone *")
            email = st.text_input("Email")
            topic = st.selectbox("Topic", ["Trip enquiry", "Custom itinerary", "Group / corporate trip", "Feedback", "Something else"])
            msg = st.text_area("Message *", height=130)
            ok = st.form_submit_button("📨 Send message", use_container_width=True)
        if ok:
            if len(name.strip()) < 2 or len(msg.strip()) < 5 or not valid_phone(phone):
                st.error("Please add your name, a valid 10-digit phone and a short message.")
            elif email and not valid_email(email):
                st.error("That email address doesn't look right.")
            else:
                save_row(MESSAGES_CSV, {"created_at": datetime.now().isoformat(timespec="seconds"), "name": name.strip(),
                                        "phone": phone.strip(), "email": email.strip(), "topic": topic, "message": msg.strip()})
                st.toast("Message sent 🙏")
                st.success("Thank you! We'll get back to you within 24 hours.")

    section("Find us", "Our base in Kadapa")
    st.map(pd.DataFrame([{"lat": KADAPA_LAT, "lon": KADAPA_LON}]), zoom=11)
    section("FAQ", "Frequently asked questions")
    a, b = st.columns(2)
    for i, (qn, an) in enumerate(FAQ):
        with (a if i % 2 == 0 else b):
            with st.expander(qn):
                st.write(an)
    footer()


def admin_password() -> str:
    try:
        return st.secrets.get("admin_password") or os.environ.get("CK_ADMIN_PASSWORD", DEFAULT_ADMIN_PASSWORD)
    except Exception:
        return os.environ.get("CK_ADMIN_PASSWORD", DEFAULT_ADMIN_PASSWORD)


def page_admin() -> None:
    page_head("Owner only", "Admin dashboard", "Bookings, enquiries and revenue at a glance.")
    if not st.session_state.get("admin_ok"):
        _, c, _ = st.columns([1, 1.2, 1])
        with c, st.form("admin_login"):
            pw = st.text_input("Admin password", type="password")
            if st.form_submit_button("Unlock", use_container_width=True):
                if pw == admin_password():
                    st.session_state["admin_ok"] = True
                    st.rerun()
                st.error("Wrong password.")
        if admin_password() == DEFAULT_ADMIN_PASSWORD:
            st.warning("Default password in use - set CK_ADMIN_PASSWORD or secrets.toml `admin_password` before going live.")
        return

    df = load_bookings()
    msgs = load_messages()
    if df.empty:
        st.info("No bookings yet. They'll appear here as soon as someone submits the Booking form.")
    else:
        df["estimate_n"] = pd.to_numeric(df["estimate"], errors="coerce").fillna(0)
        live = df[df["status"] != "Cancelled"]
        H(f"""<div class="kpis">
          <div class="kpi"><span>Bookings</span><b>{len(df)}</b></div>
          <div class="kpi"><span>Pipeline value</span><b>{inr(live['estimate_n'].sum())}</b></div>
          <div class="kpi"><span>Confirmed+</span><b>{int(df['status'].isin(STATUSES[2:5]).sum())}</b></div>
          <div class="kpi"><span>Messages</span><b>{len(msgs)}</b></div></div>""")
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Bookings by package**")
            st.bar_chart(df["package"].str.replace("✨ ", "").value_counts(), color="#f08a24")
        with c2:
            st.markdown("**Bookings by status**")
            st.bar_chart(df["status"].value_counts(), color="#1b7f79")

        st.markdown("#### Manage bookings")
        status_f = st.multiselect("Filter status", STATUSES, default=[s for s in STATUSES if s != "Cancelled"])
        view = df[df["status"].isin(status_f)].drop(columns=["estimate_n"])
        edited = st.data_editor(
            view, hide_index=True, use_container_width=True, key="admin_editor",
            disabled=[c for c in view.columns if c != "status"],
            column_config={"status": st.column_config.SelectboxColumn("status", options=STATUSES, required=True)})
        a, b, _ = st.columns([1, 1, 2])
        if a.button("💾 Save status changes", use_container_width=True):
            full = df.drop(columns=["estimate_n"]).set_index("booking_id")
            full.update(edited.set_index("booking_id")[["status"]])
            full.reset_index().to_csv(BOOKINGS_CSV, index=False)
            st.toast("Saved ✅")
            st.rerun()
        b.download_button("⬇️ Export CSV", df.drop(columns=["estimate_n"]).to_csv(index=False),
                          file_name="bookings.csv", use_container_width=True)

    st.markdown("#### Messages")
    if msgs.empty:
        st.caption("No messages yet.")
    else:
        st.dataframe(msgs.iloc[::-1], hide_index=True, use_container_width=True)
    with st.container(key="ghost_logout"):
        if st.button("Log out"):
            st.session_state["admin_ok"] = False
            st.rerun()


# ════════════════════════════════════════════════════════════════════════════
# 7. APP
# ════════════════════════════════════════════════════════════════════════════
def main() -> None:
    st.set_page_config(page_title=f"{BRAND} - {TAGLINE}", page_icon=FAVICON, layout="wide",
                       initial_sidebar_state="collapsed")
    st.markdown(CSS, unsafe_allow_html=True)
    st.session_state.setdefault("page", PG_HOME)
    st.session_state.setdefault("basket", [])

    if "admin" in st.query_params:
        H(f'<div class="navlogo" style="margin:.4rem 0"><img src="{LOGO_FULL}" alt="logo"></div>')
        page_admin()
        return

    navbar()
    {PG_HOME: page_home, PG_PLACES: page_places, PG_FAC: page_facilities,
     PG_BOOK: page_booking, PG_CONTACT: page_contact}[st.session_state["page"]]()
    if st.session_state["page"] == PG_HOME:
        footer()


if __name__ == "__main__":
    main()
