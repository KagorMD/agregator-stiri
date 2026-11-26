import json
import os
from datetime import datetime
import feedparser
from google import genai

# 1. Lista surselor RSS (poți adăuga oricâte dorești)
SURSE_RSS = [
  {"nume": "Digi24", "url": "https://www.digi24.ro/rss"},
  {"nume": "HotNews", "url": "https://hotnews.ro/feed"},
  {"nume": "G4Media", "url": "https://www.g4media.ro/feed"},
  {"nume": "Adevărul", "url": "https://adevarul.ro/rss"},
  {"nume": "Libertatea", "url": "https://www.libertatea.ro/feed"},
  {"nume": "Știrile ProTV", "url": "https://stirileprotv.ro/rss"},
  {"nume": "Observator News (Antena 1)", "url": "https://observatornews.ro/rss"},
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
  {"nume": "Gazeta Sporturilor (GSP)", "url": "https://www.gsp.ro/rss"},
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
  {"nume": "Turnul Sfatului (Sibiu)", "url": "https://www.turnulsfatului.ro/rss"},
  {"nume": "TION (Timișoara)", "url": "https://www.tion.ro/feed/"},
  {"nume": "BIHOREANUL (Oradea)", "url": "https://www.ebihoreanul.ro/rss"},
  {"nume": "Ziua de Constanța", "url": "https://www.ziuaconstanta.ro/rss"},
  {"nume": "BizBrașov", "url": "https://www.bizbrasov.ro/feed/"}
]

FISIER_STIRI = "stiri.json"
MAX_STIRI = 150  # Câte știri păstrăm pe site

# Inițializare client Gemini (cheia va fi luată automat din GitHub Secrets)
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

def incarca_stiri_existente():
    if os.path.exists(FISIER_STIRI):
        with open(FISIER_STIRI, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return []
    return []

def genereaza_rezumat_ai(titlu, descriere):
    prompt = (
        f"Ești un editor de știri. Rezumă următoarea știre în maxim 2-3 propoziții scurte, "
        f"clare și obiective, în limba română. Nu folosi introduceri de tipul 'Această știre spune că'.\n\n"
        f"Titlu: {titlu}\n"
        f"Text: {descriere}"
    )
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )
        return response.text.strip()
    except Exception as e:
        print(f"Eroare AI: {e}")
        # Fallback dacă API-ul dă o eroare temporară
        return descriere[:220] + "..." if len(descriere) > 220 else descriere

def extrage_imagine(entry):
    # Încearcă să găsească imaginea din fluxul RSS
    if "media_content" in entry and len(entry.media_content) > 0:
        return entry.media_content[0].get("url", "")
    if "enclosures" in entry and len(entry.enclosures) > 0:
        return entry.enclosures[0].get("href", "")
    return ""

def ruleaza_bot():
    stiri_existente = incarca_stiri_existente()
    linkuri_existente = {s["link"] for s in stiri_existente}
    stiri_noi = []

    for sursa in SURSE_RSS:
        print(f"Verific sursa: {sursa['nume']}...")
        feed = feedparser.parse(sursa["url"])
        
        # Luăm cele mai recente 5 știri de la fiecare sursă la o rulare
        for entry in feed.entries[:5]:
            link = entry.get("link", "")
            if not link or link in linkuri_existente:
                continue

            titlu = entry.get("title", "Fără titlu").strip()
            descriere_bruta = entry.get("summary", entry.get("description", "")).strip()
            # Curățăm eventuale tag-uri HTML simple din RSS
            descriere_curata = descriere_bruta.replace("<p>", "").replace("</p>", " ").strip()

            print(f"  -> Procesez cu AI: {titlu[:50]}...")
            rezumat = genereaza_rezumat_ai(titlu, descriere_curata)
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

    if stiri_noi:
        toate_stirile = (stiri_noi + stiri_existente)[:MAX_STIRI]
        with open(FISIER_STIRI, "w", encoding="utf-8") as f:
            json.dump(toate_stirile, f, ensure_ascii=False, indent=2)
        print(f"Am adăugat {len(stiri_noi)} știri noi.")
    else:
        print("Nicio știre nouă găsită.")

if __name__ == "__main__":
    ruleaza_bot()
