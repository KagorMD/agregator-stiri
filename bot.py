import html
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
    {"nume": "ProSport", "url": "https://www.prosport.ro/rss"},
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
    {"nume": "BIHOREANUL", "url": "https://www.ebihoreanul.ro/rss"},
    {"nume": "Ziua de Constanța", "url": "https://www.ziuaconstanta.ro/rss"},
    {"nume": "BizBrașov", "url": "https://www.bizbrasov.ro/feed/"},
]

FISIER_STIRI = "stiri.json"
FISIER_INDEX = "index.html"
MAX_STIRI = 250               # Câte știri păstrăm pe site
MAX_STIRI_PER_RULARE = 10     # Caută până găsește maximum 10 știri noi per rulare
MAX_SURSE_VERIFICATE = 15   # Se oprește din căutat după maximum 15 surse verificate

# Ordinea modelelor încercate (primul este principalul, următoarele sunt fallback)
MODELE_GEMINI = [
    "gemini-3.1-flash-lite",
    "gemini-3.5-flash-lite",
    "gemini-3.6-flash",
    "gemini-3.8-flash",
]
MAX_INCERCARI_PER_MODEL = 1   # O încercare pe model, apoi sare imediat la următorul
PAUZA_RETRY_SEC = 2           # Pauză scurtă (secunde) între reîncercări

CUVINTE_RECLAME = [
    "advertorial", "sponsorizat", "publicitate", "parteneriat", "concurs",
    "cod promo", "cod promotional", "cod promoțional", "oferta speciala",
    "ofertă specială", "oferte speciale", "reducere", "reduceri", "cazinou",
    "casino", "pariuri", "rotiri gratuite", "bonus fara depunere",
    "bonus fără depunere", "free spins", "jackpot", "promo", "/advertorial",
    "/sponsorizat", "/promo", "/publicitate", "utm_source=advertorial",
    "utm_medium=cpc", "utm_medium=affiliate", "continut-platit",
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
                    return [
                        s for s in date
                        if not este_reclama(
                            s.get("titlu", ""),
                            s.get("rezumat", ""),
                            s.get("link", ""),
                        )
                    ]
            except json.JSONDecodeError:
                return []
    return []


def este_eroare_temporara_sau_model(mesaj_eroare):
    text = mesaj_eroare.lower()
    return any(
        cod in text
        for cod in [
            "503", "unavailable", "high demand", "429",
            "resource_exhausted", "too many requests", "404",
            "not_found", "not found",
        ]
    )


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
    pregatite = []
    for art in articole_brute:
        titlu_curat, rezumat_fb = pregateste_titlu_si_fallback(
            art["titlu_initial"], art["descriere"], art["sursa"]
        )
        pregatite.append({
            "sursa": art["sursa"],
            "titlu_curat": titlu_curat,
            "descriere": art["descriere"],
            "rezumat_fb": rezumat_fb,
        })

    elemente_text = "\n".join(
        f'- index: {i}, sursa: "{item["sursa"]}", titlu_initial: "{item["titlu_curat"]}", text: "{item["descriere"][:350]}"'
        for i, item in enumerate(pregatite)
    )

    prompt = (
        "Ești un editor de știri. Primești o listă de știri din diverse surse.\n"
        "Generează un răspuns STRICT în format JSON valid (o listă de obiecte), fără text extra sau ```json.\n"
        "Fiecare obiect din listă trebuie să aibă cheile:\n"
        '- "index": numărul întreg al știrii din intrare\n'
        '- "titlu": titlu nou, clar și informativ (max 10-12 cuvinte), în limba română, NICIODATĂ identic cu numele sursei\n'
        '- "rezumat": rezumatul știrii în maxim 2-3 propoziții scurte și obiective, în limba română\n\n'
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
                            if 0 <= idx < len(pregatite):
                                sursa_item = pregatite[idx]["sursa"]
                                titlu_ai = curata_html(str(elem.get("titlu", ""))).strip()
                                rezumat_ai = curata_html(str(elem.get("rezumat", ""))).strip()
                                if titlu_ai and titlu_ai.lower() != sursa_item.strip().lower() and rezumat_ai:
                                    rezultate_map[idx] = (titlu_ai, rezumat_ai)
                        if rezultate_map:
                            print(f"    [OK] Lot de {len(pregatite)} știri procesat într-o singură cerere cu {model_nume} ({len(rezultate_map)} actualizate cu AI).")
                            return [
                                rezultate_map.get(i, (item["titlu_curat"], item["rezumat_fb"]))
                                for i, item in enumerate(pregatite)
                            ]
            except Exception as e:
                mesaj = str(e)
                print(f"    [WARN] Model {model_nume} (încercarea {incercare}/{MAX_INCERCARI_PER_MODEL}): {mesaj[:160]}")
                if este_eroare_temporara_sau_model(mesaj) and incercare < MAX_INCERCARI_PER_MODEL:
                    time.sleep(PAUZA_RETRY_SEC)
                    continue
                break

    print("    [FALLBACK] Niciun model nu a răspuns pentru lot; păstrez titlurile și descrierile din RSS.")
    return [(item["titlu_curat"], item["rezumat_fb"]) for item in pregatite]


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


def construieste_card_stire_html(stire):
    titlu = html.escape(str(stire.get("titlu") or "Fără titlu"))
    rezumat = html.escape(str(stire.get("rezumat") or ""))
    sursa = html.escape(str(stire.get("sursa") or "Sursă externă"))
    data = html.escape(str(stire.get("data") or ""))
    link_brut = str(stire.get("link") or "#").strip()
    link = html.escape(link_brut if link_brut.startswith(("http://", "https://")) else "#", quote=True)

    img_bruta = str(stire.get("imagine") or "").strip()
    img_html = ""
    if img_bruta.startswith(("http://", "https://")):
        img_url = html.escape(img_bruta, quote=True)
        img_html = (
            f'\n    <div class="stire-media">'
            f'<img src="{img_url}" alt="{titlu}" loading="lazy" referrerpolicy="no-referrer">'
            f'</div>'
        )

    meta_data = f'<span class="stire-data">{data}</span>' if data else ""

    return (
        f'<article class="stire-card">{img_html}\n'
        f'  <div class="stire-continut">\n'
        f'    <div class="stire-meta">\n'
        f'      <span class="stire-sursa">{sursa}</span>\n'
        f'      {meta_data}\n'
        f'    </div>\n'
        f'    <h2 class="stire-titlu"><a href="{link}" target="_blank" rel="noopener noreferrer">{titlu}</a></h2>\n'
        f'    <p class="stire-rezumat">{rezumat}</p>\n'
        f'    <a class="stire-link" href="{link}" target="_blank" rel="noopener noreferrer">Citește pe {sursa} →</a>\n'
        f'  </div>\n'
        f'</article>'
    )


def inlocuieste_intre_marcaje(continut, start_marker, end_marker, nou_continut):
    pattern = re.compile(
        rf"({re.escape(start_marker)})(.*?)({re.escape(end_marker)})",
        flags=re.DOTALL,
    )
    if not pattern.search(continut):
        raise ValueError(f"Lipsesc marcajele {start_marker} / {end_marker} în {FISIER_INDEX}.")
    return pattern.sub(rf"\1{nou_continut}\3", continut, count=1)


def actualizeaza_index_html(stiri, ultima_actualizare=None):
    if not os.path.exists(FISIER_INDEX):
        print(f"[WARN] {FISIER_INDEX} nu există; sar peste actualizarea HTML.")
        return

    with open(FISIER_INDEX, "r", encoding="utf-8") as f:
        html_curent = f.read()

    if not ultima_actualizare:
        ultima_actualizare = datetime.now().strftime("%d.%m.%Y %H:%M")

    if stiri:
        carduri_html = "\n".join(construieste_card_stire_html(s) for s in stiri)
        bloc_stiri = f"\n{carduri_html}\n"
    else:
        bloc_stiri = '\n<p class="stiri-goale">Nu există știri disponibile momentan.</p>\n'

    text_actualizare = f"Ultima actualizare: {html.escape(ultima_actualizare)}"

    html_nou = inlocuieste_intre_marcaje(
        html_curent, "<!-- START_STIRI -->", "<!-- END_STIRI -->", bloc_stiri
    )
    html_nou = inlocuieste_intre_marcaje(
        html_nou, "<!-- START_ACTUALIZARE -->", "<!-- END_ACTUALIZARE -->", text_actualizare
    )

    with open(FISIER_INDEX, "w", encoding="utf-8") as f:
        f.write(html_nou)

    print(f"Actualizat {FISIER_INDEX} cu {len(stiri)} știri (ultima actualizare: {ultima_actualizare}).")


def ruleaza_bot():
    stiri_existente = incarca_stiri_existente()
    linkuri_existente = {s.get("link", "") for s in stiri_existente if s.get("link")}
    canditate_noi = []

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
                "link": link,
                "imagine": extrage_imagine(entry),
            })
            linkuri_existente.add(link)

    data_curenta = datetime.now().strftime("%d.%m.%Y %H:%M")
    stiri_noi = []
    if canditate_noi:
        rezultate_ai = proceseaza_lot_ai(canditate_noi)
        for cand, (titlu_final, rezumat_final) in zip(canditate_noi, rezultate_ai):
            stiri_noi.append({
                "titlu": titlu_final,
                "rezumat": rezumat_final,
                "sursa": cand["sursa"],
                "link": cand["link"],
                "imagine": cand["imagine"],
                "data": data_curenta,
            })

    toate_stirile = (stiri_noi + stiri_existente)[:MAX_STIRI]
    s_au_schimbat_stirile = bool(stiri_noi or len(toate_stirile) != len(stiri_existente))

    if s_au_schimbat_stirile:
        with open(FISIER_STIRI, "w", encoding="utf-8") as f:
            json.dump(toate_stirile, f, ensure_ascii=False, indent=2)
        print(f"Salvat {FISIER_STIRI}: {len(stiri_noi)} știri noi (surse verificate: {surse_verificate}), {len(toate_stirile)} total.")
    else:
        print(f"Nicio știre nouă găsită după {surse_verificate} surse verificate.")

    data_afisata = (
        toate_stirile[0].get("data")
        if toate_stirile and toate_stirile[0].get("data")
        else data_curenta
    )
    actualizeaza_index_html(toate_stirile, ultima_actualizare=data_afisata)


if __name__ == "__main__":
    ruleaza_bot()
