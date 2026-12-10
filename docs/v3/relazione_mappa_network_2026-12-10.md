# INWOOD — Mappa e network delle mobilità lavorative

## Dati e copertura

La versione del 10 dicembre 2026 contiene **834 righe archivistiche**, non necessariamente altrettanti individui unici. I conteggi seguenti precedono i filtri dell’interfaccia; comprendono anche bambini, occupazioni non specificate e righe incomplete. I campi originali restano invariati.

| Raccolta | Righe | Luoghi di morte rappresentati |
|---|---:|---:|
| Pontebba | 405 | 401 |
| Moggio Udinese | 223 | 215 |
| Dogna | 117 | 116 |
| Transilvania | 89 | Non è una raccolta omogenea di decessi |

Nei tre registri italiani sono mappate **732 delle 740 righe con luogo di morte indicato (98,9%)**; altre cinque non lo riportano. Per 725 righe sono disponibili entrambi gli estremi geografici. Queste attestazioni generano 470 collegamenti distinti per raccolta e coppia origine–destinazione: non equivalgono a 470 itinerari realmente percorsi. In 36 righe le coordinate dei due estremi coincidono, quindi non documentano uno spostamento cartografico. Gli anni di morte registrati, disponibili per 740 righe, vanno dal 1855 al 1915.

Le precedenti **104 esclusioni** comprendevano 89 osservazioni transilvane non assimilabili a decessi, dieci toponimi irrisolti e cinque località assenti. La ricerca ha identificato “Aussel” e “Ansee” con Bad Aussee, grazie alla concordanza dei parroci firmatari con la [cronologia della parrocchia](https://www.salzkammergut.graz-seckau.at/dl/OOluJmMJkKMkMJqx4KJK/Pfarrerliste_pdf).

Il livello opzionale transilvano è stato rimosso: **la mappa mostra soltanto i luoghi di morte dei tre registri italiani**. Le 89 righe transilvane restano nei dataset e, quando utilizzabili, nei network; sono classificate come esterne all’ambito della mappa, non come località prive di coordinate. Le ricerche geografiche rimangono documentate, ma i riferimenti comunali non localizzano precisamente fabbriche, colonie, montagne o numeri civici. Restano non rappresentabili sulla carta dei decessi otto toponimi irrisolti e cinque luoghi assenti. Quattro di questi ultimi sono semplici riferimenti a registro e numero d’atto, senza trascrizione biografica. Motivi e fonti sono disponibili nel [repertorio delle identificazioni](geocoding-review.csv) e nell’[audit dei dati](data-usage-audit.csv).

## Che cosa emerge dalla geografia

La distribuzione rivela un sistema pluricentrico, non una sola direttrice verso la Transilvania. Nei campi regionali dei registri italiani ricorrono **Carinzia (115 righe), Stiria (76), Transilvania (61) e Banato (54)**; 60 righe non specificano la regione. La Transilvania costituisce l’8,2% delle 745 righe italiane e l’11,8% delle 518 con Stato attuale non italiano indicato o identificato. Questi sono conteggi documentari, non stime dell’intera emigrazione. Banato, Transilvania e Romania contemporanea non sono categorie intercambiabili. Le 89 osservazioni raccolte negli archivi transilvani non vanno sommate ai decessi per dimostrare una prevalenza della regione: derivano da un diverso disegno di ricerca.

Emergono profili professionali diversi. Fra le righe con Stato non italiano noto, **Moggio presenta 62 attestazioni di edilizia/lavorazione della pietra**, su 95 con occupazione classificabile; Pontebba ne presenta 35, accanto a 53 del settore forestale/legname. A Dogna si contano 15 attestazioni forestali e nove edilizie, su 40 con occupazione classificabile. Moggio mostra dunque un marcato profilo edilizio; Pontebba una maggiore compresenza di mestieri. Per Dogna, invece, i dati attualmente codificati non dimostrano una maggioranza assoluta di boscaioli. Le categorie sono raggruppamenti lessicali esplorativi: non sostituiscono la revisione delle professioni originali né distinguono sempre attività individuali, familiari o fasi della carriera.

**Udine raccoglie 67 attestazioni di destinazione** nei grafi. Il suo peso va interpretato anche alla luce dei trasferimenti ospedalieri, non automaticamente come attrazione lavorativa. Il luogo di morte è un indizio di presenza e una destinazione plausibile, non la prova della durata, del motivo o del carattere definitivo della migrazione.

## Le due visualizzazioni di network

| Visualizzazione, senza filtri | Nodi | Archi distinti per fonte/tipo | Peso totale | Componenti* |
|---|---:|---:|---:|---:|
| Origini e destinazioni attraverso le fonti | 448 | 521 | 791 | 21 |
| Cognomi e destinazioni | 616 | 703 | 808 | 56 |

*Componenti calcolate ignorando la direzione; tutte le unità sono quelle della codifica corrente.*

Il primo è un **grafo geografico diretto, pesato e con relazioni parallele distinte per fonte e tipo di evidenza**. Le frecce collegano origine e morte, lavoro/residenza oppure associazione familiare di un minore. La componente principale contiene 409 nodi; 51 luoghi compaiono in più raccolte. La proiezione semplice, senza auto-collegamenti e senza archi paralleli, ha 496 coppie dirette e densità 0,002477 (0,248%). I 24 archi su uno stesso nodo, di peso complessivo 35, non sono migrazioni.

Con soglia **peso ≥ 2** restano 102 archi e 372 attestazioni, ossia il **47,0% del peso**. I 419 archi singoli rappresentano quindi una parte sostanziale dell’evidenza: filtrarli migliora la leggibilità, ma elimina connessioni storicamente potenzialmente significative.

Il secondo è un **grafo bipartito di associazione**, senza frecce: 218 nodi-cognome e 398 nodi-destinazione. La densità bipartita, dopo aver unificato gli archi paralleli, è 0,008056 (0,806%). Buzzi (84 attestazioni), Pittino (41) e Vuerich (27) sono i cognomi più rappresentati. Queste ricorrenze suggeriscono piste da verificare, ma **non dimostrano parentela, identità personale o catene migratorie**.

## Riflessione tecnica

La mappa usa coordinate geografiche e fondi storici; i grafi usano una disposizione topologica a raggiera, che non rappresenta distanze territoriali. Il grafo dei luoghi parte da una disposizione radiale e viene stabilizzato con il solver `forceAtlas2Based` di **vis-network**, poi fermato; quello dei cognomi usa raggruppamenti radiali deterministici. Non si tratta di un’elaborazione eseguita in Gephi né di una misura di comunità storiche.

La versione integrata attuale prepara i dati con **Python/openpyxl** e li presenta in HTML/JavaScript tramite **Leaflet, MapLibre e vis-network**. Va distinta dai primi grafi esportati da R con visNetwork/htmlwidgets. I filtri sono eseguiti nel browser, mentre gli script di preparazione, il repertorio e gli audit rendono controllabile la trasformazione dei dati.

Lo spessore delle linee cartografiche segue la scala fissa `min(7,5; 1,3 + 1,4 × log₂(1+n))` pixel, dove `n` è il numero di record per raccolta e coppia origine–destinazione. La compressione logaritmica e il limite superiore evitano che pochi legami dominanti coprano la mappa. La selezione modifica l’opacità, non il peso visivo; il conteggio esatto rimane nel tooltip. Le soglie numeriche non vengono ricalibrate passando da uno a tre comuni.

Le metriche dipendono dalla completezza delle fonti e dalla risoluzione dei luoghi: siti industriali e indirizzi distinti nel network possono condividere un riferimento comunale approssimativo sulla carta. Le coordinate mancanti non impediscono di usare una relazione testuale nel grafo. Occorre quindi leggere insieme visualizzazione, record originali e livello di certezza, senza confondere centralità documentaria, mobilità individuale e importanza economica.

Statistiche riproducibili: [JSON dei conteggi e delle metriche](descriptive-statistics.json), generato da `scripts/v3/summarize_network.py` prima dei filtri dell’interfaccia.
