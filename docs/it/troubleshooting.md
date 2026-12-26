# Quando qualcosa non funziona

[English](../troubleshooting.md) · **Italiano** · [Deutsch](../de/troubleshooting.md) · [Français](../fr/troubleshooting.md) · [Español](../es/troubleshooting.md) · [Português](../pt/troubleshooting.md) · [हिन्दी](../hi/troubleshooting.md) · [简体中文](../zh/troubleshooting.md) · [日本語](../ja/troubleshooting.md)

**Check this computer**, o `python addons/phonelab/phonelab.py doctor`, dice che cosa manca. I registri sono in `.phonelab`.

**Il pannello dice che Phone Lab non è partito («Phone Lab did not start»).** Manca Python o Pillow, oppure Godot non trova Python. Scrivi il percorso completo del programma Python in Editor > Impostazioni dell'editor > Phone Lab > Python.

**Il pannello prova il gioco com'era prima dell'ultima modifica.** Le prove leggono i file sul disco: prima salva scene e script.

**Godot non viene trovato.** Succede solo da un terminale: il pannello usa il Godot in cui si trova. Imposta la variabile `GODOT`, o scrivi `godot = "C:/path/to/Godot.exe"` in `phonelab.local.toml`. Su Windows viene usato da solo il `_console.exe` che gli sta accanto, perché l'altro non scrive i suoi messaggi.

**La copia di prova non è stata costruita.** Leggi `.phonelab/phone/build.txt`. Di solito mancano i modelli di esportazione (Editor > Gestisci modelli d'esportazione), oppure il percorso di Java o dell'SDK di Android non è in Editor > Impostazioni dell'editor > Esporta > Android. Prima assicurati di riuscire a esportare il gioco da Godot.

**Il telefono simulato non parte.** Leggi `.phonelab/phone/emulator.txt`. La virtualizzazione deve essere attiva nel BIOS (spesso «SVM Mode» o «Intel VT-x»). Se lo stesso telefono simulato è aperto in Android Studio, chiudilo. Servono anche alcuni GB liberi sul disco.

**Le immagini sul telefono sono nere.** L'emulatore non riesce a rileggere gli shader che il gioco ha salvato la prima volta. Phone Lab li cancella prima di aprire il gioco. Se succede ancora, prova `gpu = "swiftshader_indirect"`.

**Le prove sul telefono danno errori che non ci sono.** Il telefono simulato ha bisogno di un computer libero. Con altri programmi pesanti aperti scende a pochi fotogrammi al secondo e perde i tocchi. Non eseguire `screens` e `phone` nello stesso momento.

**Le immagini cambiano su un altro computer.** Schede grafiche diverse disegnano i bordi in modo leggermente diverso. Crea le immagini di riferimento sul computer che esegue le prove, o alza `color_tolerance` e `changed_part`. I riferimenti per il telefono dipendono anche dalla versione di Android.

**Un'immagine cambia a ogni prova.** Qualcosa in quella schermata è casuale, o usa l'orologio. Vedi i consigli in [L'elenco delle schermate](scenes.md).

**Ciò che disegna un autoload non è nelle immagini.** Sul PC il gioco gira in un viewport tutto suo, e gli autoload ne restano fuori. Le prove sul telefono invece li vedono.

**`missing translation` non trova niente.** Funziona con i file `.po` e con le risorse `Translation` che conservano l'elenco delle chiavi. Le traduzioni importate da `.csv` sono compresse per impostazione predefinita e non lo conservano: disattiva la compressione nella scheda Importa.
