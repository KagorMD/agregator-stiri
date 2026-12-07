import html
import json
import os
import random
import re
import time
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from urllib.parse import urlparse
import feedparser
from google import genai
import urllib.request
from urllib.parse import urljoin
FUS_SITE = ZoneInfo("Europe/Chisinau")
# 1. Lista surselor RSS
SURSE_RSS = [
# --- ROMÂNIA ---
    {"nume": "Digi24", "url": "https://www.digi24.ro/rss", "regiune": "RO"},
    {"nume": "HotNews", "url": "https://hotnews.ro/feed", "regiune": "RO"},
    {"nume": "G4Media", "url": "https://www.g4media.ro/feed", "regiune": "RO"},
    {"nume": "Adevărul", "url": "https://adevarul.ro/rss", "regiune": "RO"},
    {"nume": "Libertatea", "url": "https://www.libertatea.ro/feed", "regiune": "RO"},
    {"nume": "Știrile ProTV", "url": "https://stirileprotv.ro/rss", "regiune": "RO"},
    {"nume": "Observator News", "url": "https://observatornews.ro/rss", "regiune": "RO"},
    {"nume": "Antena 3 CNN", "url": "https://www.antena3.ro/rss", "regiune": "RO"},
    {"nume": "Euronews România", "url": "https://www.euronews.ro/rss", "regiune": "RO"},
    {"nume": "Mediafax", "url": "https://www.mediafax.ro/rss", "regiune": "RO"},
    {"nume": "Agerpres", "url": "https://www.agerpres.ro/rss", "regiune": "RO"},
    {"nume": "News.ro", "url": "https://www.news.ro/rss", "regiune": "RO"},
    {"nume": "SpotMedia", "url": "https://spotmedia.ro/feed", "regiune": "RO"},
    {"nume": "PressOne", "url": "https://pressone.ro/feed", "regiune": "RO"},
    {"nume": "Recorder", "url": "https://recorder.ro/feed/", "regiune": "RO"},
    {"nume": "Snoop", "url": "https://snoop.ro/feed/", "regiune": "RO"},
    {"nume": "Context.ro", "url": "https://context.ro/feed/", "regiune": "RO"},
    {"nume": "Ziare.com", "url": "https://ziare.com/rss", "regiune": "RO"},
    {"nume": "Gândul", "url": "https://www.gandul.ro/feed", "regiune": "RO"},
    {"nume": "Evenimentul Zilei", "url": "https://evz.ro/feed", "regiune": "RO"},
    {"nume": "România Liberă", "url": "https://romanialibera.ro/feed/", "regiune": "RO"},
    {"nume": "Jurnalul Național", "url": "https://jurnalul.ro/rss", "regiune": "RO"},
    {"nume": "Cotidianul", "url": "https://www.cotidianul.ro/feed/", "regiune": "RO"},
    {"nume": "DCNews", "url": "https://dcnews.ro/feed", "regiune": "RO"},
    {"nume": "Stiripesurse.ro", "url": "https://www.stiripesurse.ro/rss", "regiune": "RO"},
    {"nume": "Aktual24", "url": "https://www.aktual24.ro/feed/", "regiune": "RO"},
    {"nume": "B1TV", "url": "https://www.b1tv.ro/feed", "regiune": "RO"},
    {"nume": "Realitatea.net", "url": "https://www.realitatea.net/rss", "regiune": "RO"},
    {"nume": "România TV", "url": "https://www.romaniatv.net/rss", "regiune": "RO"},
    {"nume": "Prima News", "url": "https://www.primanews.ro/rss", "regiune": "RO"},
    {"nume": "TVR Info", "url": "https://tvrinfo.ro/feed/", "regiune": "RO"},
    {"nume": "RFI România", "url": "https://www.rfi.ro/rss", "regiune": "RO"},
    {"nume": "Ziarul Financiar", "url": "https://www.zf.ro/rss", "regiune": "RO"},
    {"nume": "Profit.ro", "url": "https://www.profit.ro/rss", "regiune": "RO"},
    {"nume": "Economica.net", "url": "https://www.economica.net/feed", "regiune": "RO"},
    {"nume": "Wall-Street.ro", "url": "https://www.wall-street.ro/rss", "regiune": "RO"},
    {"nume": "StartupCafe", "url": "https://www.startupcafe.ro/rss", "regiune": "RO"},
    {"nume": "CursDeGuvernare", "url": "https://cursdeguvernare.ro/feed", "regiune": "RO"},
    {"nume": "Bursa.ro", "url": "https://www.bursa.ro/rss", "regiune": "RO"},
    {"nume": "Capital", "url": "https://www.capital.ro/feed", "regiune": "RO"},
    {"nume": "Forbes România", "url": "https://www.forbes.ro/feed", "regiune": "RO"},
    {"nume": "Business Magazin", "url": "https://www.businessmagazin.ro/rss", "regiune": "RO"},
    {"nume": "Gazeta Sporturilor", "url": "https://www.gsp.ro/rss", "regiune": "RO"},
    {"nume": "Digi Sport", "url": "https://www.digisport.ro/rss", "regiune": "RO"},
    {"nume": "ProSport", "url": "https://www.prosport.ro/feed", "regiune": "RO"},
    {"nume": "Fanatik", "url": "https://www.fanatik.ro/feed", "regiune": "RO"},
    {"nume": "Golazo.ro", "url": "https://golazo.ro/rss", "regiune": "RO"},
    {"nume": "iAMsport.ro", "url": "https://iamsport.ro/rss", "regiune": "RO"},
    {"nume": "Sport.ro", "url": "https://www.sport.ro/rss", "regiune": "RO"},
    {"nume": "Edupedu", "url": "https://www.edupedu.ro/feed/", "regiune": "RO"},
    {"nume": "Go4it", "url": "https://www.go4it.ro/feed", "regiune": "RO"},
    {"nume": "Zona IT", "url": "https://zonait.ro/feed/", "regiune": "RO"},
    {"nume": "Start-up.ro", "url": "https://start-up.ro/feed/", "regiune": "RO"},
    {"nume": "Dilema", "url": "https://dilemaveche.ro/rss", "regiune": "RO"},
    {"nume": "Republica", "url": "https://republica.ro/rss", "regiune": "RO"},
    {"nume": "Contributors", "url": "https://www.contributors.ro/feed/", "regiune": "RO"},
    {"nume": "Click!", "url": "https://click.ro/rss", "regiune": "RO"},
    {"nume": "Cancan", "url": "https://www.cancan.ro/feed", "regiune": "RO"},
    {"nume": "Playtech", "url": "https://playtech.ro/feed/", "regiune": "RO"},
    {"nume": "Știri de Cluj", "url": "https://www.stiridecluj.ro/rss", "regiune": "RO"},
    {"nume": "Ziarul de Iași", "url": "https://www.ziaruldeiasi.ro/rss", "regiune": "RO"},
    {"nume": "Turnul Sfatului", "url": "https://www.turnulsfatului.ro/rss", "regiune": "RO"},
    {"nume": "TION", "url": "https://www.tion.ro/feed/", "regiune": "RO"},
    {"nume": "BIHOREANUL", "url": "https://www.ebihoreanul.ro/rss", "regiune": "RO"},
    {"nume": "Ziua de Constanța", "url": "https://www.ziuaconstanta.ro/rss", "regiune": "RO"},
    {"nume": "BizBrașov", "url": "https://www.bizbrasov.ro/rss", "regiune": "RO"},

    # --- REPUBLICA MOLDOVA ---
    {"nume": "TV8", "url": "https://tv8.md/rss", "regiune": "MD"},
    {"nume": "Agora.md", "url": "https://agora.md/rss", "regiune": "MD"},
    {"nume": "NewsMaker", "url": "https://newsmaker.md/ro/feed/", "regiune": "MD"},
    {"nume": "Ziarul de Gardă", "url": "https://www.zdg.md/feed/", "regiune": "MD"},
    {"nume": "IPN", "url": "https://www.ipn.md/ro/feed", "regiune": "MD"},
    {"nume": "Moldova.org", "url": "https://moldova.org/feed/", "regiune": "MD"},
    {"nume": "UNIMEDIA", "url": "https://unimedia.info/ro/rss/all/", "regiune": "MD"},
    {"nume": "Realitatea.md", "url": "https://realitatea.md/feed/", "regiune": "MD"},
    {"nume": "Moldpres", "url": "https://moldpres.md/config/rss.php?lang=rom", "regiune": "MD"},
    {"nume": "Moldpres Sinteză", "url": "https://moldpres.md/rssSinteza.php?lang=rom", "regiune": "MD"},
    {"nume": "Publika.md", "url": "https://www.publika.md/rss", "regiune": "MD"},
    {"nume": "Deschide.md", "url": "https://deschide.md/ro/rss", "regiune": "MD"},
    {"nume": "Noi.md", "url": "https://noi.md/rss", "regiune": "MD"},
    {"nume": "Bani.md", "url": "https://bani.md/rss", "regiune": "MD"},

    # --- INTERNAȚIONALE ---
    {"nume": "BBC News", "url": "https://feeds.bbci.co.uk/news/world/rss.xml", "regiune": "INT"},
    {"nume": "BBC Business", "url": "https://feeds.bbci.co.uk/news/business/rss.xml", "regiune": "INT"},
    {"nume": "BBC Natură & Mediu", "url": "https://feeds.bbci.co.uk/news/science_and_environment/rss.xml", "regiune": "INT"},
    {"nume": "BBC Tehnologie", "url": "https://feeds.bbci.co.uk/news/technology/rss.xml", "regiune": "INT"},
    {"nume": "The Guardian Business", "url": "https://www.theguardian.com/uk/business/rss", "regiune": "INT"},
    {"nume": "The Guardian Natură", "url": "https://www.theguardian.com/uk/environment/rss", "regiune": "INT"},
    {"nume": "The Guardian Tech", "url": "https://www.theguardian.com/uk/technology/rss", "regiune": "INT"},
    {"nume": "Euronews", "url": "https://www.euronews.com/rss?level=vertical&name=news", "regiune": "INT"},
    {"nume": "DW World", "url": "https://rss.dw.com/xml/rss-en-world", "regiune": "INT"},
    {"nume": "Al Jazeera", "url": "https://www.aljazeera.com/xml/rss/all.xml", "regiune": "INT"}
]

FISIER_STIRI = "stiri.json"
FISIER_HTML = "index.html"
MAX_STIRI = 500               # Câte știri păstrăm pe site
MAX_STIRI_SSR = 24            # Câte știri injectăm direct în HTML pentru Google (SEO)
MAX_STIRI_PER_RULARE = 10     # Caută până găsește maximum 10 știri noi per rulare
MAX_SURSE_VERIFICATE = 20   # Se oprește din căutat după maximum 20 surse verificate

# Ordinea modelelor încercate (primul este principalul, următoarele sunt fallback)
MODELE_GEMINI = [
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
    "gemini-3.6-flash",
    "gemini-3.8-flash"
]

MAX_INCERCARI_PER_MODEL = 1   # O încercare pe model, apoi sare imediat la următorul
PAUZA_RETRY_SEC = 2           # Pauză scurtă (secunde) între reîncercări

CUVINTE_RECLAME = [
    "advertorial",
    "sponsorizat",
    "publicitate",
    "parteneriat",
    "concurs",
    "cod promo",
    "cod promotional",
    "cod promoțional",
    "oferta speciala",
    "ofertă specială",
    "oferte speciale",
    "reducere",
    "reduceri",
    "cazinou",
    "casino",
    "pariuri",
    "rotiri gratuite",
    "bonus fara depunere",
    "bonus fără depunere",
    "free spins",
    "jackpot",
    "promo",
    "/advertorial",
    "/sponsorizat",
    "/promo",
    "/publicitate",
    "utm_source=advertorial",
    "utm_medium=cpc",
    "utm_medium=affiliate",
    "continut-platit"
]

# Inițializare client Gemini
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
    """Trimite toate știrile noi (până la 10) într-un singur apel AI și întoarce (titlu, rezumat) pentru fiecare."""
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

    print("    [FALLBACK] Niciun model nu a răspuns pentru lot; păstrez titlurile și descrierile din RSS.")
    return [(item["titlu_curat"], item["rezumat_fb"]) for item in pregătite]

def curata_url_imagine(url):
    if not url:
        return ""
    if url.startswith("http://"):
        url = url.replace("http://", "https://", 1)
    url = re.sub(r"/ace/standard/\d+/", "/ace/standard/1024/", url)
    url = re.sub(r"-\d{2,4}x\d{2,4}(\.(?:jpg|jpeg|png|webp))$", r"\1", url, flags=re.IGNORECASE)
    return url

def extrage_og_image(link_articol):
    if not este_url_sigur(link_articol):
        return ""
    try:
        req = urllib.request.Request(
            link_articol,
            headers={"User-Agent": "Mozilla/5.0"}
        )
        with urllib.request.urlopen(req, timeout=4) as resp:
            html_head = resp.read(45000).decode("utf-8", errors="ignore")
        match = re.search(
            r'<meta[^>]+(?:property|name)=["\'](?:og:image|twitter:image)["\'][^>]+content=["\']([^"\']+)["\']',
            html_head,
            flags=re.IGNORECASE
        )
        if not match:
            match = re.search(
                r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+(?:property|name)=["\'](?:og:image|twitter:image)["\']',
                html_head,
                flags=re.IGNORECASE
            )
        if match:
            return urljoin(link_articol, html.unescape(match.group(1).strip()))
    except Exception:
        pass
    return ""

def extrage_imagine(entry):
    link_articol = (entry.get("link") or "").strip()

    img_og = extrage_og_image(link_articol)
    if img_og and not any(x in img_og.lower() for x in ["logo", "default", "placeholder", "avatar"]):
        return curata_url_imagine(img_og)

    if "media_content" in entry and len(entry.media_content) > 0:
        cel_mai_bun = max(entry.media_content, key=lambda m: int(m.get("width") or 0))
        if cel_mai_bun.get("url"):
            return curata_url_imagine(cel_mai_bun["url"])

    if "media_thumbnail" in entry and len(entry.media_thumbnail) > 0:
        url = entry.media_thumbnail[0].get("url", "")
        if url:
            return curata_url_imagine(url)

    if "enclosures" in entry and len(entry.enclosures) > 0:
        for enc in entry.enclosures:
            href = enc.get("href", "")
            tip = (enc.get("type") or "").lower()
            if href and ("image" in tip or re.search(r"\.(jpg|jpeg|png|webp)(\?|$)", href, re.I)):
                return curata_url_imagine(href)

    html_sursa = f"{entry.get('summary', '')} {entry.get('description', '')}"
    match = re.search(r'<img[^>]+src=["\']([^"\']+)["\']', html_sursa, flags=re.IGNORECASE)
    if match:
        return curata_url_imagine(match.group(1).strip())

    return ""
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

def construieste_card_html(stire):
    sursa = html.escape(str(stire.get("sursa") or "Sursă"))
    regiune_raw = str(stire.get("regiune") or "RO").upper()
    regiune = html.escape(regiune_raw if regiune_raw in ("RO", "MD", "INT") else "RO", quote=True)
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
        f'<div class="meta"><span data-data-iso="{data_attr}">{data_afisata}</span></div>'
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

def ruleaza_bot():
    stiri_existente = incarca_stiri_existente()
    linkuri_existente = {s.get("link", "") for s in stiri_existente if s.get("link")}
    canditate_noi = []

    # Amestecăm lista completă și căutăm până găsim MAX_STIRI_PER_RULARE sau până verificăm MAX_SURSE_VERIFICATE
    surse_amestecate = list(SURSE_RSS)
    random.shuffle(surse_amestecate)
    surse_verificate = 0

    for sursa in surse_amestecate:
        if len(canditate_noi) >= MAX_STIRI_PER_RULARE:
            print(f"Am găsit {len(canditate_noi)} știri noi (limita per rulare: {MAX_STIRI_PER_RULARE}).")
            break

        if surse_verificate >= MAX_SURSE_VERIFICATE:
            print(f"Am atins limita de {MAX_SURSE_VERIFICATE} surse verificate în această rulare; continui la următoarea.")
            break

        surse_verificate += 1
        print(f"[{surse_verificate}/{MAX_SURSE_VERIFICATE}] Verific sursa: {sursa['nume']}...")

        try:
            feed = feedparser.parse(sursa["url"])
        except Exception as e:
            print(f"  -> Eroare la citirea feed-ului {sursa['nume']}: {e}")
            continue

        for entry in feed.entries[:1]:
            if len(canditate_noi) >= MAX_STIRI_PER_RULARE:
                break

            link = (entry.get("link") or "").strip()
            if not link or link in linkuri_existente:
                continue

            titlu = curata_html(entry.get("title", "Fără titlu")) or "Fără titlu"
            descriere_bruta = entry.get("summary") or entry.get("description") or ""
            descriere_curata = curata_html(descriere_bruta)

            if este_reclama(titlu, descriere_curata, link):
                print(f"  -> Sar peste reclamă: {titlu[:55]}...")
                linkuri_existente.add(link)
                continue

            print(f"  -> Adaug în lot: {titlu[:55]}...")
            canditate_noi.append({
                "titlu_initial": titlu,
                "descriere": descriere_curata,
                "sursa": sursa["nume"],
                "regiune": sursa.get("regiune", "RO"),
                "link": link,
                "imagine": extrage_imagine(entry),
            })
            linkuri_existente.add(link)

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

    injecteaza_in_index_html(toate_stirile, data_curenta)

    lastmod_sitemap = data_iso_utc
    if not a_fost_actualizare and os.path.exists("sitemap.xml"):
        with open("sitemap.xml", "r", encoding="utf-8") as f:
            match_lastmod = re.search(r"<lastmod>([^<]+)</lastmod>", f.read())
            if match_lastmod:
                lastmod_sitemap = match_lastmod.group(1).strip()

    actualizeaza_sitemap(lastmod_sitemap)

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

if __name__ == "__main__":
    ruleaza_bot()
