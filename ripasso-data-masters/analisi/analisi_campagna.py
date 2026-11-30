"""Ripasso GTM: metriche di una campagna SmartLead (DATI SIMULATI E ANONIMI).

Legge statistiche-simulate-anonime.json (stessa forma della risposta
"Get Campaign Statistics" di SmartLead), calcola le metriche per azienda e in totale,
salva metriche-campagna-anonime.csv (formato Google Sheets italiano) e stampa una tabella.

Come si usa:  python analisi_campagna.py

Solo librerie standard di Python. Nessuna chiamata a SmartLead.

Come si contano le cose (una riga del JSON = una e-mail inviata):
- invii              = numero di righe
- aperture           = righe con open_time pieno (una apertura per e-mail, anche se aperta più volte)
- risposte           = righe con reply_time pieno
- risposte positive  = risposte con lead_category "Interested"
- meeting            = elenco "meeting" del blocco _simulazione (SmartLead non conosce i meeting)

Tassi:
- tasso di apertura              = aperture ÷ invii
- tasso di risposta su invii     = risposte ÷ invii
- tasso di risposta per contatto = risposte ÷ aziende contattate
- tasso di risposte positive     = risposte positive ÷ risposte
"""

import csv
import json
import sys
from pathlib import Path

CARTELLA = Path(__file__).resolve().parent
FILE_JSON = CARTELLA / "statistiche-simulate-anonime.json"
FILE_CSV = CARTELLA / "metriche-campagna-anonime.csv"

# Dal dominio finto (es. azienda-a.example) al nome anonimo dell'azienda
NOMI_AZIENDE = {
    "azienda-a": "Azienda A",
    "azienda-b": "Azienda B",
    "azienda-c": "Azienda C",
    "azienda-d": "Azienda D",
    "azienda-e": "Azienda E",
}

COLONNE = [
    "azienda",
    "invii",
    "aperture",
    "risposte",
    "risposte positive",
    "meeting",
    "aziende contattate",
    "tasso di apertura (%)",
    "tasso di risposta su invii (%)",
    "tasso di risposta per contatto (%)",
    "tasso di risposte positive (%)",
]


def azienda_da_email(email):
    """head-of-growth@azienda-a.example -> Azienda A"""
    dominio = email.split("@")[1].split(".")[0].lower()
    return NOMI_AZIENDE.get(dominio, dominio.capitalize())


def percentuale(numeratore, denominatore):
    """Restituisce la percentuale, oppure None se il denominatore è zero."""
    if denominatore == 0:
        return None
    return numeratore / denominatore * 100


def formato_it(valore):
    """60.0 -> '60,0'. Se il valore non si può calcolare -> 'n.d.'"""
    if valore is None:
        return "n.d."
    return f"{valore:.1f}".replace(".", ",")


def conta_righe(righe, meeting_per_email):
    """Conta invii, aperture, risposte, positive e meeting per un gruppo di righe."""
    email_contattate = {r["lead_email"] for r in righe}
    risposte = [r for r in righe if r.get("reply_time")]
    return {
        "invii": len(righe),
        "aperture": sum(1 for r in righe if r.get("open_time")),
        "risposte": len(risposte),
        "risposte positive": sum(1 for r in risposte if r.get("lead_category") == "Interested"),
        "meeting": sum(meeting_per_email.get(e, 0) for e in email_contattate),
        "aziende contattate": len({azienda_da_email(e) for e in email_contattate}),
        "non consegnate": sum(1 for r in righe if r.get("is_bounced")),
    }


def aggiungi_tassi(m):
    m["tasso di apertura (%)"] = percentuale(m["aperture"], m["invii"])
    m["tasso di risposta su invii (%)"] = percentuale(m["risposte"], m["invii"])
    m["tasso di risposta per contatto (%)"] = percentuale(m["risposte"], m["aziende contattate"])
    m["tasso di risposte positive (%)"] = percentuale(m["risposte positive"], m["risposte"])
    return m


def main():
    # Per stampare bene i caratteri italiani anche nel terminale di Windows
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    with open(FILE_JSON, encoding="utf-8") as f:
        dati = json.load(f)

    righe = dati["data"]
    simulazione = dati.get("_simulazione", {})

    # Controllo: total_stats deve corrispondere al numero di righe
    if int(dati["total_stats"]) != len(righe):
        print(f"ATTENZIONE: total_stats = {dati['total_stats']} ma le righe sono {len(righe)}")

    # Meeting: quanti per ogni indirizzo e-mail
    meeting_per_email = {}
    for m in simulazione.get("meeting", []):
        meeting_per_email[m["lead_email"]] = meeting_per_email.get(m["lead_email"], 0) + 1

    # Raggruppo le righe per azienda, nell'ordine in cui compaiono
    per_azienda = {}
    for r in righe:
        per_azienda.setdefault(azienda_da_email(r["lead_email"]), []).append(r)

    risultati = []
    for azienda, righe_azienda in per_azienda.items():
        m = aggiungi_tassi(conta_righe(righe_azienda, meeting_per_email))
        m["azienda"] = azienda
        risultati.append(m)

    totale = aggiungi_tassi(conta_righe(righe, meeting_per_email))
    totale["azienda"] = "TOTALE"
    risultati.append(totale)

    # Valori pronti da scrivere: numeri interi così come sono, tassi con la virgola
    tabella = []
    for m in risultati:
        riga = []
        for c in COLONNE:
            v = m[c]
            riga.append(formato_it(v) if c.startswith("tasso") else str(v))
        tabella.append(riga)

    # CSV per Google Sheets in italiano: separatore ";" e decimali con la virgola
    with open(FILE_CSV, "w", encoding="utf-8-sig", newline="") as f:
        scrittore = csv.writer(f, delimiter=";")
        scrittore.writerow(COLONNE)
        scrittore.writerows(tabella)

    # Tabella a schermo
    print(f"Campagna: {simulazione.get('campaign_name', '(senza nome)')}")
    print("ATTENZIONE: dati SIMULATI, nessuna e-mail è stata inviata.\n")
    intestazioni = ["Azienda", "Invii", "Aperture", "Risposte", "Positive", "Meeting",
                    "Contattate", "% Apert.", "% Risp/invii", "% Risp/contatto", "% Positive"]
    larghezze = [max(len(intestazioni[i]), *(len(r[i]) for r in tabella)) for i in range(len(intestazioni))]

    def stampa_riga(valori):
        celle = [valori[0].ljust(larghezze[0])]
        celle += [v.rjust(larghezze[i]) for i, v in enumerate(valori) if i > 0]
        print(" | ".join(celle))

    stampa_riga(intestazioni)
    print("-+-".join("-" * l for l in larghezze))
    for riga in tabella[:-1]:
        stampa_riga(riga)
    print("-+-".join("-" * l for l in larghezze))
    stampa_riga(tabella[-1])

    print(f"\nNon consegnate: {totale['non consegnate']}")
    print("% Positive = risposte positive ÷ risposte; 'n.d.' = nessuna risposta, il tasso non si calcola.")
    print(f"File salvato: {FILE_CSV.name}")


if __name__ == "__main__":
    main()
