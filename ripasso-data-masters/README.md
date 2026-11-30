# Ripasso del programma GTM Engineer di Data Masters (simulazione)

## Obiettivo

Questa cartella raccoglie il ripasso finale del mio percorso da GTM Engineer. Il ripasso segue il programma del corso "GTM Engineer" di Data Masters, punto per punto: 48 punti in 4 lezioni.

L'esercizio di partenza: candidarmi come GTM Engineer junior presso aziende italiane vere, usando gli stessi strumenti e lo stesso metodo di una campagna outbound B2B.

> **SIMULAZIONE E DATI ANONIMI.** Qui le aziende si chiamano Azienda A, B, C, D ed E. Gli indirizzi e-mail sono finti (`ruolo@azienda-x.example`). Non è stata inviata nessuna e-mail e non c'è nessun dato di persone.

## Il flusso

```
ICP → liste di aziende → segnali di acquisto → e-mail scritte con l'AI
    → SmartLead (simulato) → n8n → HubSpot → metriche
```

1. **ICP:** chi è il cliente ideale. Nel ripasso sono le aziende che cercano un GTM Engineer o un ruolo simile.
2. **Liste:** ricerca delle aziende e dei ruoli che decidono, con Clay e Crunchbase.
3. **Segnali:** fatti recenti e pubblici (nuove offerte di lavoro, lanci di prodotto, piani di assunzione), raccolti anche con Apify.
4. **E-mail con l'AI:** bozze scritte con Claude Code seguendo una ricetta fissa: oggetto breve, un fatto vero sull'azienda, il problema, una domanda sì/no, massimo 90 parole.
5. **SmartLead (simulato):** studio dell'API pubblica, in particolare webhook e statistiche di campagna.
6. **n8n:** il flusso porta in HubSpot la risposta alla campagna. Nel ripasso parte a mano con un evento EMAIL_REPLY simulato (stessa forma di SmartLead) e un filtro sulle risposte positive; nella realtà il primo nodo diventa un Webhook collegato a SmartLead.
7. **HubSpot:** il CRM dove finiscono aziende, contatti, risposte e trattative.
8. **Metriche:** uno script Python calcola i tassi della campagna.

## Cosa c'è in questa cartella

| File | Cosa contiene |
|---|---|
| [n8n/4.7-risposta-smartlead-hubspot.json](n8n/4.7-risposta-smartlead-hubspot.json) | Il flusso n8n SmartLead → HubSpot, senza credenziali né codici dell'istanza |
| [docs/smartlead-api-analisi.md](docs/smartlead-api-analisi.md) | Come funziona l'API di SmartLead: autenticazione, webhook, statistiche, uso nel flusso |
| [analisi/statistiche-simulate-anonime.json](analisi/statistiche-simulate-anonime.json) | Risposta simulata della funzione "statistiche di campagna" di SmartLead |
| [analisi/analisi_campagna.py](analisi/analisi_campagna.py) | Script Python (solo librerie standard) che calcola le metriche |
| [analisi/metriche-campagna-anonime.csv](analisi/metriche-campagna-anonime.csv) | Il risultato, pronto per Google Sheets (separatore `;`, decimali con la virgola) |

Per rifare il calcolo:

```
cd analisi
python analisi_campagna.py
```

## Strumenti usati

- **Clay:** ricerca delle aziende e dei ruoli che decidono
- **Apify:** raccolta dei segnali dal web
- **Crunchbase:** dati sulle aziende (finanziamenti, crescita)
- **Claude Code:** bozze delle e-mail, script di analisi, controlli
- **n8n:** automazione tra SmartLead e HubSpot
- **HubSpot:** CRM
- **SmartLead:** solo la documentazione pubblica dell'API, senza account

## Risultati (simulati e anonimi)

Campagna simulata: 5 aziende, ognuna con una prima e-mail e un follow-up dopo 4 giorni.

| Azienda | Invii | Aperture | Risposte | Positive | Meeting | Tasso di apertura | Tasso di risposta su invii | Tasso di risposta per contatto |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Azienda A | 2 | 2 | 1 | 1 | 1 | 100,0% | 50,0% | 100,0% |
| Azienda B | 2 | 2 | 1 | 0 | 0 | 100,0% | 50,0% | 100,0% |
| Azienda C | 2 | 1 | 0 | 0 | 0 | 50,0% | 0,0% | 0,0% |
| Azienda D | 2 | 1 | 0 | 0 | 0 | 50,0% | 0,0% | 0,0% |
| Azienda E | 2 | 0 | 0 | 0 | 0 | 0,0% | 0,0% | 0,0% |
| **Totale** | **10** | **6** | **2** | **1** | **1** | **60,0%** | **20,0%** | **40,0%** |

- Non consegnate: 0.
- Tasso di risposte positive: 1 positiva su 2 risposte, cioè **50,0%**.
- Il tasso di risposta per contatto (2 risposte ÷ 5 aziende) è il doppio di quello su invii (2 ÷ 10) perché ogni azienda ha ricevuto 2 e-mail.

## Cosa è simulato e perché

- **Nessuna e-mail inviata.** L'invio a freddo a persone vere richiede regole precise (mittente chiaro, base legale, possibilità di disiscriversi) e un OK esplicito. Per il ripasso bastava dimostrare il metodo.
- **Nessun dato di persone.** I destinatari compaiono solo come ruolo (es. Head of Growth). Le aziende vere sono state sostituite con Azienda A–E. In un repository pubblico i dati delle persone non vanno mai.
- **Nessun account SmartLead.** Il file JSON ha la stessa forma della risposta vera dell'API, ma i numeri sono inventati e coerenti tra loro.
- **I meeting non vengono da SmartLead.** L'API non sa se un meeting è stato fissato: nella realtà il dato arriva dal calendario o da HubSpot. Per questo nel JSON il meeting sta in un blocco a parte (`_simulazione`).
- **Nessuna chiave o credenziale.** Le chiavi API si leggono da variabili d'ambiente o dalle credenziali di n8n, mai dai file.

## Competenze dimostrate

- Leggere la documentazione di un'API e capire quali dati servono al CRM (eventi webhook, statistiche)
- Progettare un flusso SmartLead → n8n → HubSpot che evita i doppioni (cerca l'azienda per dominio, poi aggiorna o crea)
- Simulare dati realistici con la stessa struttura dell'API vera
- Scrivere in Python un calcolo di metriche ripetibile, con CSV pronto per Google Sheets in italiano
- Scegliere e spiegare le metriche giuste: tasso di risposta su invii e per contatto, risposte positive, meeting
- Scrivere e-mail a freddo brevi e personalizzate con l'AI, senza le "impronte" tipiche dei testi generati
- Lavorare in modo sicuro: dati anonimi, nessuna chiave nei file, nessun invio senza OK
