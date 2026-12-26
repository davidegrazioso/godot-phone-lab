# La liste des écrans

[English](../scenes.md) · [Italiano](../it/scenes.md) · [Deutsch](../de/scenes.md) · **Français** · [Español](../es/scenes.md) · [Português](../pt/scenes.md) · [हिन्दी](../hi/scenes.md) · [简体中文](../zh/scenes.md) · [日本語](../ja/scenes.md)

Le fichier `tests/phonelab/scenes.gd` dit à Phone Lab quels écrans et quelles animations a ton jeu, et comment arriver à chacun. Le même fichier sert sur le PC et sur le téléphone simulé.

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

`game` est la scène principale en cours. Elle est relancée avant chaque écran, il ne reste donc rien du précédent. `tree` est le `SceneTree` : les autoloads sont dans `tree.root.get_node("Name")`.

## La première liste

**Create the files**, ou `init`, écrit la première liste en lisant le projet, sans le lancer. Elle contient :

- la scène principale ;
- les scènes qui remplissent l'écran, et celles que ton jeu ouvre avec `change_scene_to_file()` ;
- les pages cachées à l'intérieur, comme une boutique qui apparaît quand on appuie sur un bouton.

C'est une supposition : enlève ce qui n'est pas un écran. Une page ouverte ainsi peut montrer des textes pas encore remplis, parce que le jeu ne l'a pas préparée. Les cas difficiles ne se devinent pas : ajoute-les à la main. Les langues viennent des traductions du projet.

Pour un jeu en 3D, il nomme aussi les lieux qui ne sont pas dans la liste, parce que le jeu doit souvent préparer quelque chose avant de les ouvrir. La façon d'y arriver est expliquée plus bas.

Quatre fonctions aident dans `prepare()` :

| Fonction | Ce qu'elle fait |
|---|---|
| `open_scene(path)` | ouvre une autre scène à la place de la principale ; écris `await` devant. Les jeux qui utilisent `change_scene_to_file()` en ont besoin |
| `open_page(page, in_its_way)` | montre une page cachée, et cache les pages qui la gênent ; ce sont des chemins de nœuds, à partir de la racine de la scène |
| `wait_for_node(name)` | attend que le jeu ajoute un nœud de ce nom, par exemple un niveau, et le renvoie ; écris `await` devant |
| `play_then_stop(seconds)` | laisse le jeu continuer quelques secondes, comptées depuis son ouverture ou depuis le nœud de `wait_for_node()`, puis l'arrête là ; écris `await` devant |

### Un jeu en 3D

Si un niveau s'ouvre quand le joueur appuie sur un bouton, appuie dessus aussi, et attends le niveau :

```gdscript
func prepare(screen: String) -> void:
	match screen:
		"town_at_night":
			game.get_node("%Night").button_pressed = true
			game.get_node("%Van").pressed.emit()  # comme le joueur
			await wait_for_node("Town")
			await play_then_stop(1.5)  # la camionnette tombe sur la route, puis tout s'arrête
```

Dans un jeu où des choses bougent toutes seules, termine par `play_then_stop(seconds)`. Le jeu continue pendant ce temps puis s'arrête, toujours au même pas de sa physique. Sans cela, deux images prises sur le téléphone ne sont jamais identiques.

## Ce que tu peux définir

| Fonction | À quoi elle sert | Si tu ne l'écris pas |
|---|---|---|
| `screens()` | noms des écrans (lettres, chiffres, `_` et `-`) | aucun écran |
| `prepare(screen)` | met le jeu sur cet écran ; elle peut utiliser `await` | rien |
| `settle_frames(screen)` | images à attendre après `prepare()` ; 60 font une seconde | 10 |
| `animations()` | noms des animations dont on mesure la fluidité | aucune animation |
| `play(animation)` | en lance une | rien |
| `animation_frames(animation)` | combien de temps la mesurer, en images | 120 |
| `main_scene()` | la scène à lancer | la scène principale du projet |
| `set_language(language)` | change de langue | `TranslationServer.set_locale()` |
| `extra_texts()` | textes que ton jeu dessine lui-même, voir plus bas | aucun |
| `ignore(screen, kind, what)` | renvoie `true` pour un défaut voulu | `false` |
| `state()` | ce que les [tests du téléphone](phone-tests.md) peuvent lire du jeu | vide |

## Conseils

- **Montre les cas difficiles** : le nom le plus long, le nombre le plus grand, l'inventaire plein. Un écran vide cache les défauts.
- **Rien d'aléatoire.** Deux tests doivent donner la même image. Utilise des graines fixes, et arrête ce qui bouge avec `game.set_process(false)` quand cela n'a pas d'importance. Le temps avance toujours d'un soixantième de seconde par image, donc les tweens et `AnimationPlayer` sont déjà reproductibles. `Time.get_ticks_msec()` et la date ne le sont pas.
- **Les conteneurs ont besoin d'une image.** Si tu places des choses à la main avec la taille d'un conteneur caché jusque-là, attends-la d'abord avec `await tree.process_frame`. Le jeu d'exemple le fait dans son écran `game`.
- **Les parties sauvegardées** sont toujours vides quand un test démarre sur le PC. Règle ce qu'il te faut dans `prepare()`.

## Textes dessinés à la main

Les vérifications de mise en page lisent la position des `Label`, des `RichTextLabel` et des boutons. Un texte dessiné dans `_draw()` avec `draw_string()` leur est invisible, sauf si tu l'indiques :

```gdscript
func extra_texts() -> Array:
	return [{"text": "Combo x3", "rect": Rect2(40, 200, 180, 40)}]
```

Le rectangle est en coordonnées du viewport.
