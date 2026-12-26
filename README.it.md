# Godot Phone Lab

*[Read in English](README.md)*

Prove automatiche per quello che i giocatori vedono in un gioco Godot: ogni schermata, nei formati di telefono più comuni e in
ogni lingua, sul PC e su un telefono Android simulato. Un comando solo, e un riepilogo breve da leggere.

- **Disposizione**: testi e pulsanti fuori dallo schermo, testi che escono dal riquadro o sono tagliati, sovrapposizioni,
  caratteri che mancano nel font, traduzioni mancanti. Funziona dalla prima volta, senza niente con cui confrontare.
- **Immagini**: ogni schermata confrontata con quella di riferimento, con un riquadro rosso attorno a quello che è cambiato.
- **Lavoro grafico**: schermate che chiedono alla scheda grafica più di prima, o che si ridisegnano senza motivo.
- **Fluidità**: questa versione contro una precedente, a turno sullo stesso computer.
- **Telefono simulato**: installazione vera, tocchi veri, tasto Home, rotazione, chiusura e riapertura, e le tue prove in
  poche righe di Python.

Il tuo progetto viene solo letto: la copia di prova per il telefono si costruisce altrove. I tuoi salvataggi non si toccano.

![Un'immagine cambiata: prima a sinistra, adesso a destra](docs/images/changed.png)

## Cosa serve

- Godot 4 e Python 3.11 o più recente, con Pillow: `python -m pip install Pillow`
- Solo per il telefono: Android Studio con un telefono simulato (provato con Android 14) e, nel progetto, un'esportazione
  Android che funziona

Provato su Windows 11 con Godot 4.8. Il codice per macOS e Linux c'è, ma nessuno l'ha ancora provato.

## Provarlo con l'esempio

Questo repository è anche un piccolo gioco Godot, Star Catch, con le sue prove.

```
git clone https://github.com/davidegrazioso/godot-phone-lab
cd godot-phone-lab
python addons/phonelab/phonelab.py doctor
python addons/phonelab/phonelab.py screens
python addons/phonelab/phonelab.py phone
```

Se Godot non viene trovato, metti il suo percorso nella variabile `GODOT`.

## Usarlo nel tuo gioco

1. Copia la cartella `addons/phonelab` nel progetto. Non c'è nessun plugin da attivare.
2. Dalla cartella del gioco lancia `python addons/phonelab/phonelab.py init`. Crea `phonelab.toml` e `tests/phonelab`.
3. Elenca le schermate in `tests/phonelab/scenes.gd`: un nome, e come arrivarci (c'è un esempio nel
   [README inglese](README.md#use-it-in-your-game)).
4. Lancia `screens`. Guarda le immagini in `.phonelab/screens/pictures` e, se vanno bene, falle diventare il riferimento con
   `accept pictures work`.
5. Aggiungi `addons/phonelab/*` e `tests/*` ai file da escludere nelle esportazioni: ai giocatori non servono.

Se il gioco ha la pubblicità, leggi [questa parte](docs/configuration.md#ads-servers-and-other-things-that-must-not-be-real)
prima di usare `phone`.

## Comandi

Cominciano tutti con `python addons/phonelab/phonelab.py`.

| Comando | Cosa fa |
|---|---|
| `init` | crea i file per un gioco nuovo |
| `doctor` | dice cosa manca su questo computer |
| `screens` | disposizione, immagini e lavoro grafico, sul PC. `--only menu,shop_*`, `--strict` |
| `frames --against v1.2` | è più lento di quella versione? La versione è una che git conosce, o una cartella |
| `phone` | le prove sul telefono simulato. `--only launch,play`, `--against v1.2`, `--skip-build`, `--leave-on`, `--strict` |
| `accept pictures work defects` | quello che ha trovato l'ultima prova diventa il riferimento. Uno o più dei tre, `--only` per scegliere |

Il riepilogo resta in `.phonelab/<comando>/summary.txt`. Il programma finisce con 0 se va tutto bene o se è solo cambiato
qualcosa, 1 se ci sono errori o difetti nuovi, 2 se non è riuscito a partire. Con `--strict` anche un cambiamento dà 1.

## Documentazione

In inglese: [elenco delle schermate](docs/scenes.md), [cosa viene controllato e cosa no](docs/checks.md),
[prove sul telefono simulato](docs/phone-tests.md), [impostazioni](docs/configuration.md),
[quando qualcosa non funziona](docs/troubleshooting.md).

## Trova davvero i difetti?

`python selftest.py` rovina apposta delle copie dell'esempio, in dieci modi diversi, e controlla che ogni difetto venga segnalato
e che il gioco sano non dia falsi allarmi. Va lanciato dopo ogni modifica a Phone Lab.

## Licenza

[MIT](LICENSE). L'emulatore Android è di Google e non è incluso.
