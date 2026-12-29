# Ce qui est vérifié

[English](../checks.md) · [Italiano](../it/checks.md) · [Deutsch](../de/checks.md) · **Français** · [Español](../es/checks.md) · [Português](../pt/checks.md) · [हिन्दी](../hi/checks.md) · [简体中文](../zh/checks.md) · [日本語](../ja/checks.md)

## Sur le PC : `screens`

Chaque écran, dans chaque format et chaque langue, est ouvert deux fois : sans fenêtre pour la mise en page, et avec une petite fenêtre pour les images. Le jeu tourne dans un viewport aussi grand que le téléphone, avec les réglages d'étirement de ton projet, donc la taille de ton moniteur n'a pas d'importance.

### Mise en page

Elle se base sur la position des nœuds, pas sur l'image : elle n'a donc pas besoin de référence et marche dès la première fois. Le résumé est en anglais :

| Dans le résumé | Signification |
|---|---|
| `text outside the screen`, `button outside the screen` | texte ou bouton hors de l'écran, même en partie ; ce qui est dans un `ScrollContainer`, ou dans un nœud qui rogne son contenu, ne compte pas. Les boutons pour les doigts, `TouchScreenButton`, sont compris |
| `text leaves its box` | le texte dépasse du `Panel`, `PanelContainer`, `ColorRect` ou `NinePatchRect` sur lequel il se trouve |
| `text is cut` | un `Label`, un `RichTextLabel` ou un bouton qui raccourcit son texte pour le faire tenir |
| `texts overlap`, `buttons overlap`, `text and button overlap` | textes et boutons qui se superposent ; ce qu'un cadre opaque recouvre ne compte pas |
| `characters missing from the font` | la police afficherait un carré vide, ou emprunterait le caractère au système, qui change d'un téléphone à l'autre |
| `missing translation` | une clé que les autres langues ont et pas celle-ci |
| `text partly hidden by an object` | seulement pour les textes écrits dans un monde 3D, avec `Label3D` |
| `3D world without a camera` | il y a des objets 3D, mais aucune caméra qui les montre |
| `text under the camera`, `button under the camera` | seulement sur le téléphone simulé : une caméra dans l'écran couvre une partie d'un texte, ou plus d'un dixième d'un bouton |

Un défaut qui doit rester pour l'instant va dans les défauts connus avec **Known defects**, ou `accept defects` : à partir de là, seuls les nouveaux sont signalés. Un défaut voulu va dans `ignore()`, dans la [liste des écrans](scenes.md).

### Images

Chaque image est comparée à celle de `tests/phonelab/reference/desktop`. Si elle a changé, les résultats contiennent un fichier dont le nom commence par `CHANGED_` : avant à gauche, maintenant à droite, avec un cadre rouge autour de la différence.

![Une image qui a changé : avant à gauche, maintenant à droite](../images/changed.png)

Un changement n'est pas un échec : c'est bien si tu le voulais. **All pictures**, ou `accept pictures`, en fait la nouvelle référence. Avec `--strict` il compte comme un échec, ce qui est utile dans une compilation automatique.

### Objets du monde 3D

La place de chaque objet 3D sur l'écran est comparée à celle qu'il avait, dans le premier format et la première langue. Le résumé dit `3D object gone` (disparu), `new 3D object` (nouveau) ou `3D object moved` (déplacé) quand il a bougé de plus de 1 % de l'écran, avec le nom de l'objet. Si presque tout a bougé, il le dit en une seule ligne : la caméra est probablement à un autre endroit.

Ce sont aussi des changements, et non des erreurs : **All pictures** les accepte avec les images. Les particules sont laissées de côté, car elles ne sont jamais deux fois au même endroit.

### Travail graphique

C'est le nombre d'appels de dessin et de formes envoyés à la carte graphique, ombres comprises, et de nœuds qui se redessinent à chaque image, pour un écran immobile. Contrairement aux images par seconde, ces nombres ne dépendent pas du PC. Une hausse de plus d'un quart est signalée. Le troisième nombre aide à trouver un label mis à jour sans arrêt alors qu'il ne change pas.

## Sur le PC : `frames`

Cette version est-elle plus lente qu'une plus ancienne ? Les deux jouent les mêmes animations à tour de rôle sur le même PC. Phone Lab mesure le temps que chaque image demande au processeur, sans fenêtre, puis à la carte graphique, avec une petite fenêtre. Pour chaque image, c'est le passage le plus rapide qui compte, pour que les autres programmes ne gênent pas. Il y a 3 passages, et jusqu'à 6 si quelque chose semble plus lent. Deux choses sont signalées :

- `SLOWER FRAMES` : l'image habituelle prend au moins 20 % de temps en plus, et au moins 0,3 ms de plus de processeur ou 0,1 ms de plus de carte graphique.
- `A NEW STUTTER` : la pire image prend au moins 40 % de temps en plus, et au moins 2 ms de plus de processeur ou 1 ms de plus de carte graphique.

La carte graphique d'un PC est bien plus rapide que celle d'un téléphone, donc une petite différence ici peut être grande là-bas. Le nombre d'une seule version ne veut rien dire : seule la comparaison compte.

La version plus ancienne est un tag, une branche ou un commit git, ou un dossier (son chemin part du dossier du jeu). Elle reçoit le `addons/phonelab` et la liste des écrans d'aujourd'hui, donc une animation qui utilise quelque chose que l'ancienne version n'avait pas ne peut pas être comparée.

## Sur le téléphone simulé : `phone`

| Test | Ce qu'il fait |
|---|---|
| `launch` | sans données sauvegardées, le jeu s'ouvre et montre quelque chose |
| `screens` | chaque écran dans chaque format : les mêmes vérifications de mise en page, faites par le jeu sur le téléphone, et des images comparées à `reference/phone` |
| `resume` | bouton d'accueil et retour : le jeu est au premier plan, répond, et n'est pas noir |
| `idle` | combien de fois par seconde le premier écran est dessiné quand personne ne le touche, avec une limite si tu règles `max_idle_fps` |
| les tiens | voir [Tests sur le téléphone simulé](phone-tests.md) |
| `smoothness` | seulement avec `--against` : les intervalles entre les images, comptés par Android, comparés à la version plus ancienne |

Après chaque test, on cherche dans le journal du téléphone les erreurs de script, les plantages et les blocages.

<a id="cameras"></a>

### Caméras dans l'écran

Beaucoup de téléphones ont une caméra dans l'écran, ou une encoche. À la fin de `screens`, dans le premier format, Android fait semblant d'en avoir une en haut à gauche, puis une encoche au milieu, puis une caméra en haut à droite, et chaque écran est rouvert avec chacune d'elles. Les images ont un nom qui commence par `camera_`, et ne sont comparées à aucune référence. La forme noire qu'on y voit est la zone qu'Android demande aux jeux de laisser libre, un peu plus grande que la caméra.

La gauche et la droite sont celles d'un téléphone tenu droit. En mode paysage, la même caméra se retrouve près d'un pouce, et près de l'autre quand le téléphone est tourné dans l'autre sens. Un jeu en mode paysage qui peut se tourner, avec `Sensor Landscape` comme orientation dans les paramètres du projet, est donc essayé dans les deux sens. Le résumé dit alors `turned the other way`, et le nom de l'image contient `turned`.

Pour lui faire de la place, un jeu demande où est la caméra avec `DisplayServer.get_display_cutouts()`, ou quelle partie de l'écran est libre avec `DisplayServer.get_display_safe_area()`. Ce qui est dans un `ScrollContainer` ne compte pas. Avec `cameras`, dans les [réglages](configuration.md), tu choisis lesquelles essayer.

<a id="3d"></a>

## Jeux en 3D

Ce qui est vérifié en 2D l'est aussi en 3D : textes et boutons, images, travail graphique, fluidité, et le téléphone simulé avec de vrais touchers, y compris sur les objets 3D. En plus, Phone Lab regarde dans le monde : ses objets, ses textes et sa caméra. Les images sur le PC sont faites avec le moteur de rendu que ton projet utilise sur les téléphones.

Il a été essayé sur une petite scène et sur un jeu complet, Truck Town, l'un des exemples officiels de Godot. Dans des copies de ce jeu cassées de 16 façons différentes, il a remarqué les 16, et dans le jeu sain il n'a donné aucune fausse alerte. Ce qu'il faut savoir :

- Il ne sait pas où un objet devrait être : il te dit ce qui a changé par rapport à la référence. Regarde attentivement les premières images.
- Une `GridMap` n'est pas vérifiée comme objet, et un `MultiMeshInstance3D` compte pour un seul objet : ce qui change à l'intérieur ne se remarque que dans l'image.
- Seul un `MeshInstance3D` non transparent et sans squelette peut cacher un texte.
- Dans un jeu où la caméra bouge, un texte du monde coupé par le bord de l'écran peut être normal. Accepte-le une fois avec **Known defects**, ou mets-le dans `ignore()`.
- Un téléphone peine bien plus qu'un PC avec la 3D : compare aussi avec `phone --against`, et essaie un vrai téléphone.

## Ce qui n'est pas vérifié

La vitesse réelle, la chaleur et la batterie d'un téléphone, le son, les vraies publicités et les vrais achats, les services comme Play Games, les caméras et les encoches d'autres formes et d'autres tailles, et si le jeu est beau et amusant. Un téléphone simulé utilise le processeur et la carte graphique du PC, alors continue à essayer ton jeu sur un vrai téléphone aussi.
