# Ripasso 2 – Annunci di lavoro "Digital Marketer Ads" (simulazione)

## Obiettivo

Secondo ripasso del percorso da GTM Engineer, con il metodo del programma Data Masters. Il tema: le aziende italiane che cercano un **Digital Marketer specializzato in Ads**. Ho trattato gli annunci di lavoro come **segnali di acquisto** e ho costruito una campagna outbound B2B completa, dall'ICP fino al CRM.

> **SIMULAZIONE E DATI ANONIMI.** Qui le aziende si chiamano Azienda A–K. Domini ed e-mail sono finti (`azienda-a.example`). Non è stata inviata nessuna e-mail. Le persone compaiono solo come ruolo, senza nomi né contatti.

## Il flusso

```
Annunci reali → ICP a punti → Clay (domini, aziende, ruoli che decidono)
   → segnali (Claygent, Apify, Crunchbase) → priorità
   → bozze e-mail con Claude → risposta SmartLead (simulata)
   → n8n → HubSpot → metriche e dashboard
```

Il lavoro è diviso in 4 pacchetti:

1. **Annunci e ICP (0 €):** 11 annunci reali raccolti sul web. A ciascuno ho dato un punteggio secondo 5 criteri: tutta Italia, lavoro da remoto o ibrido, livello junior, agenzie di performance ed e-commerce, annuncio recente. Le offerte in sede valgono solo se in Abruzzo.
2. **Liste e decisori in Clay (19,1 crediti di prova):** dominio, dimensione e settore di ogni azienda, poi i ruoli da contattare. Ho cercato solo i titoli: 2 ruoli per azienda, solo in Italia.
3. **Arricchimento e segnali (17,1 crediti Clay + 0,11 $ Apify, piano gratuito):**
   - **Claygent** verifica sul sito dell'azienda se l'offerta Ads è ancora aperta.
   - **Apify** legge le pagine "Lavora con noi".
   - **Crunchbase** (Heat Score) dice se l'azienda sta crescendo.
4. **Messaggi, CRM e misure (0 €):**
   - 3 bozze di e-mail con follow-up.
   - 2 flussi n8n che scrivono in HubSpot.
   - Metriche e dashboard.

## Cosa c'è in questa cartella

| File | Cosa contiene |
|---|---|
| [dati/segnali-priorita-anonimi.csv](dati/segnali-priorita-anonimi.csv) | Le 11 aziende con segnali, punteggio e priorità |
| [dati/ruoli-decisori-anonimi.csv](dati/ruoli-decisori-anonimi.csv) | I ruoli che decidono, trovati con Clay (solo titoli, nessun nome) |
| [dati/bozze-email-anonime.md](dati/bozze-email-anonime.md) | Le 3 bozze di e-mail con i follow-up e il controllo delle "impronte" dell'AI |
| [n8n/r2-segnali-hubspot.json](n8n/r2-segnali-hubspot.json) | Flusso n8n: i segnali di un'azienda vanno in HubSpot, cercata per dominio e poi aggiornata o creata |
| [n8n/r2-risposta-smartlead-hubspot.json](n8n/r2-risposta-smartlead-hubspot.json) | Flusso n8n: una risposta SmartLead simulata (EMAIL_REPLY, "Interested") passa il filtro e porta l'azienda a "Lead qualificato vendite" |

I flussi n8n sono esportati senza credenziali né codici dell'istanza. Per importarli, collega le tue credenziali HubSpot al posto di `CREDENZIALE_HUBSPOT`.

## Strumenti usati

- **Ricerca web (Claude):** annunci di lavoro e criteri dell'ICP
- **Clay:** domini, dati aziendali, ruoli e Claygent per verificare le offerte
- **Apify:** lettura delle pagine lavoro (attore "career site ATS jobs scraper")
- **Crunchbase:** Heat Score, senza account
- **Claude:** bozze di e-mail, formule, controlli, documento della lezione
- **n8n (locale):** automazione verso HubSpot
- **HubSpot CRM gratuito:** proprietà personalizzate `punteggio_segnali` e `priorita_segnali`
- **SmartLead:** solo invio simulato (l'iscrizione richiede un indirizzo con dominio aziendale)

## Risultati (simulati e anonimi)

| Priorità | Aziende |
|---|---|
| Alta | Azienda A (4 punti), Azienda B (3), Azienda C (3) |
| Media | Azienda D (2), Azienda E (1) |
| Bassa | Aziende F, G, H, I, J (offerta Ads chiusa o non trovata in Italia) |
| Da verificare | Azienda K (Clay ha trovato un'azienda estera con lo stesso nome) |

Imbuto: **11 annunci → 10 aziende verificate → 5 con offerta aperta → 3 ad alta priorità → 3 e-mail simulate → 1 risposta positiva.**

- Tasso di risposta: **33,3%**. Tasso di risposte positive: **33,3%**. Meeting: nessuno.
- Costo in denaro: **0 €**. Ho usato 36,2 crediti di prova di Clay e 0,11 $ di Apify, rimanendo nel piano gratuito.
- In HubSpot le 3 aziende ad alta priorità hanno punteggio e priorità. L'Azienda A, dopo la risposta simulata, è passata a "Lead qualificato vendite".

## Lezioni imparate

- **Omonimi:** con nomi di azienda comuni, il "waterfall" dei domini di Clay può sbagliare azienda. Va controllato a mano prima di cercare contatti.
- **Data degli annunci:** gli aggregatori spesso non mostrano la data esatta. Claygent sul sito dell'azienda conferma se l'offerta è ancora aperta, ma non sempre la data.
- **Apify:** gli attori generici non riconoscono tutti i siti lavoro. In 5 casi su 10 il sito non è stato letto, quindi il segnale principale è rimasto Claygent.
- **Ruoli giusti:** nelle aziende piccole decide il fondatore. In quelle grandi serve il filtro sull'anzianità, altrimenti si trovano solo colleghi.
- **Invio:** SmartLead non accetta caselle personali (Outlook, Gmail). Per inviare davvero serve un dominio aziendale con SPF, DKIM e DMARC.

## Cosa è simulato e perché

- **Nessuna e-mail inviata:** prima di contattare aziende vere voglio finire il corso. Inoltre l'invio richiede un mittente chiaro e un dominio dedicato.
- **Aziende anonime:** nel repository pubblico le aziende vere sono sostituite da lettere. I dati reali restano privati.
- **Nessun dato di persone:** solo ruoli. In un repository pubblico i dati delle persone non vanno mai.
