import hashlib
from datetime import date
from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates


class Static(StaticFiles):
    """Media (videos, stills): cache long, URLs are versioned. CSS/JS: always revalidate (cheap 304s)."""

    def file_response(self, full_path, stat_result, scope, status_code=200):
        response = super().file_response(full_path, stat_result, scope, status_code)
        media = scope["path"].startswith("/static/media/") or scope["path"].startswith("/media/")
        # Media URLs carry ?v=<content hash>, so they can be cached for good.
        response.headers["Cache-Control"] = "public, max-age=31536000, immutable" if media else "no-cache"
        return response


class TextGZip(GZipMiddleware):
    """Compress HTML/CSS/JS; leave video (range requests) untouched."""

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http" and scope["path"].startswith("/static/media/"):
            await self.app(scope, receive, send)
            return
        await super().__call__(scope, receive, send)


app = FastAPI()
app.add_middleware(TextGZip, minimum_size=1000)
app.mount("/static", Static(directory="static", html=True), name="static")  # html: folder index (live demo)
templates = Jinja2Templates(directory="templates")

data = {
    "name": "Loris Knodt",
    "title": "Computer Systems Architecture",
    "tagline": "Building systems at the edge of software & hardware.",
    "about": "23-year-old student in the Master's in Computer Systems Architecture at HEPL, Liège.",
    # Scroll-driven statement below the hero. Words wrapped in *asterisks* get the accent gradient.
    "statement": (
        "I build things across mobile, AI, IoT and backend — from neural networks "
        "and Kotlin apps to FastAPI backends and Flutter experiences. "
        "I'm drawn to projects where *disciplines* *meet.*"
    ),
    "tagline_highlight": "software & hardware",
    "available": "January 2027",
    "contact": {
        "email": "loris.knodt@gmail.com",
        "phone": "+32 497 93 95 40",
        "location": "Kettenis, Belgium",
        "github": "https://github.com/lorisknodt",
    },
    "skills": [
        {"category": "Networking & Security",  "techs": ["TCP/IP", "Cybersecurity", "Wireless", "VPN"]},
        {"category": "Cloud & DevOps",          "techs": ["Cloud Computing", "DevOps", "CI/CD", "Docker"]},
        {"category": "Data & AI",               "techs": ["Machine Learning", "Big Data", "Neural Networks", "Keras"]},
        {"category": "Mobile & IoT",            "techs": ["Kotlin", "Flutter", "Dart", "Android", "IoT"]},
        {"category": "Languages",               "techs": ["Python", "C/C++", "Java", "C#", "PL/SQL"]},
        {"category": "Vision & VR",             "techs": ["Computer Vision", "Unity", "VR", "C#"]},
    ],
    "projects": [
        {
            "id": "ripida",
            "visual": "ripida", "accent": "#00E5FF",
            "name": "Ripida",
            "tagline": "Bike park days, split into runs and lifts on their own.",
            "description": (
                "A mobile app for downhill riders in bike parks. Strava mixes chairlifts and descents; "
                "Ripida cuts a day into runs, lifts, shuttles, pushes and breaks on its own, phone in the pocket, "
                "even with no signal. Detection engine written in Python and ported to TypeScript with "
                "equivalence tests, Expo app with background GPS and SQLite, a SwiftUI Apple Watch app, offline "
                "maps of nearly 480 European bike parks built from OpenStreetMap and served from Cloudflare, "
                "and a website in five languages."
            ),
            "tech": ["React Native · Expo", "TypeScript", "Python", "SwiftUI", "SQLite", "OpenStreetMap", "Cloudflare Workers"],
            "lang": "TypeScript", "lang_color": "#3178C6",
            "highlights": ["Detection engine · Python + TypeScript", "~480 bike parks offline", "Apple Watch app", "5 languages"],
            "links": [{"label": "Visit ripida.com", "url": "https://ripida.com"}],
            # Web export of the app (built from the private Ripida repo, demo mode): static files only,
            # no server, no network calls except the aerial imagery tiles of basemap.at.
            "demo": {
                "src": "static/ripida-demo/",
                "note": "A web version built from the app's own code: same features, sample days at "
                        "Sölden (Austria). It looks a little different from the phone app (maps, tab bar). "
                        "Nothing you do leaves your browser; only the satellite imagery is loaded, from EOX "
                        "and basemap.at.",
                "short": "Web version · looks a little different from the phone app",
            },
            "type": "Mobile · Solo · 2026",
            "tour": [
                {"id": "ready",  "title": "Ready to ride",
                 "text": "Start the day and put the phone in your pocket. Ripida does the rest, even with no signal."},
                {"id": "live",   "title": "Live detection",
                 "text": "Runs and lifts are told apart as you ride: run count, vertical down, time on the bike."},
                {"id": "parks",  "title": "Park maps",
                 "text": "Offline maps of the bike park from OpenStreetMap, trails colored by difficulty, a sheet per trail."},
                {"id": "day",    "title": "Day recap",
                 "text": "The whole day on a timeline: runs, lifts, pushes and breaks, each run on the map."},
                {"id": "run",    "title": "Every run",
                 "text": "Time, vertical, speed and altitude profile, plus the official trails you rode."},
                {"id": "season", "title": "Season",
                 "text": "The parks you rode on a map, vertical per week, every day of the season."},
            ],
            "screens": [
                {"file": "ready",  "alt": "Today screen, ready to ride"},
                {"file": "live",   "alt": "Live screen during a run"},
                {"file": "parks",  "alt": "Map of the Sölden bike park, trails colored by difficulty"},
                {"file": "day",    "alt": "Recap of a day with its timeline"},
                {"file": "run",    "alt": "Detail of a run with its altitude profile"},
                {"file": "season", "alt": "Season with the map of parks ridden and vertical per week"},
                {"file": "watch",  "alt": "Apple Watch app during a run", "w": 416, "h": 496},
            ],
        },
        {
            "id": "feastly",
            "visual": "feastly", "accent": "#FE7603",
            "name": "Feastly",
            "tagline": "Find the right place for the right mood.",
            "description": (
                "A contextual restaurant recommendation app built with Flutter. "
                "Input your mood, it finds the spot. Built with Clean Architecture, "
                "Firebase, Google Places API and a full CI/CD pipeline via GitHub Actions."
            ),
            "tech": ["Flutter", "Dart", "Firebase", "Google Places API", "CI/CD"],
            "lang": "Dart", "lang_color": "#00B4AB",
            "highlights": ["134 commits", "Clean Architecture", "CI/CD", "Chatbot"],
            "github": "https://github.com/TonyVandeWiele/Feastly",
            "type": "Mobile · Team",
            # Real screen recordings (static/media/feastly/<id>.mp4 + <id>-poster.webp),
            # played as an auto-advancing tour on the project card.
            "tour": [
                {"id": "discover",   "title": "Discover",
                 "text": "Places picked for you, from popular and nearby to food and drinks, one tab away."},
                {"id": "chatbot",    "title": "Mood chatbot",
                 "text": "Say how you feel. The bot asks a question or two, then suggests a spot."},
                {"id": "onboarding", "title": "Taste onboarding",
                 "text": "Swipe what you like and pick your cuisines, so recommendations fit from day one."},
                {"id": "schedule",   "title": "Schedule",
                 "text": "Plan an outing on the calendar, down to the minute."},
                {"id": "darkmode",   "title": "Dark mode",
                 "text": "A warm dark theme, one tap away in the profile."},
                {"id": "language",   "title": "Three languages",
                 "text": "English, French and Chinese, switched on the fly."},
            ],
            # Stills for the gallery in the project dialog (static/media/feastly/shot-<file>.webp).
            "screens": [
                {"file": "discover",         "alt": "Discover tab with nearby recommendations"},
                {"file": "chatbot",          "alt": "Chatbot suggesting a bowling alley"},
                {"file": "onboarding",       "alt": "Onboarding: swiping through activities you like"},
                {"file": "onboarding-prefs", "alt": "Onboarding: picking favourite cuisines"},
                {"file": "schedule",         "alt": "Schedule with the time picker open"},
                {"file": "darkmode",         "alt": "Profile screen with the theme switch"},
                {"file": "language",         "alt": "Language picker: English, French, Chinese"},
            ],
        },
        {
            "id": "iot2",
            "visual": "shop", "accent": "#A97BFF",
            "name": "CLM Shop",
            "tagline": "Full e-commerce Android app with 3DSecure.",
            "description": (
                "Complete Android e-commerce application in Kotlin with MVVM. "
                "Product listing, shopping cart, order management and 3DSecure payment."
            ),
            "tech": ["Kotlin", "MVVM", "Retrofit", "Coroutines", "LiveData"],
            "lang": "Kotlin", "lang_color": "#A97BFF",
            "highlights": ["28 commits", "MVVM", "3DSecure", "Retrofit"],
            "github": "https://github.com/lorisknodt/iot2_clm",
            "type": "Android · Solo",
            "device": "tablet",  # recordings are 800×1200, shown in a tablet frame
            "tour": [
                {"id": "shop",     "title": "Shop",
                 "text": "Browse by category, open a product, add it to the cart."},
                {"id": "checkout", "title": "Checkout",
                 "text": "Pick a saved address or enter a new one, with delivery instructions."},
                {"id": "payment",  "title": "3-D Secure payment",
                 "text": "Card payment through a secure web flow, confirmed in the app."},
                {"id": "orders",   "title": "Orders",
                 "text": "Order history with live status. Open one, cancel it if it has not shipped."},
            ],
            "screens": [
                {"file": "products", "alt": "Product list with category filters"},
                {"file": "product",  "alt": "Product detail with the add-to-cart button"},
                {"file": "cart",     "alt": "Cart with quantity controls and total"},
                {"file": "checkout", "alt": "Checkout: delivery address and instructions"},
                {"file": "payment",  "alt": "3-D Secure card payment form"},
                {"file": "success",  "alt": "Payment confirmed screen"},
                {"file": "orders",   "alt": "Order history with delivery statuses"},
                {"file": "cancel",   "alt": "Order detail with the cancel confirmation"},
            ],
        },
        {
            "id": "kilomo",
            "visual": "site", "accent": "#FFB547",
            "name": "Kilomo",
            "tagline": "Every business trip, already logged.",
            "description": (
                "Website and waitlist for an upcoming mileage log app for Belgium and France: trips recorded "
                "on the phone, the right official rate applied at the end of the month. A fully static Astro "
                "site, a waitlist on Cloudflare Pages Functions with a D1 database in the EU, self-hosted fonts "
                "and no third-party service, a mileage simulator and SEO guides where every figure is sourced. "
                "Lighthouse on mobile: performance 100."
            ),
            "tech": ["Astro", "JavaScript", "Cloudflare Pages", "Cloudflare D1", "SEO"],
            "lang": "Astro", "lang_color": "#FF5D01",
            "highlights": ["Lighthouse 100 on mobile", "EU-hosted waitlist", "Sourced SEO guides", "Mileage simulator"],
            "links": [{"label": "Visit kilomo.eu", "url": "https://kilomo.eu"}],
            "type": "Web · Solo · 2026",
            "site": {"url": "kilomo.eu", "cover": "hero"},
            "screens": [
                {"file": "hero",      "alt": "Kilomo home page", "w": 1280, "h": 800},
                {"file": "mobile",    "alt": "Kilomo home page on a phone", "w": 420, "h": 908},
                {"file": "simulator", "alt": "Mileage simulator", "w": 1280, "h": 800},
                {"file": "pricing",   "alt": "Pricing section", "w": 1280, "h": 800},
                {"file": "guide",     "alt": "Guide to the Belgian mileage allowance", "w": 1280, "h": 800},
            ],
        },
        {
            "id": "homeweb",
            "visual": "site", "accent": "#7FB2FF",
            "name": "home-web",
            "tagline": "A PLC-controlled house, run from the phone.",
            "description": (
                "A web interface for a house driven by a Beckhoff PLC, replacing SMS commands. Each floor is an "
                "interactive plan with lights, doors, windows, shutters and detectors live; the server reads the "
                "controller every second, and every command is a short pulse checked against a rules file the "
                "page cannot change. Two roles, plan editing from the page with 100 versions of history, a "
                "12-month log, and nothing exposed to the Internet: HTTPS only through Tailscale."
            ),
            "tech": ["Python", "FastAPI", "pyads · Beckhoff ADS", "JavaScript", "Tailscale", "systemd"],
            "lang": "Python", "lang_color": "#3572A5",
            "highlights": ["Live state every second", "Safe pulse commands", "Plan editor + history", "Not exposed to the Internet"],
            "github": "https://github.com/lorisknodt/home-web",
            "type": "Web · IoT · Solo · 2026",
            "site": {"url": "home-web · demo mode", "cover": "desktop"},
            "screens": [
                {"file": "desktop",    "alt": "Ground floor plan with lights on", "w": 1280, "h": 800},
                {"file": "phone",      "alt": "House, lights, actions and a window sheet on phones", "w": 1280, "h": 682},
                {"file": "phone-dark", "alt": "The same screens in dark theme", "w": 1280, "h": 682},
                {"file": "edit",       "alt": "Edit mode: adding a device on the plan", "w": 1280, "h": 800},
                {"file": "logs",       "alt": "Log of logins, commands and doors", "w": 1280, "h": 800},
            ],
        },
        {
            "id": "ann",
            "visual": "ann", "accent": "#FF8A3D",
            "name": "ANN — Neural Network",
            "tagline": "Trained & optimized Keras neural network.",
            "description": (
                "Machine learning project implementing and optimizing an Artificial Neural Network. "
                "Covers data preparation, architecture, training, hyperparameter tuning and model export."
            ),
            "tech": ["Python", "Keras", "TensorFlow", "Jupyter", "NumPy"],
            "lang": "Jupyter Notebook", "lang_color": "#DA5B0B",
            "highlights": ["Keras export", "Hyperparameter tuning", "Data pipeline"],
            "github": "https://github.com/lorisknodt/IA_ANN",
            "type": "ML · Solo",
        },
        {
            "id": "vr",
            "visual": "vr", "accent": "#3DDC84",
            "name": "VR Horror Game",
            "tagline": "Immersive VR horror experience in Unity.",
            "description": (
                "A virtual reality horror game developed in Unity using C#. "
                "Explores VR interaction design, spatial audio and immersive environment building."
            ),
            "tech": ["Unity", "C#", "VR", "3D Modeling", "Spatial Audio"],
            "lang": "C#", "lang_color": "#178600",
            "highlights": ["VR interactions", "Unity engine", "Spatial audio"],
            "github": "https://github.com/TonyVandeWiele/PROJET_VR_HORROR_HEPL",
            "type": "VR · Team",
        },
    ],
    "experience": [
        {
            "role": "Fullstack Developer Intern",
            "company": "NetBee",
            "location": "Grace-Hollogne, BE",
            "period": "Jan 2024 – May 2024",
            "description": "React JS dashboard for real-time data visualization and REST API design.",
            "tags": ["React JS", "REST API", "Fullstack"],
        },
        {
            "role": "Industrial Assembler",
            "company": "Automation & Robotics",
            "location": "Lambermont, BE",
            "period": "Jul 2019 – Jul 2026",
            "description": "Assembly of industrial machinery — hands-on production environment experience.",
            "tags": ["Industrial", "Hardware"],
        },
    ],
    "education": [
        {
            "degree": "Master — Computer Systems Architecture",
            "school": "HEPL · ISIL, Liège",
            "period": "2024 – present",
            "details": "120 ECTS · Networking, cybersecurity, cloud, Big Data & ML, IoT, VR",
        },
        {
            "degree": "Bachelor — Computer Science & Systems",
            "school": "HEPL, Seraing",
            "period": "2021 – 2024",
            "details": "Industrial IT · Programming, databases, TCP/IP, OS",
        },
        {
            "degree": "CESS — Modern Languages & Economics",
            "school": "PDS Eupen",
            "period": "2015 – 2021",
            "details": "",
        },
    ],
    "languages": [
        {"lang": "French",  "level": "Native",         "pct": 100},
        {"lang": "German",  "level": "Native",         "pct": 100},
        {"lang": "English", "level": "Advanced B2/C1", "pct": 85},
    ],
}


STATIC_DIR = Path(__file__).parent / "static"


@lru_cache(maxsize=16)
def _content_hash(folder: Path, signature: tuple) -> str:
    digest = hashlib.sha1()
    for rel, *_ in signature:
        digest.update(rel.encode())
        digest.update((folder / rel).read_bytes())
    return digest.hexdigest()[:10]


def asset_version(folder: Path) -> str:
    """Short hash of a folder's files, appended to URLs (?v=) so they can be cached long.

    Based on content, not dates: a fresh checkout (e.g. on GitHub Actions) keeps the same
    version as long as nothing changed. Re-hashes only when a name, size or mtime changes.
    """
    signature = tuple(sorted(
        (str(f.relative_to(folder)), f.stat().st_size, f.stat().st_mtime_ns)
        for f in folder.rglob("*") if f.is_file()
    ))
    return _content_hash(folder, signature)


TEMPLATES_DIR = Path(__file__).parent / "templates"


def content_security_policy() -> str:
    """Security rules of the page (a <meta> tag: GitHub Pages cannot send headers).

    Everything comes from this site; no other server. The one inline script (theme set before
    first paint) is allowed by its hash, computed here so the rule follows any edit of it.
    Inline style attributes are allowed (per-project colours), inline <style> blocks are not.
    The Ripida demo in its iframe has its own, separate rules.
    """
    import base64
    import re
    page = (TEMPLATES_DIR / "index.html").read_text(encoding="utf-8")
    scripts = re.findall(r"<script>(.*?)</script>", page, re.S)
    hashes = " ".join(
        "'sha256-" + base64.b64encode(hashlib.sha256(s.encode("utf-8")).digest()).decode() + "'"
        for s in scripts
    )
    return "; ".join([
        "default-src 'none'",
        f"script-src 'self' {hashes}",
        "style-src 'self'",
        "style-src-attr 'unsafe-inline'",
        "img-src 'self' data:",
        "media-src 'self'",
        "font-src 'self'",
        "connect-src 'self'",
        "frame-src 'self'",
        "manifest-src 'self'",
        "object-src 'none'",
        "base-uri 'self'",
        "form-action 'none'",
        "upgrade-insecure-requests",
    ])


def view_data() -> dict:
    """Derive the small presentation helpers the template needs from `data`."""
    before, hl, after = data["tagline"].partition(data["tagline_highlight"])
    return {
        **data,
        "tagline_parts": (before, hl, after),
        "csp": content_security_policy(),
        "statement_words": [
            {"text": w.strip("*"), "hl": w.startswith("*")}
            for w in data["statement"].split()
        ],
        "year": date.today().year,
        "media_v": asset_version(STATIC_DIR / "media"),
        "code_v": asset_version(STATIC_DIR / "css")[:5] + asset_version(STATIC_DIR / "js")[:5],
    }


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(request, "index.html", view_data())
