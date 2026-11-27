import json
import os
import random
import re
import time
from datetime import datetime
import feedparser
from google import genai

# 1. Lista surselor RSS
SURSE_RSS = [
    {"nume": "Digi24", "url": "https://www.digi24.ro/rss"},
    {"nume": "HotNews", "url": "https://hotnews.ro/feed"},
    {"nume": "G4Media", "url": "https://www.g4media.ro/feed"},
    {"nume": "Adevărul", "url": "https://adevarul.ro/rss"},
    {"nume": "Libertatea", "url": "https://www.libertatea.ro/feed"},
    {"nume": "Știrile ProTV", "url": "https://stirileprotv.ro/rss"},
    {"nume": "Observator News", "url": "https://observatornews.ro/rss"},
    {"nume": "Antena 3 CNN", "url": "https://www.antena3.ro/rss"},
    {"nume": "Euronews România", "url": "https://www.euronews.ro/rss"},
    {"nume": "Europa Liberă România", "url": "https://romania.europalibera.org/api/z$q$pe_t$q"},
    {"nume": "Mediafax", "url": "https://www.mediafax.ro/rss"},
    {"nume": "Agerpres", "url": "https://www.agerpres.ro/rss"},
    {"nume": "News.ro", "url": "https://www.news.ro/rss"},
    {"nume": "SpotMedia", "url": "https://spotmedia.ro/feed"},
    {"nume": "PressOne", "url": "https://pressone.ro/feed"},
    {"nume": "Recorder", "url": "https://recorder.ro/feed/"},
    {"nume": "Snoop", "url": "https://snoop.ro/feed/"},
    {"nume": "Context.ro", "url": "https://context.ro/feed/"},
    {"nume": "Ziare.com", "url": "https://ziare.com/rss"},
    {"nume": "Gândul", "url": "https://www.gandul.ro/feed"},
    {"nume": "Evenimentul Zilei", "url": "https://evz.ro/feed"},
    {"nume": "România Liberă", "url": "https://romanialibera.ro/feed/"},
    {"nume": "Jurnalul Național", "url": "https://jurnalul.ro/rss"},
    {"nume": "Cotidianul", "url": "https://www.cotidianul.ro/feed/"},
    {"nume": "Curentul", "url": "https://www.curentul.info/feed/"},
    {"nume": "DCNews", "url": "https://dcnews.ro/feed"},
    {"nume": "Stiripesurse.ro", "url": "https://www.stiripesurse.ro/rss"},
    {"nume": "Aktual24", "url": "https://www.aktual24.ro/feed/"},
    {"nume": "B1TV", "url": "https://www.b1tv.ro/feed"},
    {"nume": "Realitatea.net", "url": "https://www.realitatea.net/rss"},
    {"nume": "România TV", "url": "https://www.romaniatv.net/rss"},
    {"nume": "Prima News", "url": "https://www.primanews.ro/rss"},
    {"nume": "TVR Info", "url": "https://tvrinfo.ro/feed/"},
    {"nume": "RFI România", "url": "https://www.rfi.ro/rss"},
    {"nume": "Ziarul Financiar", "url": "https://www.zf.ro/rss"},
    {"nume": "Profit.ro", "url": "https://www.profit.ro/rss"},
    {"nume": "Economica.net", "url": "https://www.economica.net/feed"},
    {"nume": "Wall-Street.ro", "url": "https://www.wall-street.ro/rss"},
    {"nume": "StartupCafe", "url": "https://www.startupcafe.ro/rss"},
    {"nume": "CursDeGuvernare", "url": "https://cursdeguvernare.ro/feed"},
    {"nume": "Bursa.ro", "url": "https://www.bursa.ro/rss"},
    {"nume": "Capital", "url": "https://www.capital.ro/feed"},
    {"nume": "Forbes România", "url": "https://www.forbes.ro/feed"},
    {"nume": "Business Magazin", "url": "https://www.businessmagazin.ro/rss"},
    {"nume": "Gazeta Sporturilor", "url": "https://www.gsp.ro/rss"},
    {"nume": "Digi Sport", "url": "https://www.digisport.ro/rss"},
    {"nume": "ProSport", "url": "https://www.prosport.ro/feed"},
    {"nume": "Fanatik", "url": "https://www.fanatik.ro/feed"},
    {"nume": "Golazo.ro", "url": "https://golazo.ro/rss"},
    {"nume": "iAMsport.ro", "url": "https://iamsport.ro/rss"},
    {"nume": "Sport.ro", "url": "https://www.sport.ro/rss"},
    {"nume": "Orange Sport", "url": "https://orangesport.ro/rss"},
    {"nume": "Edupedu", "url": "https://www.edupedu.ro/feed/"},
    {"nume": "Go4it", "url": "https://www.go4it.ro/feed"},
    {"nume": "Zona IT", "url": "https://zonait.ro/feed/"},
    {"nume": "Start-up.ro", "url": "https://start-up.ro/feed/"},
    {"nume": "Dilema", "url": "https://dilemaveche.ro/rss"},
    {"nume": "Republica", "url": "https://republica.ro/rss"},
    {"nume": "Contributors", "url": "https://www.contributors.ro/feed/"},
    {"nume": "Vice România", "url": "https://www.vice.com/ro/rss"},
    {"nume": "Click!", "url": "https://click.ro/rss"},
    {"nume": "Cancan", "url": "https://www.cancan.ro/feed"},
    {"nume": "Playtech", "url": "https://playtech.ro/feed/"},
    {"nume": "Știri de Cluj", "url": "https://www.stiridecluj.ro/rss"},
    {"nume": "Ziarul de Iași", "url": "https://www.ziaruldeiasi.ro/rss"},
    {"nume": "Turnul Sfatului", "url": "https://www.turnulsfatului.ro/rss"},
    {"nume": "TION", "url": "https://www.tion.ro/feed/"},
    {"nume": "BIHOREANUL ", "url": "https://www.ebihoreanul.ro/rss"},
    {"nume": "Ziua de Constanța", "url": "https://www.ziuaconstanta.ro/rss"},
    {"nume": "BizBrașov", "url": "https://www.bizbrasov.ro/feed/"}
]

FISIER_STIRI = "stiri.json"
MAX_STIRI = 250               # Câte știri păstrăm pe site
MAX_STIRI_PER_RULARE = 5      # Caută până găsește maximum 5 știri noi per rulare
MAX_SURSE_VERIFICATE = 10    # Se oprește din căutat după maximum 10 surse verificate

# Ordinea modelelor încercate (primul este principalul, următoarele sunt fallback)
MODELE_GEMINI = [
    "gemini-3.8-flash",
    "gemini-3.1-flash-lite",
    "gemini-2.5-flash-lite",
    "gemini-3-flash",
]

MAX_INCERCARI_PER_MODEL = 2   # Maxim 2 încercări per model înainte de a trece la următorul
PAUZA_RETRY_SEC = 2           # Pauză scurtă (secunde) între reîncercări
PAUZA_INTRE_STIRI_SEC = 1.5   # Pauză mică între știri pentru a evita 429 TooManyRequests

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

def incarca_stiri_existente():
    if os.path.exists(FISIER_STIRI):
        with open(FISIER_STIRI, "r", encoding="utf-8") as f:
            try:
                date = json.load(f)
                if isinstance(date, list):
                    # Curățăm și eventualele reclame salvate anterior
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

def genereaza_articol_ai(titlu_initial, descriere, nume_sursa):
    titlu_curat = curata_html(titlu_initial).strip()
    if not titlu_curat or titlu_curat.lower() == nume_sursa.strip().lower():
        titlu_curat = (descriere[:90].rsplit(" ", 1)[0] + "...") if len(descriere) > 90 else (descriere or f"Știre din {nume_sursa}")

    prompt = (
        f"Ești un editor de știri. Primești o știre din sursa '{nume_sursa}'.\n"
        f"Generează un răspuns STRICT în format JSON valid, fără text extra sau ```json, cu cheile:\n"
        f'- "titlu": un titlu nou, clar și informativ (max 10-12 cuvinte), în limba română, NICIODATĂ identic cu "{nume_sursa}".\n'
        f'- "rezumat": rezumatul știrii în maxim 2-3 propoziții scurte și obiective, în limba română.\n\n'
        f"Titlu inițial: {titlu_curat}\n"
        f"Text: {descriere}"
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
                    date_ai = json.loads(brut_json)
                    titlu_ai = curata_html(str(date_ai.get("titlu", ""))).strip()
                    rezumat_ai = curata_html(str(date_ai.get("rezumat", ""))).strip()
                    if titlu_ai and titlu_ai.lower() != nume_sursa.strip().lower() and rezumat_ai:
                        return titlu_ai, rezumat_ai
            except Exception as e:
                mesaj = str(e)
                print(f"    [WARN] Model {model_nume} (încercarea {incercare}/{MAX_INCERCARI_PER_MODEL}): {mesaj[:160]}")
                if "404" in mesaj or "not_found" in mesaj.lower() or "not found" in mesaj.lower():
                    break
                if este_eroare_temporara_sau_model(mesaj):
                    if incercare < MAX_INCERCARI_PER_MODEL:
                        time.sleep(PAUZA_RETRY_SEC)
                        continue
                    break
                break

    rezumat_fallback = descriere[:220] + "..." if len(descriere) > 220 else descriere
    return titlu_curat, rezumat_fallback

    print("    [FALLBACK] Niciun model nu a răspuns; păstrez descrierea scurtă din RSS.")
    return descriere[:220] + "..." if len(descriere) > 220 else descriere

def extrage_imagine(entry):
    if "media_content" in entry and len(entry.media_content) > 0:
        url = entry.media_content[0].get("url", "")
        if url:
            return url
    if "enclosures" in entry and len(entry.enclosures) > 0:
        href = entry.enclosures[0].get("href", "")
        if href:
            return href
    return ""

def ruleaza_bot():
    stiri_existente = incarca_stiri_existente()
    linkuri_existente = {s.get("link", "") for s in stiri_existente if s.get("link")}
    stiri_noi = []

    # Amestecăm lista completă și căutăm până găsim MAX_STIRI_PER_RULARE sau până verificăm MAX_SURSE_VERIFICATE
    surse_amestecate = list(SURSE_RSS)
    random.shuffle(surse_amestecate)
    surse_verificate = 0

    for sursa in surse_amestecate:
        if len(stiri_noi) >= MAX_STIRI_PER_RULARE:
            print(f"Am găsit {len(stiri_noi)} știri noi (limita per rulare: {MAX_STIRI_PER_RULARE}).")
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
            if len(stiri_noi) >= MAX_STIRI_PER_RULARE:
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

            print(f"  -> Procesez cu AI: {titlu[:55]}...")
            titlu, rezumat = genereaza_articol_ai(titlu, descriere_curata, sursa["nume"])
            imagine = extrage_imagine(entry)

            stiri_noi.append({
                "titlu": titlu,
                "rezumat": rezumat,
                "sursa": sursa["nume"],
                "link": link,
                "imagine": imagine,
                "data": datetime.now().strftime("%d.%m.%Y %H:%M")
            })
            linkuri_existente.add(link)
            time.sleep(PAUZA_INTRE_STIRI_SEC)

    toate_stirile = (stiri_noi + stiri_existente)[:MAX_STIRI]

    if stiri_noi or len(toate_stirile) != len(stiri_existente):
        with open(FISIER_STIRI, "w", encoding="utf-8") as f:
            json.dump(toate_stirile, f, ensure_ascii=False, indent=2)
        print(f"Salvat {FISIER_STIRI}: {len(stiri_noi)} știri noi (surse verificate: {surse_verificate}), {len(toate_stirile)} total.")
    else:
        print(f"Nicio știre nouă găsită după {surse_verificate} surse verificate.")

if __name__ == "__main__":
    ruleaza_bot()
