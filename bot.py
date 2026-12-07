import html
import json
import os
import random
import re
import time
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
import urllib.request
from urllib.parse import urljoin, urlparse
from google import genai
import urllib.request
from urllib.parse import urljoin
FUS_SITE = ZoneInfo("Europe/Chisinau")
# 1. Lista surselor RSS
SURSE_PAGINI = [
    {"nume": "Digi24", "url": "https://www.digi24.ro/stiri/actualitate", "regiune": "RO"},
    {"nume": "HotNews", "url": "https://hotnews.ro/c/actualitate", "regiune": "RO"},
    {"nume": "TV8", "url": "https://tv8.md/stiri", "regiune": "MD"},
    {"nume": "Agora.md", "url": "https://agora.md/stiri", "regiune": "MD"},
    {"nume": "BBC News", "url": "https://www.bbc.com/news/world", "regiune": "INT"},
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
def descarca_html(url, max_bytes=300000):
    if not este_url_sigur(url):
        return ""
    try:
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Accept-Language": "ro-RO,ro;q=0.9,en;q=0.8"
            }
        )
        with urllib.request.urlopen(req, timeout=6) as resp:
            return resp.read(max_bytes).decode("utf-8", errors="ignore")
    except Exception:
        return ""

def extrage_linkuri_din_pagina(html_pagina, url_baza, limita=5):
    """Extrage link-uri probabile de articole dintr-o pagină de știri."""
    linkuri = []
    domeniu_baza = urlparse(url_baza).netloc.replace("www.", "")

    for match in re.finditer(r'<a[^>]+href=["\']([^"\']+)["\']', html_pagina, flags=re.IGNORECASE):
        href = html.unescape(match.group(1).strip())
        if not href or href.startswith(("#", "mailto:", "javascript:")):
            continue
        full_url = urljoin(url_baza, href).split("#")[0]
        parsed = urlparse(full_url)
        domeniu_link = parsed.netloc.replace("www.", "")

        # Doar același domeniu și URL-uri care par articole (au path mai lung)
        if domeniu_link != domeniu_baza:
            continue
        if len(parsed.path.strip("/")) < 12:
            continue
        if any(x in full_url.lower() for x in ["/tag/", "/categorie/", "/autor/", "/video/", "/galerie/", "/search"]):
            continue
        if full_url not in linkuri:
            linkuri.append(full_url)
        if len(linkuri) >= limita:
            break

    return linkuri

def extrage_detalii_articol(url_articol):
    """Extrage titlu, descriere/rezumat și imagine og:image direct din pagina articolului."""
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
        if not any(x in img_url.lower() for x in ["logo", "default", "placeholder", "avatar"]):
            if img_url.startswith("http://"):
                img_url = img_url.replace("http://", "https://", 1)
            imagine = img_url

    return titlu, descriere, imagine
surse_amestecate = list(SURSE_PAGINI)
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
        print(f"[{surse_verificate}/{MAX_SURSE_VERIFICATE}] Verific pagina: {sursa['nume']}...")

        html_pagina = descarca_html(sursa["url"])
        if not html_pagina:
            print(f"  -> Nu am putut citi pagina {sursa['nume']}")
            continue

        linkuri_art = extrage_linkuri_din_pagina(html_pagina, sursa["url"], limita=3)

        for link in linkuri_art:
            if len(canditate_noi) >= MAX_STIRI_PER_RULARE:
                break
            if not link or link in linkuri_existente:
                continue

            titlu, descriere_curata, imagine = extrage_detalii_articol(link)
            if not titlu:
                continue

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
                "imagine": imagine,
            })
            linkuri_existente.add(link)
            break  # luăm cel mai recent articol nou de pe această pagină și trecem la următoarea sursă
