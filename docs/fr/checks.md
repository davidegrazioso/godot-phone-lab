# Ce qui est vérifié

[English](../checks.md) · [Italiano](../it/checks.md) · [Deutsch](../de/checks.md) · **Français** · [Español](../es/checks.md) · [Português](../pt/checks.md) · [हिन्दी](../hi/checks.md) · [简体中文](../zh/checks.md) · [日本語](../ja/checks.md)

## Sur le PC : `screens`

Chaque écran, dans chaque format et chaque langue, est ouvert deux fois : sans fenêtre pour la mise en page, et avec une petite fenêtre pour les images. Le jeu tourne dans un viewport aussi grand que le téléphone, avec les réglages d'étirement de ton projet, donc la taille de ton moniteur n'a pas d'importance.

### Mise en page

Elle se base sur la position des nœuds, pas sur l'image : elle n'a donc pas besoin de référence et marche dès la première fois. Le résumé est en anglais :

| Dans le résumé | Signification |
|---|---|
| `text outside the screen`, `button outside the screen` | texte ou bouton hors de l'écran, même en partie ; ce qui est dans un `ScrollContainer`, ou dans un nœud qui rogne son contenu, ne compte pas |
| `text leaves its box` | le texte dépasse du `Panel`, `PanelContainer`, `ColorRect` ou `NinePatchRect` sur lequel il se trouve |
| `text is cut` | un `Label`, un `RichTextLabel` ou un bouton qui raccourcit son texte pour le faire tenir |
| `texts overlap`, `buttons overlap`, `text and button overlap` | textes et boutons qui se superposent ; ce qu'un cadre opaque recouvre ne compte pas |
| `characters missing from the font` | la police afficherait un carré vide, ou emprunterait le caractère au système, qui change d'un téléphone à l'autre |
| `missing translation` | une clé que les autres langues ont et pas celle-ci |

Un défaut qui doit rester pour l'instant va dans les défauts connus avec **Known defects**, ou `accept defects` : à partir de là, seuls les nouveaux sont signalés. Un défaut voulu va dans `ignore()`, dans la [liste des écrans](scenes.md).

### Images

Chaque image est comparée à celle de `tests/phonelab/reference/desktop`. Si elle a changé, les résultats contiennent un fichier dont le nom commence par `CHANGED_` : avant à gauche, maintenant à droite, avec un cadre rouge autour de la différence.

![Une image qui a changé : avant à gauche, maintenant à droite](../images/changed.png)

Un changement n'est pas un échec : c'est bien si tu le voulais. **All pictures**, ou `accept pictures`, en fait la nouvelle référence. Avec `--strict` il compte comme un échec, ce qui est utile dans une compilation automatique.

### Travail graphique

C'est le nombre d'appels de dessin et de formes envoyés à la carte graphique, et de nœuds qui se redessinent à chaque image, pour un écran immobile. Contrairement aux images par seconde, ces nombres ne dépendent pas du PC. Une hausse de plus d'un quart est signalée. Le troisième nombre aide à trouver un label mis à jour sans arrêt alors qu'il ne change pas.

## Sur le PC : `frames`

Cette version est-elle plus lente qu'une plus ancienne ? Les deux jouent les mêmes animations à tour de rôle sur le même PC, sans fenêtre. Le nombre est le temps dont le processeur a besoin pour chaque image, et pour chaque image c'est le passage le plus rapide qui compte, pour que les autres programmes ne gênent pas. Il y a 3 passages, et jusqu'à 6 si quelque chose semble plus lent. Deux choses sont signalées :

- `SLOWER FRAMES` : l'image habituelle prend au moins 20 % de temps en plus, et au moins 0,3 ms de plus.
- `A NEW STUTTER` : la pire image prend au moins 40 % de temps en plus, et au moins 2 ms de plus.

La carte graphique n'est pas mesurée. Le nombre d'une seule version ne veut rien dire : seule la comparaison compte.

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

## Jeux en 3D

Les images, le travail graphique, la fluidité et le téléphone simulé fonctionnent comme en 2D. Les vérifications de mise en page ne regardent que les textes et les boutons : un objet du monde 3D mal placé ne se remarque que parce que l'image a changé. `frames` ne mesure pas la carte graphique, qui a souvent le plus de travail en 3D : compare aussi la fluidité avec `phone --against`, et essaie un vrai téléphone. Les images sur le PC sont faites avec le moteur de rendu que ton projet utilise sur les téléphones.

## Ce qui n'est pas vérifié

La vitesse réelle, la chaleur et la batterie d'un téléphone, le son, les vraies publicités et les vrais achats, les services comme Play Games, les encoches et les caméras dans l'écran, et si le jeu est beau et amusant. Un téléphone simulé utilise le processeur et la carte graphique du PC, alors continue à essayer ton jeu sur un vrai téléphone aussi.
