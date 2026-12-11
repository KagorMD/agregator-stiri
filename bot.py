import html
import json
import os
import random
import re
import time
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from urllib.parse import urljoin, urlparse
from curl_cffi import requests as cffi_requests
from google import genai

FUS_SITE = ZoneInfo("Europe/Chisinau")

# 1. Lista surselor (pagini / secțiuni de știri, fără RSS)
SURSE_PAGINI = [
# --- ROMÂNIA ---
    # Actualitate, Politică & Investigații
    {"nume": "Digi24", "url": "https://www.digi24.ro/stiri", "regiune": "RO"},    
    {"nume": "Adevărul", "url": "https://adevarul.ro/stiri-interne", "regiune": "RO"},    
    {"nume": "Știrile ProTV", "url": "https://stirileprotv.ro/stiri/actualitate/", "regiune": "RO"},
    {"nume": "Observator News", "url": "https://observatornews.ro/", "regiune": "RO"},
    {"nume": "Antena 3 CNN", "url": "https://www.antena3.ro/actualitate", "regiune": "RO"},
    {"nume": "Euronews România", "url": "https://www.euronews.ro/", "regiune": "RO"},
    {"nume": "News.ro", "url": "https://www.news.ro/", "regiune": "RO"},
    {"nume": "SpotMedia", "url": "https://spotmedia.ro/stiri", "regiune": "RO"},
    {"nume": "Ziare.com", "url": "https://ziare.com/stiri-actualitate", "regiune": "RO"},
    {"nume": "Gândul", "url": "https://www.gandul.ro/actualitate", "regiune": "RO"},
    {"nume": "DCNews", "url": "https://www.dcnews.ro/", "regiune": "RO"},
    {"nume": "Europa Liberă România", "url": "https://romania.europalibera.org/", "regiune": "RO"},
    {"nume": "Recorder", "url": "https://recorder.ro/", "regiune": "RO"},
    {"nume": "PressOne", "url": "https://pressone.ro/", "regiune": "RO"},
    {"nume": "Snoop", "url": "https://snoop.ro/", "regiune": "RO"},
    {"nume": "Context.ro", "url": "https://context.ro/", "regiune": "RO"},    
    {"nume": "Mediafax", "url": "https://www.mediafax.ro/", "regiune": "RO"},

    # Economie, Finanțe & Energie    
    {"nume": "Economica.net", "url": "https://www.economica.net/category/economie", "regiune": "RO"},    
    {"nume": "CursDeGuvernare", "url": "https://cursdeguvernare.ro/", "regiune": "RO"},
    {"nume": "Economedia", "url": "https://economedia.ro/", "regiune": "RO"},
    {"nume": "Bursa.ro", "url": "https://www.bursa.ro/", "regiune": "RO"},
    {"nume": "e-nergia.ro", "url": "https://e-nergia.ro/", "regiune": "RO"},

    # Știință, Tehnologie & Inovare
    {"nume": "Go4it", "url": "https://www.go4it.ro/", "regiune": "RO"},
    {"nume": "Start-up.ro", "url": "https://start-up.ro/", "regiune": "RO"},
    {"nume": "Playtech", "url": "https://playtech.ro/", "regiune": "RO"},
    {"nume": "Zona IT", "url": "https://zonait.ro/", "regiune": "RO"},
    {"nume": "Știință & Tehnică", "url": "https://stiintasitehnica.com/", "regiune": "RO"},
    {"nume": "Edupedu", "url": "https://www.edupedu.ro/", "regiune": "RO"},    

    # Natură, Mediu & Agricultură
    {"nume": "Green Report", "url": "https://www.green-report.ro/", "regiune": "RO"},
    {"nume": "InfoClima", "url": "https://www.infoclima.ro/", "regiune": "RO"},    
    {"nume": "Agrointeligența", "url": "https://agrointel.ro/", "regiune": "RO"},

    # Sport
    {"nume": "Gazeta Sporturilor", "url": "https://www.gsp.ro/", "regiune": "RO"},
    {"nume": "Digi Sport", "url": "https://www.digisport.ro/fotbal", "regiune": "RO"},
    {"nume": "Golazo.ro", "url": "https://golazo.ro/", "regiune": "RO"},
    {"nume": "Sport.ro", "url": "https://www.sport.ro/", "regiune": "RO"},

# --- REPUBLICA MOLDOVA ---
    {"nume": "TV8", "url": "https://tv8.md/", "regiune": "MD"},
    {"nume": "Agora.md", "url": "https://agora.md/", "regiune": "MD"},    
    {"nume": "ProTV Chișinău", "url": "https://protv.md/", "regiune": "MD"},
    {"nume": "IPN", "url": "https://www.ipn.md/ro/noutati", "regiune": "MD"},
    {"nume": "UNIMEDIA", "url": "https://unimedia.info/", "regiune": "MD"},
    {"nume": "Realitatea.md", "url": "https://realitatea.md/stiri/", "regiune": "MD"},    
    {"nume": "Deschide.md", "url": "https://deschide.md/", "regiune": "MD"},
    {"nume": "Noi.md", "url": "https://noi.md/md", "regiune": "MD"},
    {"nume": "Bani.md", "url": "https://bani.md/", "regiune": "MD"},
    {"nume": "cna.md", "url": "https://cna.md/", "regiune": "MD"},    
    {"nume": "Știri.md", "url": "https://stiri.md/", "regiune": "MD"},
    {"nume": "Point.md", "url": "https://point.md/ro/", "regiune": "MD"},
    {"nume": "Jurnal.md", "url": "https://www.jurnal.md/", "regiune": "MD"},    
    {"nume": "Radio Europa Liberă", "url": "https://moldova.europalibera.org/", "regiune": "MD"},    
    {"nume": "Moldova 1 (TRM)", "url": "https://moldova1.md/", "regiune": "MD"},
    {"nume": "Ziarul Național", "url": "https://www.ziarulnational.md/", "regiune": "MD"},
    {"nume": "Timpul.md", "url": "https://timpul.md/", "regiune": "MD"},
    {"nume": "Mold-Street", "url": "https://www.mold-street.com/", "regiune": "MD"},
    {"nume": "Diez.md", "url": "https://diez.md/", "regiune": "MD"},
    {"nume": "RISE Moldova", "url": "https://www.rise.md/", "regiune": "MD"},
    {"nume": "CU SENS", "url": "https://cusens.md/", "regiune": "MD"},
    {"nume": "Moldfootball", "url": "https://moldfootball.com/", "regiune": "MD"},
    {"nume": "SP Bălți", "url": "https://esp.md/ro", "regiune": "MD"},

# --- INTERNAȚIONALE ---
    # General & Politică internațională
    {"nume": "BBC News", "url": "https://www.bbc.com/", "regiune": "INT"},
    {"nume": "The Guardian World", "url": "https://www.theguardian.com/world", "regiune": "INT"},
    {"nume": "Euronews", "url": "https://www.euronews.com/news", "regiune": "INT"},
    {"nume": "DW World", "url": "https://www.dw.com/en/top-stories/s-9097", "regiune": "INT"},      
    {"nume": "Al Jazeera", "url": "https://www.aljazeera.com/news/", "regiune": "INT"},
    {"nume": "Channel 4 News", "url": "https://www.channel4.com/news/", "regiune": "INT"},
    {"nume": "Politico Europe", "url": "https://www.politico.eu/latest", "regiune": "INT"},
    {"nume": "NPR World", "url": "https://www.npr.org/sections/world/", "regiune": "INT"},
    {"nume": "ABC News International", "url": "https://abcnews.go.com/International", "regiune": "INT"},
    {"nume": "CBS News World", "url": "https://www.cbsnews.com/world/", "regiune": "INT"},
    {"nume": "Independent World", "url": "https://www.independent.co.uk/news/world", "regiune": "INT"},
    # Economie & Finanțe globale
    {"nume": "CNBC World", "url": "https://www.cnbc.com/world/", "regiune": "INT"},
    {"nume": "Yahoo Finance", "url": "https://finance.yahoo.com/news/", "regiune": "INT"},    
    {"nume": "Business Insider", "url": "https://www.businessinsider.com/latest", "regiune": "INT"},    
    {"nume": "Quartz", "url": "https://qz.com/latest", "regiune": "INT"},
    {"nume": "Euronews Business", "url": "https://www.euronews.com/business", "regiune": "INT"},
    # Știință, Spațiu & Cercetare
    {"nume": "ScienceDaily", "url": "https://www.sciencedaily.com/news/top/science/", "regiune": "INT"},    
    {"nume": "Live Science", "url": "https://www.livescience.com/news", "regiune": "INT"},
    {"nume": "New Scientist", "url": "https://www.newscientist.com/subject/space/", "regiune": "INT"},
    {"nume": "Space.com", "url": "https://www.space.com/news", "regiune": "INT"},
    {"nume": "NASA News", "url": "https://www.nasa.gov/news/all-news/", "regiune": "INT"},
    {"nume": "Quanta Magazine", "url": "https://www.quantamagazine.org/", "regiune": "INT"},
    # Natură, Mediu, Climă & Energie verde
    {"nume": "The Guardian Environment", "url": "https://www.theguardian.com/uk/environment", "regiune": "INT"},
    {"nume": "Mongabay", "url": "https://news.mongabay.com/", "regiune": "INT"},
    {"nume": "Inside Climate News", "url": "https://insideclimatenews.org/", "regiune": "INT"},
    {"nume": "Carbon Brief", "url": "https://www.carbonbrief.org/", "regiune": "INT"},
    {"nume": "Yale Environment 360", "url": "https://e360.yale.edu/", "regiune": "INT"},
    {"nume": "Euronews Green", "url": "https://www.euronews.com/green", "regiune": "INT"},
    {"nume": "CleanTechnica", "url": "https://cleantechnica.com/", "regiune": "INT"},
    # Tehnologie & Inovare
    {"nume": "TechCrunch", "url": "https://techcrunch.com/", "regiune": "INT"},
    {"nume": "Ars Technica", "url": "https://arstechnica.com/", "regiune": "INT"},
    {"nume": "ZDNET", "url": "https://www.zdnet.com/", "regiune": "INT"},
    {"nume": "MIT Tech Review", "url": "https://www.technologyreview.com/", "regiune": "INT"},
    {"nume": "The Verge", "url": "https://www.theverge.com/tech", "regiune": "INT"},
    {"nume": "Wired", "url": "https://www.wired.com/most-recent/", "regiune": "INT"},
    {"nume": "IEEE Spectrum", "url": "https://spectrum.ieee.org/", "regiune": "INT"},
    {"nume": "Engadget", "url": "https://www.engadget.com/news/", "regiune": "INT"},
]

FISIER_STIRI = "stiri.json"
FISIER_ISTORIC = "istoric_linkuri.json"
FISIER_HTML = "index.html"
MAX_STIRI = 700
MAX_ISTORIC_LINKURI = 5000
MAX_STIRI_SSR = 24
MAX_STIRI_PER_RULARE = 15
MAX_SURSE_VERIFICATE = len(SURSE_PAGINI)

MODELE_GEMINI = [
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
    "gemini-3.6-flash",
    "gemini-3.8-flash"
]

MAX_INCERCARI_PER_MODEL = 1
PAUZA_RETRY_SEC = 2

CUVINTE_RECLAME = [
    "advertorial", "sponsorizat", "publicitate", "parteneriat",
    "concurs", "cod promo", "cod promotional", "cod promoțional",
    "oferta speciala", "ofertă specială", "oferte speciale",
    "reducere", "reduceri", "cazinou", "casino", "pariuri",
    "rotiri gratuite", "bonus fara depunere", "bonus fără depunere",
    "free spins", "jackpot", "promo", "/advertorial", "/sponsorizat",
    "/promo", "/publicitate", "utm_source=advertorial",
    "utm_medium=cpc", "utm_medium=affiliate", "continut-platit",
    "emag","/tag/", "/categorie/", "/category/", "/autor/", "/author/",
    "/video/", "/galerie/", "/search", "/live", "/fm", "/radio",
    "/asculta", "/emisiuni", "/podcast", "/contact", "/despre",
    "/confidentialitate", "/termeni", "/cookies","gateway"
]

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

def curata_html(text):
    if not text:
        return ""
    text_fara_taguri = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", text_fara_taguri).strip()

def este_reclama(titlu, descriere, link):
    text_complet = f"{titlu} {descriere} {link}".lower()
    return any(cuvant in text_complet for cuvant in CUVINTE_RECLAME)

def este_url_sigur(url, permite_relativ=False):
    if not url or not isinstance(url, str):
        return False
    trimmed = url.strip()
    if permite_relativ and trimmed.startswith("/") and not trimmed.startswith("//"):
        return True
    try:
        parsed = urlparse(trimmed)
        return parsed.scheme in ("http", "https") and bool(parsed.netloc)
    except Exception:
        return False

def incarca_stiri_existente():
    if os.path.exists(FISIER_STIRI):
        with open(FISIER_STIRI, "r", encoding="utf-8") as f:
            try:
                date = json.load(f)
                if isinstance(date, list):
                    return [
                        s for s in date
                        if not este_reclama(
                            s.get("titlu", ""),
                            s.get("rezumat", ""),
                            s.get("link", "")
                        )
                    ]
            except json.JSONDecodeError:
                return []
    return []

def incarca_istoric_linkuri():
    if os.path.exists(FISIER_ISTORIC):
        with open(FISIER_ISTORIC, "r", encoding="utf-8") as f:
            try:
                date = json.load(f)
                if isinstance(date, list):
                    return [str(u) for u in date if u]
            except json.JSONDecodeError:
                return []
    return []

def salveaza_istoric_linkuri(lista_linkuri):
    with open(FISIER_ISTORIC, "w", encoding="utf-8") as f:
        json.dump(lista_linkuri[:MAX_ISTORIC_LINKURI], f, ensure_ascii=False, indent=2)

def este_eroare_temporara_sau_model(mesaj_eroare):
    text = mesaj_eroare.lower()
    return any(cod in text for cod in [
        "503", "unavailable", "high demand",
        "429", "resource_exhausted", "too many requests",
        "404", "not_found", "not found"
    ])

def pregateste_titlu_si_fallback(titlu_initial, descriere, nume_sursa):
    titlu_curat = curata_html(titlu_initial).strip()
    if not titlu_curat or titlu_curat.lower() == nume_sursa.strip().lower():
        titlu_curat = (
            (descriere[:90].rsplit(" ", 1)[0] + "...")
            if len(descriere) > 90
            else (descriere or f"Știre din {nume_sursa}")
        )
    rezumat_fallback = descriere[:220] + "..." if len(descriere) > 220 else descriere
    return titlu_curat, rezumat_fallback

def proceseaza_lot_ai(articole_brute):
    pregătite = []
    for art in articole_brute:
        titlu_curat, rezumat_fb = pregateste_titlu_si_fallback(
            art["titlu_initial"], art["descriere"], art["sursa"]
        )
        pregătite.append({
            "sursa": art["sursa"],
            "titlu_curat": titlu_curat,
            "descriere": art["descriere"],
            "rezumat_fb": rezumat_fb
        })

    elemente_text = "\n".join(
        f'- index: {i}, sursa: "{item["sursa"]}", titlu_initial: "{item["titlu_curat"]}", text: "{item["descriere"][:350]}"'
        for i, item in enumerate(pregătite)
    )

    prompt = (
        "Ești un editor de știri cu experiență în presa în limba română. Primești o listă de știri din diverse surse (unele pot fi în engleză sau altă limbă).\n"
        "Traduce și adaptează natural în limba română corectă, fluentă și firească (evită traducerile mot-à-mot, calchiurile din engleză și exprimările greoaie; păstrează corect numele proprii, instituțiile, orașele și termenii cunoscuți).\n"
        "Generează un răspuns STRICT în format JSON valid (o listă de obiecte), fără text extra sau ```json.\n"
        "Fiecare obiect din listă trebuie să aibă cheile:\n"
        '- "index": numărul întreg al știrii din intrare\n'
        '- "titlu": titlu nou, clar, natural și informativ (max 10-12 cuvinte), în limba română, NICIODATĂ identic cu numele sursei\n'
        '- "rezumat": rezumatul știrii în maxim 2-3 propoziții scurte, clare și obiective, în limba română\n\n'
        f"Știri:\n{elemente_text}"
    )

    for model_nume in MODELE_GEMINI:
        for incercare in range(1, MAX_INCERCARI_PER_MODEL + 1):
            try:
                response = client.models.generate_content(
                    model=model_nume,
                    contents=prompt,
                )
                brut = (response.text or "").strip() if response else ""
                if brut:
                    brut_json = re.sub(r"^```(?:json)?\s*|\s*```$", "", brut, flags=re.IGNORECASE).strip()
                    lista_ai = json.loads(brut_json)
                    if isinstance(lista_ai, list):
                        rezultate_map = {}
                        for elem in lista_ai:
                            if not isinstance(elem, dict) or not isinstance(elem.get("index"), int):
                                continue
                            idx = elem["index"]
                            if 0 <= idx < len(pregătite):
                                sursa_item = pregătite[idx]["sursa"]
                                titlu_ai = curata_html(str(elem.get("titlu", ""))).strip()
                                rezumat_ai = curata_html(str(elem.get("rezumat", ""))).strip()
                                if titlu_ai and titlu_ai.lower() != sursa_item.strip().lower() and rezumat_ai:
                                    rezultate_map[idx] = (titlu_ai, rezumat_ai)
                        if rezultate_map:
                            print(f"    [OK] Lot de {len(pregătite)} știri procesat într-o singură cerere cu {model_nume} ({len(rezultate_map)} actualizate cu AI).")
                            return [
                                rezultate_map.get(i, (item["titlu_curat"], item["rezumat_fb"]))
                                for i, item in enumerate(pregătite)
                            ]
            except Exception as e:
                mesaj = str(e)
                print(f"    [WARN] Model {model_nume} (încercarea {incercare}/{MAX_INCERCARI_PER_MODEL}): {mesaj[:160]}")
                if este_eroare_temporara_sau_model(mesaj) and incercare < MAX_INCERCARI_PER_MODEL:
                    time.sleep(PAUZA_RETRY_SEC)
                    continue
                break

    print("    [FALLBACK] Niciun model nu a răspuns pentru lot; păstrez titlurile și descrierile extrase.")
    return [(item["titlu_curat"], item["rezumat_fb"]) for item in pregătite]

def descarca_html(url, max_bytes=400000):
    if not este_url_sigur(url):
        return ""
    try:
        resp = cffi_requests.get(
            url,
            impersonate="chrome",
            timeout=10,
            headers={
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "ro-RO,ro;q=0.9,en;q=0.8",
            },
        )
        if resp.status_code == 200:
            return resp.text[:max_bytes]
        print(f"    [HTTP {resp.status_code}] {url}")
        return ""
    except Exception as e:
        print(f"    [ERR] {url} -> {type(e).__name__}: {e}")
        return ""

CUVINTE_EXCLUDE_URL = [
    "/tag/", "/categorie/", "/autor/", "/video/", "/galerie/", "/search",
    "/live", "/fm", "/radio", "/asculta", "/emisiuni", "/podcast",
    "/contact", "/despre", "/confidentialitate", "/termeni", "/cookies"
]

CUVINTE_TITLU_INVALID = [
    "digi24 fm", "ascultă live", "asculta live", "radio live", "live stream",
    "știri pe scurt", "actualitate", "ultimele știri"
]

def pare_link_articol(parsed):
    path = parsed.path.strip("/")
    if len(path) < 12:
        return False
    slug = path.split("/")[-1]
    are_slug_articol = slug.count("-") >= 2
    are_cifre = bool(re.search(r"\d{2,}", path))
    return are_slug_articol or are_cifre

def extrage_linkuri_din_pagina(html_pagina, url_baza, limita=8):
    linkuri = []
    domeniu_baza = urlparse(url_baza).netloc.replace("www.", "")
    html_curat = re.sub(r"<!--.*?-->", "", html_pagina, flags=re.DOTALL)

    for match in re.finditer(r'<a[^>]+href=["\']([^"\']+)["\']', html_curat, flags=re.IGNORECASE):
        href = html.unescape(match.group(1).strip())
        if not href or href.startswith(("#", "mailto:", "javascript:", "tel:")):
            continue
        full_url = urljoin(url_baza, href).split("#")[0].rstrip("/")
        parsed = urlparse(full_url)
        domeniu_link = parsed.netloc.replace("www.", "")
        path_low = parsed.path.lower()

        if domeniu_link != domeniu_baza:
            continue
        if any(x in path_low for x in CUVINTE_EXCLUDE_URL):
            continue
        if not pare_link_articol(parsed):
            continue
        if full_url not in linkuri:
            linkuri.append(full_url)
        if len(linkuri) >= limita:
            break

    return linkuri

def este_imagine_generica(img_url):
    low = (img_url or "").lower()
    return any(x in low for x in [
        "logo", "default", "placeholder", "avatar", "favicon",
        "digi24-fm", "radio", "live-stream", "banner-default"
    ])

def extrage_detalii_articol(url_articol):
    html_art = descarca_html(url_articol, max_bytes=250000)
    if not html_art:
        return "", "", ""

    titlu = ""
    m_og_title = re.search(
        r'<meta[^>]+property=["\']og:title["\'][^>]+content=["\']([^"\']+)["\']',
        html_art,
        flags=re.IGNORECASE
    ) or re.search(
        r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:title["\']',
        html_art,
        flags=re.IGNORECASE
    )
    if m_og_title:
        titlu = curata_html(html.unescape(m_og_title.group(1)))
    if not titlu:
        m_h1 = re.search(r'<h1[^>]*>(.*?)</h1>', html_art, flags=re.IGNORECASE | re.DOTALL)
        if m_h1:
            titlu = curata_html(html.unescape(m_h1.group(1)))

    # Dacă titlul pare de radio / live / secțiune generică, îl respingem
    titlu_low = titlu.lower()
    if not titlu or any(bad in titlu_low for bad in CUVINTE_TITLU_INVALID):
        return "", "", ""

    descriere = ""
    m_desc = re.search(
        r'<meta[^>]+(?:name|property)=["\'](?:description|og:description)["\'][^>]+content=["\']([^"\']+)["\']',
        html_art,
        flags=re.IGNORECASE
    ) or re.search(
        r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+(?:name|property)=["\'](?:description|og:description)["\']',
        html_art,
        flags=re.IGNORECASE
    )
    if m_desc:
        descriere = curata_html(html.unescape(m_desc.group(1)))

    # Dacă nu are deloc descriere utilă, probabil nu e un articol complet
    if len(descriere) < 40:
        return "", "", ""

    imagine = ""
    m_img = re.search(
        r'<meta[^>]+(?:property|name)=["\'](?:og:image|twitter:image)["\'][^>]+content=["\']([^"\']+)["\']',
        html_art,
        flags=re.IGNORECASE
    ) or re.search(
        r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+(?:property|name)=["\'](?:og:image|twitter:image)["\']',
        html_art,
        flags=re.IGNORECASE
    )
    if m_img:
        img_url = urljoin(url_articol, html.unescape(m_img.group(1).strip()))
        if not este_imagine_generica(img_url):
            if img_url.startswith("http://"):
                img_url = img_url.replace("http://", "https://", 1)
            img_url = re.sub(r"/ace/standard/\d+/", "/ace/standard/1024/", img_url)
            img_url = re.sub(r"-\d{2,4}x\d{2,4}(\.(?:jpg|jpeg|png|webp))$", r"\1", img_url, flags=re.IGNORECASE)
            imagine = img_url

    return titlu, descriere, imagine

def formateaza_data_ssr(valoare_data):
    if not valoare_data:
        return ""
    try:
        dt = datetime.fromisoformat(str(valoare_data).replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        dt_local = dt.astimezone(FUS_SITE)
        return dt_local.strftime("%d.%m.%Y %H:%M")
    except Exception:
        return str(valoare_data)

def eticheta_regiune(cod):
    c = str(cod or "RO").upper()
    if c == "MD":
        return "Moldova"
    if c == "INT":
        return "Internațional"
    return "România"

def construieste_card_html(stire):
    sursa = html.escape(str(stire.get("sursa") or "Sursă"))
    regiune_raw = str(stire.get("regiune") or "RO").upper()
    regiune = html.escape(regiune_raw if regiune_raw in ("RO", "MD", "INT") else "RO", quote=True)
    eticheta_reg = html.escape(eticheta_regiune(regiune_raw))
    titlu = html.escape(str(stire.get("titlu") or ""))
    rezumat = html.escape(str(stire.get("rezumat") or ""))
    data_raw = str(stire.get("data") or "")
    data_afisata = html.escape(formateaza_data_ssr(data_raw))
    data_attr = html.escape(data_raw, quote=True)

    imagine_raw = str(stire.get("imagine") or "").strip()
    img_html = ""
    if este_url_sigur(imagine_raw, permite_relativ=True):
        img_src = html.escape(imagine_raw, quote=True)
        img_html = (
            f'<img src="{img_src}" alt="" loading="lazy" decoding="async" '
            f'onerror="this.style.display=\'none\'">'
        )

    link_raw = str(stire.get("link") or "").strip()
    link_href = html.escape(link_raw, quote=True) if este_url_sigur(link_raw, permite_relativ=False) else "#"

    return (
        f'<article class="card" data-regiune="{regiune}">'
        f'<div>'
        f'{img_html}'
        f'<div class="card-body">'
        f'<div class="meta"><span class="badge">{eticheta_reg}</span><span data-data-iso="{data_attr}">{data_afisata}</span></div>'
        f'<h2>{titlu}</h2>'
        f'<p>{rezumat}</p>'
        f'</div>'
        f'</div>'
        f'<div class="card-footer">'
        f'<a class="btn-sursa" href="{link_href}" target="_blank" rel="noopener noreferrer nofollow">Citește pe {sursa} →</a>'
        f'</div>'
        f'</article>'
    )

def injecteaza_in_index_html(toate_stirile, data_actualizare):
    if not os.path.exists(FISIER_HTML):
        print(f"    [WARN] Nu am găsit {FISIER_HTML} pentru injectare HTML.")
        return

    with open(FISIER_HTML, "r", encoding="utf-8") as f:
        continut_html = f.read()

    start_stiri = "<!-- START_STIRI -->"
    end_stiri = "<!-- END_STIRI -->"
    if start_stiri not in continut_html or end_stiri not in continut_html:
        print(f"    [WARN] Marcajele {start_stiri} / {end_stiri} lipsesc din {FISIER_HTML}.")
        return

    stiri_ssr = toate_stirile[:MAX_STIRI_SSR]
    cards_html = "".join(construieste_card_html(s) for s in stiri_ssr) if stiri_ssr else "<p>Nicio știre disponibilă încă.</p>"

    pattern_stiri = re.compile(
        rf"({re.escape(start_stiri)}).*?({re.escape(end_stiri)})",
        flags=re.DOTALL,
    )
    continut_nou = pattern_stiri.sub(rf"\g<1>{cards_html}\g<2>", continut_html, count=1)

    start_upd = "<!-- START_ACTUALIZARE -->"
    end_upd = "<!-- END_ACTUALIZARE -->"
    if start_upd in continut_nou and end_upd in continut_nou:
        text_upd = html.escape(f"Actualizat la {data_actualizare}")
        pattern_upd = re.compile(
            rf"({re.escape(start_upd)}).*?({re.escape(end_upd)})",
            flags=re.DOTALL,
        )
        continut_nou = pattern_upd.sub(rf"\g<1>{text_upd}\g<2>", continut_nou, count=1)

    with open(FISIER_HTML, "w", encoding="utf-8") as f:
        f.write(continut_nou)

    print(f"    [OK] Injectat {len(stiri_ssr)} știri și data '{data_actualizare}' în {FISIER_HTML}.")

def actualizeaza_sitemap(data_iso):
    continut_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>https://musteata.com/</loc>
    <lastmod>{data_iso}</lastmod>
    <changefreq>hourly</changefreq>
    <priority>1.0</priority>
  </url>
</urlset>
"""
    with open("sitemap.xml", "w", encoding="utf-8") as f:
        f.write(continut_xml)
    print("    [OK] Actualizat sitemap.xml.")


def ruleaza_bot():
    stiri_existente = incarca_stiri_existente()
    istoric_lista = incarca_istoric_linkuri()
    linkuri_existente = set(istoric_lista)
    for s in stiri_existente:
        if s.get("link"):
            linkuri_existente.add(s["link"].split("?")[0].rstrip("/"))

    # Verificăm când a apărut ultima dată fiecare sursă în stiri.json
    ultima_aparitie = {}
    for idx, stire in enumerate(stiri_existente):
        s_nume = stire.get("sursa")
        if s_nume and s_nume not in ultima_aparitie:
            ultima_aparitie[s_nume] = idx

    canditate_noi = []
    linkuri_noi_istoric = []
    surse_verificate = 0

    # Câte 5 știri din fiecare categorie (5 RO + 5 MD + 5 INT = 15)
    TINTA_PER_REGIUNE = {"RO": 5, "MD": 5, "INT": 5}

    for regiune_cod, limita_reg in TINTA_PER_REGIUNE.items():
        surse_reg = [s for s in SURSE_PAGINI if s.get("regiune") == regiune_cod]
        random.shuffle(surse_reg)
        # Prioritizăm sursele care nu au mai avut știri de mult timp
        surse_reg.sort(key=lambda s: ultima_aparitie.get(s["nume"], 999999), reverse=True)

        gasite_reg = 0
        for sursa in surse_reg:
            if gasite_reg >= limita_reg:
                break

            surse_verificate += 1
            print(f"[{regiune_cod} {gasite_reg+1}/{limita_reg}] Verific pagina: {sursa['nume']}...")

            html_pagina = descarca_html(sursa["url"])
            if not html_pagina:
                print(f"  -> Nu am putut citi pagina {sursa['nume']}")
                continue

            linkuri_art = extrage_linkuri_din_pagina(html_pagina, sursa["url"], limita=8)

            for link in linkuri_art:
                link_curat = link.split("?")[0].rstrip("/")
                if not link_curat or link_curat in linkuri_existente:
                    continue

                titlu, descriere_curata, imagine = extrage_detalii_articol(link)
                if not titlu or not imagine:
                    linkuri_existente.add(link_curat)
                    linkuri_noi_istoric.append(link_curat)
                    continue

                if este_reclama(titlu, descriere_curata, link_curat):
                    print(f"  -> Sar peste reclamă: {titlu[:55]}...")
                    linkuri_existente.add(link_curat)
                    linkuri_noi_istoric.append(link_curat)
                    continue

                print(f"  -> Adaug în lot ({regiune_cod}): {titlu[:55]}...")
                canditate_noi.append({
                    "titlu_initial": titlu,
                    "descriere": descriere_curata,
                    "sursa": sursa["nume"],
                    "regiune": regiune_cod,
                    "link": link_curat,
                    "imagine": imagine,
                })
                linkuri_existente.add(link_curat)
                linkuri_noi_istoric.append(link_curat)
                gasite_reg += 1
                break

    # Amestecăm cele 15 știri noi ca să apară intercalate pe site (nu grupate pe regiuni)
    random.shuffle(canditate_noi)

    acum_utc = datetime.now(timezone.utc)
    data_iso_utc = acum_utc.strftime("%Y-%m-%dT%H:%M:%SZ")
    data_curenta = acum_utc.astimezone(FUS_SITE).strftime("%d.%m.%Y %H:%M")
    stiri_noi = []

    if canditate_noi:
        rezultate_ai = proceseaza_lot_ai(canditate_noi)
        for cand, (titlu_final, rezumat_final) in zip(canditate_noi, rezultate_ai):
            stiri_noi.append({
                "titlu": titlu_final,
                "rezumat": rezumat_final,
                "sursa": cand["sursa"],
                "regiune": cand.get("regiune", "RO"),
                "link": cand["link"],
                "imagine": cand["imagine"],
                "data": data_iso_utc
            })

    toate_stirile = (stiri_noi + stiri_existente)[:MAX_STIRI]
    a_fost_actualizare = bool(stiri_noi) or (len(toate_stirile) != len(stiri_existente))

    if a_fost_actualizare:
        with open(FISIER_STIRI, "w", encoding="utf-8") as f:
            json.dump(toate_stirile, f, ensure_ascii=False, indent=2)
        print(f"Salvat {FISIER_STIRI}: {len(stiri_noi)} știri noi (surse verificate: {surse_verificate}), {len(toate_stirile)} total.")
    else:
        print(f"Nicio știre nouă găsită după {surse_verificate} surse verificate.")

    if linkuri_noi_istoric:
        salveaza_istoric_linkuri(linkuri_noi_istoric + istoric_lista)

    injecteaza_in_index_html(toate_stirile, data_curenta)

    lastmod_sitemap = data_iso_utc
    if not a_fost_actualizare and os.path.exists("sitemap.xml"):
        with open("sitemap.xml", "r", encoding="utf-8") as f:
            match_lastmod = re.search(r"<lastmod>([^<]+)</lastmod>", f.read())
            if match_lastmod:
                lastmod_sitemap = match_lastmod.group(1).strip()

    actualizeaza_sitemap(lastmod_sitemap)

if __name__ == "__main__":
    ruleaza_bot()
