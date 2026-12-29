# Godot Phone Lab

[English](../../README.md) · [Italiano](../it/README.md) · [Deutsch](../de/README.md) · **Français** · [Español](../es/README.md) · [Português](../pt/README.md) · [हिन्दी](../hi/README.md) · [简体中文](../zh/README.md) · [日本語](../ja/README.md)

Des tests automatiques de ce que les joueurs voient dans un jeu Godot, en 2D ou en 3D. Phone Lab ouvre à ta place chaque écran de ton jeu, dans les formats de téléphone les plus courants et dans chaque langue, sur le PC et sur un téléphone Android simulé, et te dit ce qui s'est cassé. Tu appuies sur un bouton dans l'éditeur, ou tu lances une commande, et tu lis un court résumé.

## À quoi ça sert

Avec 10 écrans, 9 langues et 4 formats de téléphone, il y a 360 écrans à regarder après chaque modification. Phone Lab les regarde à ta place. Quelques exemples de ce qu'il trouve :

- Le titre tient en anglais, mais en italien il est plus long et sort de l'écran.
- Un bouton se retrouve sur un autre, seulement sur les petits téléphones.
- Tu as changé le menu et, sans que tu le remarques, la boutique a changé aussi : tu vois avant et maintenant, avec un cadre rouge.
- Un texte n'a jamais été traduit en allemand.
- La nouvelle version est plus lente que la précédente.
- Sur le téléphone, le jeu ne s'ouvre pas, ou reste noir quand tu reviens de l'écran d'accueil.

**Ce qu'il ne fait pas** : il ne dit pas si le jeu est amusant, il ne découvre pas une erreur dans les règles, comme un score mal compté, sauf si tu écris un test pour cela, et il ne remplace pas un vrai téléphone pour la vitesse, la batterie, les publicités et les achats.

**Ce que tu fais** : tu vérifies une fois la liste de tes écrans, puis tu appuies sur un bouton et tu lis le résultat. Si tu voulais un changement, tu l'acceptes avec un autre bouton.

## Comment ça marche, étape par étape

La première fois, pour que ça marche :

```mermaid
flowchart TD
    copy["Copie le dossier addons/phonelab dans ton projet"] --> plugin["Active le plugin dans Paramètres du projet > Extensions"]
    plugin --> check["Appuie sur <b>Check this computer</b>"]
    check --> missing{"Manque-t-il quelque chose ?"}
    missing -- "oui" --> install["Installe ce qu'il indique, par exemple Python ou Pillow"]
    install --> check
    missing -- "non" --> create["Appuie sur <b>Create the files</b> : il trouve tes écrans"]
    create --> list["Vérifie la liste et ajoute les cas difficiles"]
    list --> test["Appuie sur <b>Test screens</b>"]
    test --> right{"Les images sont-elles bonnes ?"}
    right -- "non" --> fix["Corrige le jeu ou la liste"]
    fix --> test
    right -- "oui" --> accept["Appuie sur <b>All pictures</b> et <b>Graphics work</b> : ils deviennent la référence"]
```

Ensuite, après chaque modification du jeu :

```mermaid
flowchart TD
    change["Tu modifies le jeu et tu enregistres"] --> test["Appuie sur <b>Test screens</b>"]
    test --> opens["Il ouvre chaque écran, dans chaque format de téléphone et chaque langue"]
    opens --> compares["Il vérifie textes, boutons et objets 3D, et compare avec la référence"]
    compares --> says{"Que dit le résumé ?"}
    says -- "<b>THERE ARE PROBLEMS</b>" --> fix["Corrige le jeu"]
    says -- "<b>SOMETHING CHANGED</b>" --> wanted{"Voulais-tu ce changement ?"}
    says -- "<b>ALL OK</b>" --> publish{"Vas-tu publier ?"}
    wanted -- "non" --> fix
    wanted -- "oui" --> accept["Accepte-le : il devient la nouvelle référence"]
    accept --> publish
    fix --> test
    publish -- "non" --> change
    publish -- "oui" --> phone["Appuie sur <b>Test on phone</b> et <b>Compare speed</b>"]
    phone --> fine{"Tout va bien ?"}
    fine -- "non" --> fix
    fine -- "oui" --> real["Essaie sur un vrai téléphone, puis publie"]
```

## Ce qu'il vérifie

- **Mise en page** : textes et boutons hors de l'écran, textes qui sortent de leur cadre ou qui sont coupés, superpositions, caractères absents de la police, traductions manquantes. Cela marche dès la première fois, sans rien à quoi comparer.
- **Images** : chaque écran est comparé à sa référence, avec un cadre rouge autour de ce qui a changé.
- **Monde 3D** : objets disparus, nouveaux ou à un autre endroit, textes écrits dans le monde, caméra manquante. [Ce qu'il faut savoir](checks.md#3d).
- **Travail graphique** : écrans qui demandent plus qu'avant à la carte graphique, ou qui se redessinent pour rien.
- **Fluidité** : cette version contre une plus ancienne, à tour de rôle sur le même ordinateur, pour le processeur et pour la carte graphique.
- **Téléphone simulé** : vraie installation, vrais touchers, bouton d'accueil, rotation, textes et boutons sous la caméra, fermeture et réouverture, et tes propres tests en quelques lignes de Python.

Ton projet est seulement lu : la copie de test pour le téléphone est faite ailleurs. Tes parties sauvegardées ne sont pas touchées.

![Le panneau dans l'éditeur, avec une image qui a changé](../images/panel.png)

## Ce qu'il te faut

- Godot 4.8 est la version avec laquelle il a été essayé. Le panneau demande au moins Godot 4.6.
- Python 3.11 ou plus récent, avec Pillow : `python -m pip install Pillow`
- Seulement pour le téléphone : Android Studio avec un téléphone simulé (il a été essayé avec Android 14), et un préréglage d'exportation Android qui marche dans ton projet.

Il a été essayé sous Windows 11. Le code pour macOS et Linux existe, mais personne ne l'a encore essayé.

## L'utiliser dans ton jeu

1. Copie le dossier `addons/phonelab` dans ton projet.
2. Active **Godot Phone Lab** dans Projet > Paramètres du projet > Extensions. Le panneau **Phone Lab** apparaît en bas de l'éditeur.
3. Appuie sur **Check this computer** : il dit ce qui manque. Appuie ensuite sur **Create the files** : il crée `phonelab.toml` et `tests/phonelab`, avec une première liste de tes écrans faite en lisant le projet.
4. Vérifie la liste dans `tests/phonelab/scenes.gd`, et ajoute les cas difficiles, que personne ne peut deviner : une partie perdue avec un score très élevé, le nom le plus long, un inventaire plein.

```gdscript
extends "res://addons/phonelab/scenes.gd"


func screens() -> Array:
	return ["menu", "shop", "game_over"]


func prepare(screen: String) -> void:
	match screen:
		"menu":
			pass  # la scène principale, telle qu'elle s'ouvre
		"shop":
			await open_scene("res://shop.tscn")  # trouvée en lisant le projet
		"game_over":
			game.score = 9999  # un cas difficile, ajouté à la main
			game.show_page("game_over")
```

5. Enregistre, et appuie sur **Test screens**. Regarde les images et, si elles sont bonnes, fais-en la référence avec **All pictures** et **Graphics work**.
6. Ajoute `addons/phonelab/*` et `tests/*` aux fichiers à exclure dans tes préréglages d'exportation : les joueurs n'en ont pas besoin.

Si ton jeu contient de la publicité, lis [ceci](configuration.md#ads) avant d'appuyer sur **Test on phone**.

## Boutons et commandes

Tout ce que fait le panneau peut aussi se faire depuis un terminal, dans le dossier du jeu, par exemple dans une compilation automatique. Toutes les commandes commencent par `python addons/phonelab/phonelab.py`.

| Bouton | Commande | Ce qu'il fait |
|---|---|---|
| Create the files | `init` | crée les fichiers pour un nouveau jeu, avec une première liste de ses écrans |
| Check this computer | `doctor` | dit ce qui manque sur cet ordinateur |
| Test screens | `screens` | mise en page, images et travail graphique, sur le PC |
| Test on phone | `phone` | les tests sur le téléphone simulé ; cela prend quelques minutes |
| Compare speed | `frames` | cette version est-elle plus lente qu'une plus ancienne ? |
| Accept | `accept pictures work defects` | ce que le dernier test a trouvé devient la référence ; un ou plusieurs des trois mots |

- **Only**, ou `--only menu,shop_*`, choisit les écrans, les animations ou les tests du téléphone.
- **Against**, ou `--against v1.2`, choisit la version plus ancienne : quelque chose que git connaît, ou un dossier.
- `--strict` compte aussi comme un échec une différence avec la référence.
- `--skip-build` réutilise la dernière copie de test, et `--leave-on` n'éteint pas le téléphone simulé. Les deux sont pour `phone`.

Dans le panneau, un double clic sur le nom d'une image l'ouvre en taille réelle.

Le résumé est aussi enregistré dans `.phonelab/<command>/summary.txt` :

```
THERE ARE PROBLEMS - Star Catch, screens, 25 checks in 0.2 minutes, 2026-12-26 20:05

NEW LAYOUT DEFECTS: 1
  text outside the screen: Prendi tutte le stelle che cadono  (screen menu; language it; 1080x2400)
```

Le programme se termine avec 0 si tout va bien ou si quelque chose a seulement changé, 1 s'il y a des erreurs ou de nouveaux défauts, 2 s'il n'a pas pu fonctionner.

## L'essayer avec l'exemple

Ce dépôt est lui-même un petit jeu Godot, Star Catch, avec ses tests et avec l'extension déjà activée. Télécharge-le, ouvre-le dans Godot et appuie sur **Test screens**, ou utilise un terminal :

```
git clone https://github.com/davidegrazioso/godot-phone-lab
cd godot-phone-lab
python addons/phonelab/phonelab.py doctor
python addons/phonelab/phonelab.py screens
```

Si le terminal ne trouve pas Godot, donne son chemin à la variable `GODOT`.

## Documentation

- [La liste des écrans](scenes.md)
- [Ce qui est vérifié, et ce qui ne l'est pas](checks.md)
- [Tests sur le téléphone simulé](phone-tests.md)
- [Réglages](configuration.md)
- [Quand quelque chose ne marche pas](troubleshooting.md)

## Trouve-t-il vraiment les défauts ?

`python selftest.py` casse exprès des copies de l'exemple et d'une petite scène 3D, de 23 façons différentes, et vérifie que chaque défaut est signalé et que les jeux sains ne donnent pas de fausses alertes. Il appuie aussi sur les boutons du panneau, essaie la première liste des écrans sur un jeu à plusieurs scènes, et vérifie que cette documentation dit la même chose dans toutes ses langues. Lance-le après avoir modifié Phone Lab.

## Licence

[MIT](../../LICENSE). L'émulateur Android appartient à Google et n'est pas inclus.
