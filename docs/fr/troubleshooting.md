# Quand quelque chose ne marche pas

[English](../troubleshooting.md) · [Italiano](../it/troubleshooting.md) · [Deutsch](../de/troubleshooting.md) · **Français** · [Español](../es/troubleshooting.md) · [Português](../pt/troubleshooting.md) · [हिन्दी](../hi/troubleshooting.md) · [简体中文](../zh/troubleshooting.md) · [日本語](../ja/troubleshooting.md)

**Check this computer**, ou `python addons/phonelab/phonelab.py doctor`, dit ce qui manque. Les journaux sont dans `.phonelab`.

**Le panneau dit que Phone Lab n'a pas démarré (« Phone Lab did not start »).** Il manque Python ou Pillow, ou Godot ne trouve pas Python. Écris le chemin complet du programme Python dans Éditeur > Paramètres de l'éditeur > Phone Lab > Python.

**Le panneau teste le jeu tel qu'il était avant la dernière modification.** Les tests lisent les fichiers sur le disque : enregistre d'abord les scènes et les scripts.

**Godot n'est pas trouvé.** Cela n'arrive que depuis un terminal : le panneau utilise le Godot dans lequel il se trouve. Règle la variable `GODOT`, ou écris `godot = "C:/path/to/Godot.exe"` dans `phonelab.local.toml`. Sous Windows, le `_console.exe` placé à côté est utilisé automatiquement, parce que l'autre n'écrit pas ses messages.

**La copie de test n'a pas été construite.** Lis `.phonelab/phone/build.txt`. En général il manque les modèles d'exportation (Éditeur > Gérer les modèles d'exportation), ou le chemin de Java ou du SDK Android n'est pas dans Éditeur > Paramètres de l'éditeur > Exporter > Android. Assure-toi d'abord que tu peux exporter le jeu depuis Godot.

**Le téléphone simulé ne démarre pas.** Lis `.phonelab/phone/emulator.txt`. La virtualisation doit être activée dans le BIOS (souvent « SVM Mode » ou « Intel VT-x »). Si le même téléphone simulé est ouvert dans Android Studio, ferme-le. Il faut aussi quelques Go libres sur le disque.

**Les images sur le téléphone sont noires.** L'émulateur n'arrive pas à relire les shaders que le jeu a enregistrés la première fois. Phone Lab les efface avant d'ouvrir le jeu. Si cela arrive encore, essaie `gpu = "swiftshader_indirect"`.

**Les tests du téléphone donnent des erreurs qui n'existent pas.** Le téléphone simulé a besoin d'un ordinateur libre. Avec d'autres programmes lourds ouverts, il tombe à quelques images par seconde et perd des touchers. Ne lance pas `screens` et `phone` en même temps.

**Les images changent sur un autre ordinateur.** Des cartes graphiques différentes dessinent les bords un peu différemment. Fais les images de référence sur l'ordinateur qui lance les tests, ou augmente `color_tolerance` et `changed_part`. Les références du téléphone dépendent aussi de la version d'Android.

**Une image change à chaque test.** Quelque chose dans cet écran est aléatoire, ou utilise l'horloge. Vois les conseils dans [La liste des écrans](scenes.md).

**Ce que dessine un autoload n'est pas dans les images.** Sur le PC, le jeu tourne dans son propre viewport, et les autoloads restent dehors. Les tests sur le téléphone, eux, les voient.

**`missing translation` ne trouve rien.** Cela marche avec les fichiers `.po` et les ressources `Translation` qui gardent leur liste de clés. Les traductions importées d'un `.csv` sont compressées par défaut et ne la gardent pas : désactive la compression dans l'onglet Importer.
