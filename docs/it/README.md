# Godot Phone Lab

[English](../../README.md) · **Italiano** · [Deutsch](../de/README.md) · [Français](../fr/README.md) · [Español](../es/README.md) · [Português](../pt/README.md) · [हिन्दी](../hi/README.md) · [简体中文](../zh/README.md) · [日本語](../ja/README.md)

Prove automatiche di ciò che i giocatori vedono in un gioco Godot, in 2D o in 3D. Phone Lab apre al posto tuo ogni schermata del gioco, nei formati di telefono più comuni e in ogni lingua, sul PC e su un telefono Android simulato, e ti dice che cosa si è rotto. Premi un pulsante nell'editor, o lanci un comando, e leggi un breve riepilogo.

## A che cosa serve

Con 10 schermate, 9 lingue e 4 formati di telefono ci sono 360 schermate da guardare dopo ogni modifica. Phone Lab le guarda al posto tuo. Alcuni esempi di ciò che trova:

- Il titolo ci sta in inglese, ma in italiano è più lungo ed esce dallo schermo.
- Un pulsante finisce sopra un altro, solo sui telefoni piccoli.
- Hai cambiato il menu e, senza accorgertene, è cambiato anche il negozio: vedi prima e adesso, con una cornice rossa.
- Un testo non è mai stato tradotto in tedesco.
- La nuova versione è più lenta di quella di prima.
- Sul telefono il gioco non si apre, o resta nero quando torni dalla schermata Home.

**Che cosa non fa**: non dice se il gioco è divertente, non scopre un errore nelle regole, come un punteggio contato male, a meno che tu non scriva una prova apposta, e non sostituisce un telefono vero per velocità, batteria, pubblicità e acquisti.

**Che cosa fai tu**: controlli una volta l'elenco delle tue schermate, poi premi un pulsante e leggi il risultato. Se un cambiamento lo volevi, lo accetti con un altro pulsante.

## Come funziona, passo per passo

La prima volta, per farlo funzionare:

```mermaid
flowchart TD
    copy["Copia la cartella addons/phonelab nel tuo progetto"] --> plugin["Attiva il plugin in Impostazioni del progetto > Estensioni"]
    plugin --> check["Premi <b>Check this computer</b>"]
    check --> missing{"Manca qualcosa?"}
    missing -- "sì" --> install["Installa ciò che dice, per esempio Python o Pillow"]
    install --> check
    missing -- "no" --> create["Premi <b>Create the files</b>: trova le tue schermate"]
    create --> list["Controlla l'elenco e aggiungi i casi difficili"]
    list --> test["Premi <b>Test screens</b>"]
    test --> right{"Le immagini vanno bene?"}
    right -- "no" --> fix["Correggi il gioco o l'elenco"]
    fix --> test
    right -- "sì" --> accept["Premi <b>All pictures</b> e <b>Graphics work</b>: diventano il riferimento"]
```

Poi, dopo ogni modifica al gioco:

```mermaid
flowchart TD
    change["Modifichi il gioco e salvi"] --> test["Premi <b>Test screens</b>"]
    test --> opens["Apre ogni schermata, in ogni formato di telefono e lingua"]
    opens --> compares["Controlla testi, pulsanti e oggetti 3D, e confronta con il riferimento"]
    compares --> says{"Che cosa dice il riepilogo?"}
    says -- "<b>THERE ARE PROBLEMS</b>" --> fix["Correggi il gioco"]
    says -- "<b>SOMETHING CHANGED</b>" --> wanted{"Il cambiamento lo volevi?"}
    says -- "<b>ALL OK</b>" --> publish{"Stai per pubblicare?"}
    wanted -- "no" --> fix
    wanted -- "sì" --> accept["Accettalo: diventa il nuovo riferimento"]
    accept --> publish
    fix --> test
    publish -- "no" --> change
    publish -- "sì" --> phone["Premi <b>Test on phone</b> e <b>Compare speed</b>"]
    phone --> fine{"Va tutto bene?"}
    fine -- "no" --> fix
    fine -- "sì" --> real["Provalo su un telefono vero, poi pubblica"]
```

## Che cosa controlla

- **Impaginazione**: testi e pulsanti fuori dallo schermo, testi che escono dal loro riquadro o sono tagliati, sovrapposizioni, caratteri che mancano nel font, traduzioni mancanti. Funziona dalla prima volta, senza niente con cui confrontare.
- **Immagini**: ogni schermata è confrontata con il suo riferimento, con una cornice rossa intorno a ciò che è cambiato.
- **Mondo 3D**: oggetti spariti, nuovi o in un altro posto, testi scritti dentro il mondo, telecamera mancante. [Che cosa sapere](checks.md#3d).
- **Lavoro grafico**: schermate che chiedono alla scheda grafica più di prima, o che si ridisegnano per niente.
- **Fluidità**: questa versione contro una più vecchia, a turno sullo stesso computer, per il processore e per la scheda grafica.
- **Telefono simulato**: installazione vera, tocchi veri, tasto Home, rotazione, testi e pulsanti sotto la fotocamera, chiusura e riapertura, e le tue prove in poche righe di Python.

Il tuo progetto viene solo letto: la copia di prova per il telefono è fatta altrove. Le tue partite salvate non vengono toccate.

![Il pannello nell'editor, con un'immagine cambiata](../images/panel.png)

## Che cosa serve

- Godot 4.8 è la versione con cui è stato provato. Il pannello richiede almeno Godot 4.6.
- Python 3.11 o più recente, con Pillow: `python -m pip install Pillow`
- Solo per il telefono: Android Studio con un telefono simulato (è stato provato con Android 14), e un preset di esportazione Android che funziona nel tuo progetto.

È stato provato su Windows 11. Il codice per macOS e Linux c'è, ma nessuno lo ha ancora provato.

## Usarlo nel tuo gioco

1. Copia la cartella `addons/phonelab` nel tuo progetto.
2. Attiva **Godot Phone Lab** in Progetto > Impostazioni del progetto > Estensioni. In basso nell'editor compare il pannello **Phone Lab**.
3. Premi **Check this computer**: dice che cosa manca. Poi premi **Create the files**: crea `phonelab.toml` e `tests/phonelab`, con un primo elenco delle tue schermate ricavato leggendo il progetto.
4. Controlla l'elenco in `tests/phonelab/scenes.gd`, e aggiungi i casi difficili, che nessuno può indovinare: una partita persa con un punteggio altissimo, il nome più lungo, l'inventario pieno.

```gdscript
extends "res://addons/phonelab/scenes.gd"


func screens() -> Array:
	return ["menu", "shop", "game_over"]


func prepare(screen: String) -> void:
	match screen:
		"menu":
			pass  # la scena principale, come si apre
		"shop":
			await open_scene("res://shop.tscn")  # trovata leggendo il progetto
		"game_over":
			game.score = 9999  # un caso difficile, aggiunto a mano
			game.show_page("game_over")
```

5. Salva, e premi **Test screens**. Guarda le immagini e, se vanno bene, falle diventare il riferimento con **All pictures** e **Graphics work**.
6. Aggiungi `addons/phonelab/*` e `tests/*` ai file da escludere nei tuoi preset di esportazione: ai giocatori non servono.

Se il tuo gioco ha la pubblicità, leggi [questo](configuration.md#ads) prima di premere **Test on phone**.

## Pulsanti e comandi

Tutto ciò che fa il pannello si può fare anche da un terminale, nella cartella del gioco, per esempio in una compilazione automatica. Tutti i comandi iniziano con `python addons/phonelab/phonelab.py`.

| Pulsante | Comando | Che cosa fa |
|---|---|---|
| Create the files | `init` | crea i file per un gioco nuovo, con un primo elenco delle sue schermate |
| Check this computer | `doctor` | dice che cosa manca su questo computer |
| Test screens | `screens` | impaginazione, immagini e lavoro grafico, sul PC |
| Test on phone | `phone` | le prove sul telefono simulato; ci vuole qualche minuto |
| Compare speed | `frames` | questa versione è più lenta di una più vecchia? |
| Accept | `accept pictures work defects` | ciò che ha trovato l'ultima prova diventa il riferimento; una o più delle tre parole |

- **Only**, o `--only menu,shop_*`, sceglie le schermate, le animazioni o le prove sul telefono.
- **Against**, o `--against v1.2`, sceglie la versione più vecchia: qualcosa che git conosce, o una cartella.
- `--strict` considera un errore anche una differenza dal riferimento.
- `--skip-build` usa di nuovo l'ultima copia di prova, e `--leave-on` non spegne il telefono simulato. Valgono entrambi per `phone`.

Nel pannello, un doppio clic sul nome di un'immagine la apre a grandezza intera.

Il riepilogo è salvato anche in `.phonelab/<command>/summary.txt`:

```
THERE ARE PROBLEMS - Star Catch, screens, 25 checks in 0.2 minutes, 2026-12-26 20:05

NEW LAYOUT DEFECTS: 1
  text outside the screen: Prendi tutte le stelle che cadono  (screen menu; language it; 1080x2400)
```

Il programma termina con 0 se va tutto bene o se qualcosa è solo cambiato, con 1 se ci sono errori o difetti nuovi, con 2 se non è riuscito a partire.

## Provarlo con l'esempio

Questo repository è esso stesso un piccolo gioco Godot, Star Catch, con le sue prove e con il plugin già attivo. Scaricalo, aprilo in Godot e premi **Test screens**, oppure usa un terminale:

```
git clone https://github.com/davidegrazioso/godot-phone-lab
cd godot-phone-lab
python addons/phonelab/phonelab.py doctor
python addons/phonelab/phonelab.py screens
```

Se il terminale non trova Godot, imposta la variabile `GODOT` con il suo percorso.

## Documentazione

- [L'elenco delle schermate](scenes.md)
- [Che cosa viene controllato, e che cosa no](checks.md)
- [Prove sul telefono simulato](phone-tests.md)
- [Impostazioni](configuration.md)
- [Quando qualcosa non funziona](troubleshooting.md)

## Trova davvero i difetti?

`python selftest.py` rompe apposta delle copie dell'esempio e di una piccola scena 3D, in 23 modi diversi, e controlla che ogni difetto sia segnalato e che i giochi sani non diano falsi allarmi. Preme anche i pulsanti del pannello, prova il primo elenco delle schermate su un gioco con più scene, e controlla che questa documentazione dica le stesse cose in tutte le lingue. Lancialo dopo aver modificato Phone Lab.

## Licenza

[MIT](../../LICENSE). L'emulatore Android è di Google e non è incluso.
