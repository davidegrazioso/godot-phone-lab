# L'elenco delle schermate

[English](../scenes.md) · **Italiano** · [Deutsch](../de/scenes.md) · [Français](../fr/scenes.md) · [Español](../es/scenes.md) · [Português](../pt/scenes.md) · [हिन्दी](../hi/scenes.md) · [简体中文](../zh/scenes.md) · [日本語](../ja/scenes.md)

Il file `tests/phonelab/scenes.gd` dice a Phone Lab quali schermate e animazioni ha il tuo gioco, e come arrivare a ciascuna. Lo stesso file è usato sul PC e sul telefono simulato.

```gdscript
extends "res://addons/phonelab/scenes.gd"


func screens() -> Array:
	return ["menu", "shop", "game_over"]


func prepare(screen: String) -> void:
	match screen:
		"menu":
			game.show_page("menu")
		"shop":
			game.coins = 250
			game.show_page("shop")
		"game_over":
			game.score = 9999
			game.show_page("game_over")
```

`game` è la scena principale in funzione. Viene riavviata prima di ogni schermata, quindi non resta niente di quella precedente. `tree` è lo `SceneTree`: gli autoload sono in `tree.root.get_node("Name")`.

## Il primo elenco

**Create the files**, o `init`, scrive il primo elenco leggendo il progetto, senza avviarlo. Contiene:

- la scena principale;
- le scene che riempiono lo schermo, e quelle che il gioco apre con `change_scene_to_file()`;
- le pagine nascoste al loro interno, come un negozio che appare quando premi un pulsante.

È un'ipotesi: togli ciò che non è una schermata. Una pagina aperta così può mostrare testi non ancora compilati, perché il gioco non l'ha preparata. I casi difficili non si possono indovinare: aggiungili a mano. Le lingue vengono dalle traduzioni del progetto.

Due funzioni aiutano in `prepare()`:

| Funzione | Che cosa fa |
|---|---|
| `open_scene(path)` | apre un'altra scena al posto di quella principale; scrivi `await` prima. Serve ai giochi che usano `change_scene_to_file()` |
| `open_page(page, in_its_way)` | mostra una pagina nascosta, e nasconde le pagine che la coprono; sono percorsi di nodi, a partire dalla radice della scena |

## Che cosa puoi definire

| Funzione | A che cosa serve | Se non la scrivi |
|---|---|---|
| `screens()` | nomi delle schermate (lettere, cifre, `_` e `-`) | nessuna schermata |
| `prepare(screen)` | porta il gioco su quella schermata; può usare `await` | niente |
| `settle_frames(screen)` | fotogrammi da aspettare dopo `prepare()`; 60 sono un secondo | 10 |
| `animations()` | nomi delle animazioni di cui misurare la fluidità | nessuna animazione |
| `play(animation)` | ne avvia una | niente |
| `animation_frames(animation)` | per quanto misurarla, in fotogrammi | 120 |
| `main_scene()` | la scena da avviare | la scena principale del progetto |
| `set_language(language)` | cambia lingua | `TranslationServer.set_locale()` |
| `extra_texts()` | testi che il tuo gioco disegna da solo, vedi sotto | nessuno |
| `ignore(screen, kind, what)` | restituisce `true` per un difetto che c'è apposta | `false` |
| `state()` | ciò che le [prove sul telefono](phone-tests.md) possono leggere del gioco | vuoto |

## Consigli

- **Mostra i casi difficili**: il nome più lungo, il numero più alto, l'inventario pieno. Una schermata vuota nasconde i difetti.
- **Niente di casuale.** Due prove devono dare la stessa immagine. Usa semi fissi, e ferma ciò che si muove con `game.set_process(false)` quando non conta. Il tempo avanza sempre di un sessantesimo di secondo per ogni fotogramma, quindi i tween e `AnimationPlayer` sono già ripetibili. `Time.get_ticks_msec()` e la data no.
- **Ai contenitori serve un fotogramma.** Se posizioni qualcosa a mano usando la dimensione di un contenitore che finora era nascosto, prima aspettala con `await tree.process_frame`. Il gioco di esempio lo fa nella sua schermata `game`.
- **Le partite salvate** sono sempre vuote quando una prova parte sul PC. Imposta ciò che ti serve in `prepare()`.

## Testi disegnati a mano

I controlli dell'impaginazione leggono la posizione di `Label`, `RichTextLabel` e pulsanti. Un testo disegnato in `_draw()` con `draw_string()` per loro è invisibile, a meno che tu non lo elenchi:

```gdscript
func extra_texts() -> Array:
	return [{"text": "Combo x3", "rect": Rect2(40, 200, 180, 40)}]
```

Il rettangolo è nelle coordinate del viewport.
