# Che cosa viene controllato

[English](../checks.md) · **Italiano** · [Deutsch](../de/checks.md) · [Français](../fr/checks.md) · [Español](../es/checks.md) · [Português](../pt/checks.md) · [हिन्दी](../hi/checks.md) · [简体中文](../zh/checks.md) · [日本語](../ja/checks.md)

## Sul PC: `screens`

Ogni schermata, in ogni formato e lingua, viene aperta due volte: senza finestra per l'impaginazione, e con una piccola finestra per le immagini. Il gioco gira dentro un viewport grande quanto il telefono, con le impostazioni di ridimensionamento del tuo progetto, quindi la dimensione del tuo monitor non conta.

### Impaginazione

Si basa sulla posizione dei nodi, non sull'immagine, quindi non ha bisogno di un riferimento e funziona dalla prima volta. Il riepilogo è in inglese:

| Nel riepilogo | Significato |
|---|---|
| `text outside the screen`, `button outside the screen` | testo o pulsante fuori dallo schermo, anche solo in parte; ciò che sta in uno `ScrollContainer`, o in un nodo che ritaglia il contenuto, non conta |
| `text leaves its box` | il testo sporge dal `Panel`, `PanelContainer`, `ColorRect` o `NinePatchRect` su cui si trova |
| `text is cut` | una `Label`, una `RichTextLabel` o un pulsante che accorcia il testo per farlo entrare |
| `texts overlap`, `buttons overlap`, `text and button overlap` | testi e pulsanti che si sovrappongono; ciò che è coperto da un riquadro opaco non conta |
| `characters missing from the font` | il font mostrerebbe un quadratino vuoto, o prenderebbe il carattere dal sistema, che cambia da telefono a telefono |
| `missing translation` | una chiave che le altre lingue hanno e questa no |

Un difetto che per ora deve restare va tra quelli noti con **Known defects**, o `accept defects`: da quel momento vengono segnalati solo quelli nuovi. Un difetto che c'è apposta va in `ignore()`, nell'[elenco delle schermate](scenes.md).

### Immagini

Ogni immagine è confrontata con quella in `tests/phonelab/reference/desktop`. Se è cambiata, i risultati contengono un file il cui nome inizia con `CHANGED_`: prima a sinistra, adesso a destra, con una cornice rossa intorno alla differenza.

![Un'immagine cambiata: prima a sinistra, adesso a destra](../images/changed.png)

Un cambiamento non è un errore: va bene, se lo volevi. **All pictures**, o `accept pictures`, lo fa diventare il nuovo riferimento. Con `--strict` conta come errore, il che è utile in una compilazione automatica.

### Lavoro grafico

È il numero di chiamate di disegno e di forme mandate alla scheda grafica, e di nodi che si ridisegnano a ogni fotogramma, per una schermata ferma. A differenza dei fotogrammi al secondo, questi numeri non dipendono dal PC. Viene segnalato un aumento di più di un quarto. Il terzo numero è utile per trovare un'etichetta che viene aggiornata di continuo senza cambiare.

## Sul PC: `frames`

Questa versione è più lenta di una più vecchia? Tutte e due eseguono le stesse animazioni a turno sullo stesso PC, senza finestra. Il numero è il tempo che serve al processore per ogni fotogramma, e per ogni fotogramma conta il turno più veloce, così gli altri programmi non disturbano. I turni sono 3, e fino a 6 se qualcosa sembra più lento. Vengono segnalate due cose:

- `SLOWER FRAMES`: il fotogramma normale richiede almeno il 20% di tempo in più, e almeno 0,3 ms in più.
- `A NEW STUTTER`: il fotogramma peggiore richiede almeno il 40% di tempo in più, e almeno 2 ms in più.

Non misura la scheda grafica. Il numero di una sola versione non dice niente: conta solo il confronto.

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

## Giochi in 3D

Immagini, lavoro grafico, fluidità e telefono simulato funzionano come in 2D. I controlli dell'impaginazione guardano solo testi e pulsanti: un oggetto del mondo 3D nel posto sbagliato si nota solo perché l'immagine è cambiata. `frames` non misura la scheda grafica, che in 3D ha spesso il lavoro maggiore: confronta la fluidità anche con `phone --against`, e prova un telefono vero. Le immagini sul PC sono fatte con il renderer che il tuo progetto usa sui telefoni.

## Che cosa non viene controllato

Velocità reale, calore e batteria di un telefono, suono, pubblicità e acquisti veri, servizi come Play Games, tacche e fotocamere nello schermo, e se il gioco è bello e divertente. Un telefono simulato usa il processore e la scheda grafica del PC, quindi continua a provare il gioco anche su un telefono vero.
