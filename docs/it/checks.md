# Che cosa viene controllato

[English](../checks.md) · **Italiano** · [Deutsch](../de/checks.md) · [Français](../fr/checks.md) · [Español](../es/checks.md) · [Português](../pt/checks.md) · [हिन्दी](../hi/checks.md) · [简体中文](../zh/checks.md) · [日本語](../ja/checks.md)

## Sul PC: `screens`

Ogni schermata, in ogni formato e lingua, viene aperta due volte: senza finestra per l'impaginazione, e con una piccola finestra per le immagini. Il gioco gira dentro un viewport grande quanto il telefono, con le impostazioni di ridimensionamento del tuo progetto, quindi la dimensione del tuo monitor non conta.

### Impaginazione

Si basa sulla posizione dei nodi, non sull'immagine, quindi non ha bisogno di un riferimento e funziona dalla prima volta. Il riepilogo è in inglese:

| Nel riepilogo | Significato |
|---|---|
| `text outside the screen`, `button outside the screen` | testo o pulsante fuori dallo schermo, anche solo in parte; ciò che sta in uno `ScrollContainer`, o in un nodo che ritaglia il contenuto, non conta. Sono compresi i pulsanti per le dita, `TouchScreenButton` |
| `text leaves its box` | il testo sporge dal `Panel`, `PanelContainer`, `ColorRect` o `NinePatchRect` su cui si trova |
| `text is cut` | una `Label`, una `RichTextLabel` o un pulsante che accorcia il testo per farlo entrare |
| `texts overlap`, `buttons overlap`, `text and button overlap` | testi e pulsanti che si sovrappongono; ciò che è coperto da un riquadro opaco non conta |
| `characters missing from the font` | il font mostrerebbe un quadratino vuoto, o prenderebbe il carattere dal sistema, che cambia da telefono a telefono |
| `missing translation` | una chiave che le altre lingue hanno e questa no |
| `text partly hidden by an object` | solo per i testi scritti dentro un mondo 3D, con `Label3D` |
| `3D world without a camera` | ci sono oggetti 3D, ma nessuna telecamera che li mostri |
| `text under the camera`, `button under the camera` | solo sul telefono simulato: una fotocamera nello schermo copre una parte di un testo, o più di un decimo di un pulsante |

Un difetto che per ora deve restare va tra quelli noti con **Known defects**, o `accept defects`: da quel momento vengono segnalati solo quelli nuovi. Un difetto che c'è apposta va in `ignore()`, nell'[elenco delle schermate](scenes.md).

### Immagini

Ogni immagine è confrontata con quella in `tests/phonelab/reference/desktop`. Se è cambiata, i risultati contengono un file il cui nome inizia con `CHANGED_`: prima a sinistra, adesso a destra, con una cornice rossa intorno alla differenza.

![Un'immagine cambiata: prima a sinistra, adesso a destra](../images/changed.png)

Un cambiamento non è un errore: va bene, se lo volevi. **All pictures**, o `accept pictures`, lo fa diventare il nuovo riferimento. Con `--strict` conta come errore, il che è utile in una compilazione automatica.

### Oggetti del mondo 3D

Il posto di ogni oggetto 3D sullo schermo viene confrontato con quello che aveva, nel primo formato e nella prima lingua. Il riepilogo dice `3D object gone` (sparito), `new 3D object` (nuovo) o `3D object moved` (spostato) quando si è mosso di più dell'1% dello schermo, con il nome dell'oggetto. Se si è spostato quasi tutto, lo dice in una riga sola: probabilmente la telecamera è in un altro posto.

Anche questi sono cambiamenti, e non errori: **All pictures** li accetta insieme alle immagini. Le particelle sono escluse, perché non sono mai due volte nello stesso posto.

### Lavoro grafico

È il numero di chiamate di disegno e di forme mandate alla scheda grafica, ombre comprese, e di nodi che si ridisegnano a ogni fotogramma, per una schermata ferma. A differenza dei fotogrammi al secondo, questi numeri non dipendono dal PC. Viene segnalato un aumento di più di un quarto. Il terzo numero è utile per trovare un'etichetta che viene aggiornata di continuo senza cambiare.

## Sul PC: `frames`

Questa versione è più lenta di una più vecchia? Tutte e due eseguono le stesse animazioni a turno sullo stesso PC. Phone Lab misura il tempo che ogni fotogramma richiede al processore, senza finestra, e poi alla scheda grafica, con una piccola finestra. Per ogni fotogramma conta il turno più veloce, così gli altri programmi non disturbano. I turni sono 3, e fino a 6 se qualcosa sembra più lento. Vengono segnalate due cose:

- `SLOWER FRAMES`: il fotogramma normale richiede almeno il 20% di tempo in più, e almeno 0,3 ms in più di processore o 0,1 ms in più di scheda grafica.
- `A NEW STUTTER`: il fotogramma peggiore richiede almeno il 40% di tempo in più, e almeno 2 ms in più di processore o 1 ms in più di scheda grafica.

La scheda grafica di un PC è molto più veloce di quella di un telefono, quindi una piccola differenza qui può essere grande lì. Il numero di una sola versione non dice niente: conta solo il confronto.

La versione più vecchia è un tag, un ramo o un commit di git, oppure una cartella (il percorso parte dalla cartella del gioco). Riceve la cartella `addons/phonelab` e l'elenco delle schermate di oggi, quindi un'animazione che usa qualcosa che la versione più vecchia non aveva non si può confrontare.

## Sul telefono simulato: `phone`

| Prova | Che cosa fa |
|---|---|
| `launch` | senza dati salvati, il gioco si apre e mostra qualcosa |
| `screens` | ogni schermata in ogni formato: gli stessi controlli dell'impaginazione, fatti dal gioco sul telefono, e immagini confrontate con `reference/phone` |
| `resume` | tasto Home e ritorno: il gioco è in primo piano, risponde e non è nero |
| `idle` | quante volte al secondo viene disegnata la prima schermata mentre nessuno la tocca, con un limite se imposti `max_idle_fps` |
| le tue | vedi [Prove sul telefono simulato](phone-tests.md) |
| `smoothness` | solo con `--against`: gli intervalli tra i fotogrammi, contati da Android, confrontati con la versione più vecchia |

Dopo ogni prova, nel registro del telefono si cercano errori degli script, chiusure improvvise e blocchi.

<a id="cameras"></a>

### Fotocamere nello schermo

Molti telefoni hanno una fotocamera dentro lo schermo, o una tacca. Alla fine di `screens`, nel primo formato, Android finge di averne una in alto a sinistra, poi una tacca al centro, poi una fotocamera in alto a destra, e ogni schermata viene riaperta con ognuna di loro. Le immagini hanno un nome che inizia con `camera_`, e non sono confrontate con un riferimento. La forma nera che si vede è la zona che Android dice ai giochi di lasciare libera, un po' più grande della fotocamera.

Sinistra e destra sono quelle di un telefono tenuto dritto. In orizzontale la stessa fotocamera finisce vicino a un pollice, e vicino all'altro quando il telefono è girato dall'altra parte. Perciò un gioco in orizzontale che può girarsi, con `Sensor Landscape` come orientamento nelle impostazioni del progetto, viene provato nei due versi. Il riepilogo allora dice `turned the other way`, e il nome dell'immagine contiene `turned`.

Per farle posto, un gioco chiede dov'è la fotocamera con `DisplayServer.get_display_cutouts()`, o quale parte dello schermo è libera con `DisplayServer.get_display_safe_area()`. Quello che sta dentro uno `ScrollContainer` non conta. Con `cameras`, nelle [impostazioni](configuration.md), scegli quali provare.

<a id="3d"></a>

## Giochi in 3D

Ciò che si controlla in 2D si controlla anche in 3D: testi e pulsanti, immagini, lavoro grafico, fluidità, e il telefono simulato con tocchi veri, anche sugli oggetti 3D. In più, Phone Lab guarda dentro il mondo: i suoi oggetti, i suoi testi e la sua telecamera. Le immagini sul PC sono fatte con il renderer che il tuo progetto usa sui telefoni.

È stato provato su una piccola scena e su un gioco completo, Truck Town, uno degli esempi ufficiali di Godot. In copie di quel gioco rotte in 16 modi diversi si è accorto di tutti e 16, e nel gioco sano non ha dato falsi allarmi. Che cosa sapere:

- Non sa dove dovrebbe stare un oggetto: ti dice che cosa è cambiato rispetto al riferimento. Guarda con attenzione le prime immagini.
- Una `GridMap` non viene controllata come oggetto, e un `MultiMeshInstance3D` conta come un oggetto solo: ciò che cambia al loro interno si nota solo nell'immagine.
- Solo un `MeshInstance3D` non trasparente e senza scheletro può nascondere un testo.
- In un gioco dove la telecamera si muove, un testo del mondo tagliato dal bordo dello schermo può essere normale. Accettalo una volta con **Known defects**, oppure mettilo in `ignore()`.
- Un telefono fa molta più fatica di un PC con il 3D: confronta anche con `phone --against`, e prova un telefono vero.

## Che cosa non viene controllato

Velocità reale, calore e batteria di un telefono, suono, pubblicità e acquisti veri, servizi come Play Games, fotocamere e tacche di altre forme e misure, e se il gioco è bello e divertente. Un telefono simulato usa il processore e la scheda grafica del PC, quindi continua a provare il gioco anche su un telefono vero.
