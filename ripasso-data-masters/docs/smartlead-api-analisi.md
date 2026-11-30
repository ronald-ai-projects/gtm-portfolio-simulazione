# Analisi dell'API di SmartLead (ripasso GTM Engineer)

Fonte: documentazione pubblica di SmartLead letta il 30/11/2026.
- Introduzione: https://api.smartlead.ai/introduction
- Guida webhook: https://api.smartlead.ai/guides/webhook-integration
- Statistiche di campagna: https://api.smartlead.ai/api-reference/campaigns/statistics

Non ho un account SmartLead. Quindi qui non c'è nessuna chiamata vera: i numeri dell'esercizio sono **simulati** e anonimi (vedi [statistiche-simulate-anonime.json](../analisi/statistiche-simulate-anonime.json)).

---

## 1. Come ci si autentica

- **Indirizzo base:** `https://server.smartlead.ai/api/v1` (la versione V1 è quella consigliata per i nuovi progetti).
- **Chiave API:** si crea nelle impostazioni del proprio account SmartLead.
- **Come si passa:** la chiave va nell'indirizzo, come parametro `api_key`. Esempio:
  `GET https://server.smartlead.ai/api/v1/campaigns/?api_key=LA_TUA_CHIAVE`
- **Limiti di chiamate:** dipendono dal piano e la pagina non dà numeri. Se si supera il limite arriva l'errore **429**. In quel caso bisogna aspettare e riprovare, ogni volta con un'attesa più lunga.
- **Chiave sbagliata:** arriva l'errore **401** con il messaggio "Invalid API Key".

**Attenzione:** la chiave sta nell'indirizzo, quindi può finire nei log di n8n o del browser. Per le nostre regole:
- la chiave si legge da una variabile d'ambiente (per esempio `SMARTLEAD_API_KEY`) o dalle credenziali di n8n;
- non va mai scritta nei file, nella chat o su GitHub;
- non si condividono gli screenshot o i log delle esecuzioni in cui si vede l'indirizzo completo.

---

## 2. Gli eventi webhook

### Cosa sono

Un webhook è un "avviso automatico". Invece di chiedere ogni 10 minuti a SmartLead "ci sono novità?", è SmartLead che manda un messaggio al nostro indirizzo (per esempio un nodo Webhook di n8n) appena succede qualcosa, come un'apertura o una risposta.
Tecnicamente è una richiesta `POST` con dentro un JSON.

### Come si crea

`POST https://server.smartlead.ai/api/v1/webhook/create?api_key=...` con questi campi:
- `name`: un nome a scelta;
- `webhook_url`: l'indirizzo che riceve gli avvisi (il nodo Webhook di n8n);
- `association_type`: a che livello vale, cioè `user` (tutto l'account), `client` o `campaign` (una sola campagna, con `email_campaign_id`);
- `event_type_map`: quali eventi vogliamo ricevere (vero/falso per ognuno);
- `category_id_map` (facoltativo): filtra l'evento `LEAD_CATEGORY_UPDATED` solo per alcune categorie.

Se per lo stesso evento ci sono più webhook, vince quello a livello `user`.
Ci sono anche le funzioni per leggere, modificare e cancellare un webhook (`/webhook/{id}`, `/webhook/update/{id}`, `/webhook/delete/{id}`).

### Gli 11 eventi

| Evento | Quando arriva | Serve al CRM? |
|---|---|---|
| `EMAIL_SENT` | a ogni invio, anche dei follow-up | Sì: registra l'e-mail sul contatto |
| `FIRST_EMAIL_SENT` | solo al primo invio della sequenza | Sì: segna il contatto come "contattato" |
| `EMAIL_OPEN` | alla prima apertura | Utile ma non decisivo (le aperture non sono affidabili) |
| `EMAIL_LINK_CLICK` | a ogni clic su un link | Facoltativo |
| `EMAIL_REPLY` | a ogni risposta | **Sì, il più importante** |
| `EMAIL_BOUNCE` | e-mail non consegnata | Sì: segna l'indirizzo come non valido |
| `LEAD_UNSUBSCRIBED` | il contatto chiede di non essere più scritto | **Sì, obbligatorio**: blocca ogni altro contatto |
| `LEAD_CATEGORY_UPDATED` | cambia la categoria del contatto (es. Interested, Not Interested) | **Sì**: dice se la risposta è positiva o negativa |
| `CAMPAIGN_STATUS_CHANGED` | la campagna parte, si ferma, finisce | No (serve a chi controlla le campagne) |
| `UNTRACKED_REPLIES` | risposta da un mittente sconosciuto | Da controllare a mano |
| `MANUAL_STEP_REACHED` | la sequenza arriva a un passo manuale | No per il CRM, sì come promemoria |

**Quelli che servono al nostro CRM (HubSpot):** `EMAIL_SENT`, `EMAIL_REPLY`, `LEAD_CATEGORY_UPDATED`, `LEAD_UNSUBSCRIBED`, `EMAIL_BOUNCE`. `EMAIL_OPEN` lo teniamo solo come informazione in più.

### Cosa c'è dentro un avviso (esempi)

- `EMAIL_REPLY`: chi ha risposto (`to_email`), quando (`time_replied`), il testo (`reply_body`), la campagna (`campaign_id`, `campaign_name`) e il passo della sequenza (`sequence_number`).
- `LEAD_CATEGORY_UPDATED`: il contatto (`lead_email`, `lead_data` con `company_name`) e la nuova categoria con il suo "sentimento" (`category`, `sentiment_type`).

### Sicurezza e ripetizioni

- Ogni avviso ha l'intestazione `X-Smartlead-Signature` (firma HMAC SHA256). Con il segreto di firma possiamo controllare che l'avviso arrivi davvero da SmartLead. La pagina non dice dove si trova il segreto: va verificato nell'account.
- Ogni avviso ha anche `X-Request-Id`, un codice unico. Se lo stesso codice arriva due volte, lo ignoriamo: così non creiamo doppioni in HubSpot.
- Il nostro indirizzo deve rispondere 200 entro 30 secondi. Se risponde con un errore 5xx, SmartLead riprova dopo 1 minuto, poi dopo 5 e poi dopo 30. Dopo 3 errori l'avviso è segnato come fallito. Con un errore 4xx non riprova.

---

## 3. Funzioni utili per le statistiche

### Statistiche di campagna (quella usata nell'esercizio)

`GET https://server.smartlead.ai/api/v1/campaigns/{campaign_id}/statistics?api_key=...`

Dà una riga per **ogni e-mail inviata** (non per ogni contatto). Filtri utili:
- `offset` e `limit` per sfogliare i risultati (di base 100 alla volta, al massimo 1000);
- `email_sequence_number`: solo il primo invio (1), solo il follow-up (2), e così via;
- `email_status`: solo `opened`, `clicked`, `replied`, `unsubscribed` o `bounced`;
- `sent_time_start_date` e `sent_time_end_date`: un periodo di invio.

Forma della risposta:
- `total_stats`: quante righe ci sono in tutto (scritto come testo, es. `"10"`);
- `offset`, `limit`;
- `data`: l'elenco delle e-mail. I campi che ci servono di più sono `lead_email`, `lead_category`, `sequence_number`, `sent_time`, `open_time`, `open_count`, `reply_time`, `is_bounced` e `is_unsubscribed`.

Come si contano le metriche da questa risposta:
- **invii** = numero di righe;
- **aperture** = righe con `open_time` pieno;
- **risposte** = righe con `reply_time` pieno;
- **non consegnate** = righe con `is_bounced` vero;
- **positive** = risposte con `lead_category` = "Interested".

Cosa manca: **i meeting**. SmartLead non sa se il meeting è stato fissato davvero. Quel dato arriva dal calendario o da HubSpot.

### Altre funzioni citate nella pagina

- **Analisi della campagna** (`/api-reference/analytics/campaign-performance`): i totali già calcolati. Non l'ho aperta, va letta prima di usarla.
- **Elenco campagne** (`GET /api/v1/campaigns/`): serve per trovare il `campaign_id`.
- **Riepilogo dei webhook** e **reinvio dei webhook**: servono per controllare gli avvisi che non sono arrivati e mandarli di nuovo.

---

## 4. Come lo useremmo nel nostro flusso (SmartLead → n8n → HubSpot)

SmartLead manda le e-mail della campagna (prima e-mail e follow-up dopo 4 giorni), ma solo dopo un OK esplicito. In SmartLead creiamo un webhook a livello `campaign` che punta a un nodo **Webhook** di n8n, con attivi solo gli eventi utili: `EMAIL_SENT`, `EMAIL_REPLY`, `LEAD_CATEGORY_UPDATED`, `LEAD_UNSUBSCRIBED` ed `EMAIL_BOUNCE`.

In n8n il flusso:
1. controlla la firma (`X-Smartlead-Signature`) e scarta i doppioni con `X-Request-Id`;
2. con un nodo **Switch** sceglie cosa fare in base a `event_type`;
3. cerca in HubSpot il contatto tramite l'e-mail e l'azienda tramite il dominio (la stessa logica "cerca, aggiorna o crea" del flusso n8n del corso);
4. scrive in HubSpot cosa è successo: l'e-mail inviata come attività, la risposta come nota con lo stato del lead aggiornato, la categoria "Interested" come nuovo affare nella fase "Meeting da fissare", la disiscrizione e la non consegna come blocco di ogni altro contatto.

Ogni settimana un secondo flusso n8n (con un nodo **Schedule**) chiama la statistica di campagna e calcola i tassi, come fa [analisi_campagna.py](../analisi/analisi_campagna.py). I meeting si contano da HubSpot, non da SmartLead.

La chiave API sta nelle credenziali di n8n, mai nei nodi o nei file. Prima di attivare SmartLead (è a pagamento) servono le informazioni su costo e disdetta e un OK esplicito.
