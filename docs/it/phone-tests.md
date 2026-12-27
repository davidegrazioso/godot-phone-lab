# Prove sul telefono simulato

[English](../phone-tests.md) · **Italiano** · [Deutsch](../de/phone-tests.md) · [Français](../fr/phone-tests.md) · [Español](../es/phone-tests.md) · [Português](../pt/phone-tests.md) · [हिन्दी](../hi/phone-tests.md) · [简体中文](../zh/phone-tests.md) · [日本語](../ja/phone-tests.md)

Scrivi le tue prove in `tests/phonelab/phone_tests.py`. Ogni funzione il cui nome inizia con `test_` è una prova e riceve il `phone`.

```python
def test_play(phone):
    phone.show('menu')                     # direttamente a una schermata di scenes.gd
    phone.tap('PlayButton')                # un tocco vero, al centro del pulsante
    phone.wait_for('the round starts', lambda game: game['page'] == 'game')
    phone.picture('round')                 # conservata nei risultati
    phone.check('the score starts at zero', phone.game()['score'] == 0)
```

`game` è ciò che restituisce `state()` nell'[elenco delle schermate](scenes.md):

```gdscript
func state() -> Dictionary:
	return {"page": game.current_page(), "score": game.score}
```

Per eseguire solo alcune prove scrivi `play,language` in **Only**, o usa `phone --only play,language`. `--skip-build` usa di nuovo l'ultima copia di prova, e fa risparmiare tempo mentre scrivi una prova. Se hai cambiato il gioco, o `scenes.gd`, costruiscila di nuovo.

## Che cosa sa fare il telefono

| Funzione | Che cosa fa |
|---|---|
| `show(screen, language=None)` | va direttamente a una schermata di `scenes.gd` |
| `tap(name)` | tocca un pulsante, un testo o un oggetto del mondo 3D, per nome del nodo, percorso o testo scritto; `*` sta per qualsiasi cosa, come in `'Star*'` |
| `hold(name, seconds=1)` | tiene un dito su un pulsante, un testo o un oggetto 3D: per camminare, sterzare, caricare un colpo |
| `tap_at(x, y)`, `swipe(x1, y1, x2, y2, seconds)` | tocca un punto, o trascina un dito; in pixel dello schermo |
| `find(name)` | il pulsante, testo o oggetto 3D visibile: `x`, `y` (il suo centro), `width`, `height`, `text`, `disabled`; oppure `None` |
| `game()` | ciò che restituisce `state()` |
| `screen()` | tutto: dimensioni, pulsanti e testi visibili, e `game` |
| `wait_for(what, ready, seconds=20)` | aspetta che `ready(game)` sia vero e restituisce lo stato; se non succede, la prova finisce |
| `check(what, ok, extra='')` | annota un errore se `ok` è falso, e va avanti |
| `need(what, ok, extra='')` | lo stesso, ma la prova finisce |
| `picture(name)` | scatta un'immagine, controlla che non sia nera e la restituisce come immagine di Pillow |
| `home()`, `back_to_game()`, `back_button()` | il tasto Home, il ritorno al gioco e il tasto Indietro |
| `rotate(turns)` | 0 è in piedi, 1 è un quarto di giro |
| `close()`, `open()`, `reopen()` | chiude e apre il gioco del tutto: un buon modo per provare i salvataggi |
| `clear_data()` | cancella ciò che il gioco ha salvato, e lo chiude; poi chiama `open()` |
| `frame_times(seconds)` | intervalli tra i fotogrammi, e fotogrammi al secondo |

## Cose da sapere

- Un tocco impiega circa un decimo di secondo ad arrivare. Se qualcosa si muove, mira dove sarà: vedi `test_play` nell'esempio.
- Il telefono simulato è lento e irregolare. Aspetta uno stato con `wait_for` invece di usare `time.sleep`.
- Le prove vengono eseguite nell'ordine in cui sono scritte, e il gioco non viene riavviato tra l'una e l'altra. Comincia ogni prova con `show()`, oppure con `clear_data()` e `open()`.
- Mentre è acceso, il telefono simulato scrive 1 o 2 GB di file temporanei. Phone Lab li cancella quando spegne il telefono e dopo **Stop**; se una prova è stata interrotta in un altro modo, prima di quella successiva. Non tocca i file di altri emulatori.

## Come fanno i tocchi a sapere dove andare

La copia di prova del tuo gioco ha un autoload in più, `addons/phonelab/agent.gd`. Quando glielo si chiede, scrive la posizione di pulsanti, testi e oggetti 3D in un file privato del gioco, e Phone Lab lo legge con `adb`. I tocchi non sono simulati dentro il gioco: arrivano da Android, quindi fanno la stessa strada di un dito.

L'aiutante è aggiunto a una copia del progetto, in `.phonelab/copies`. Il tuo progetto non viene cambiato, e l'aiutante si toglie da solo se mai finisse in una versione da pubblicare.
