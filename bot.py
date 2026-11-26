import json
import os
from datetime import datetime
import feedparser
from google import genai

# 1. Lista surselor RSS (poți adăuga oricâte dorești)
SURSE_RSS = [
    {"nume": "Agora.md", "url": "https://agora.md/rss"},
    {"nume": "TV8", "url": "https://tv8.md/rss"},
    {"nume": "HotNews", "url": "https://www.hotnews.ro/rss"},
    {"nume": "Digi24", "url": "https://www.digi24.ro/rss"},
    {"nume": "Biziday", "url": "https://www.biziday.ro/feed/"},
    {"nume": "Libertatea", "url": "https://www.libertatea.ro/feed"},
    {"nume": "Stirile ProTV", "url": "https://rss.stirileprotv.ro/"},
    {"nume": "Jurnalul", "url": "https://jurnalul.ro/rss"},
    {"nume": "Romania Libera", "url": "https://romanialibera.ro/feed"},
    {"nume": "Cotidianul", "url": "https://cotidianul.ro/feed"},
    {"nume": "DCNews", "url": "https://dcnews.ro/feed"},
]

FISIER_STIRI = "stiri.json"
MAX_STIRI = 100  # Câte știri păstrăm pe site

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

            print(f"  -> Procesez cu AI: {titlu[:55]}...")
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
