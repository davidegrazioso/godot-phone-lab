# Tests sur le téléphone simulé

[English](../phone-tests.md) · [Italiano](../it/phone-tests.md) · [Deutsch](../de/phone-tests.md) · **Français** · [Español](../es/phone-tests.md) · [Português](../pt/phone-tests.md) · [हिन्दी](../hi/phone-tests.md) · [简体中文](../zh/phone-tests.md) · [日本語](../ja/phone-tests.md)

Écris tes tests dans `tests/phonelab/phone_tests.py`. Chaque fonction dont le nom commence par `test_` est un test et reçoit le `phone`.

```python
def test_play(phone):
    phone.show('menu')                     # directement à un écran de scenes.gd
    phone.tap('PlayButton')                # un vrai toucher, au milieu du bouton
    phone.wait_for('the round starts', lambda game: game['page'] == 'game')
    phone.picture('round')                 # gardée dans les résultats
    phone.check('the score starts at zero', phone.game()['score'] == 0)
```

`game` est ce que renvoie `state()` dans la [liste des écrans](scenes.md) :

```gdscript
func state() -> Dictionary:
	return {"page": game.current_page(), "score": game.score}
```

Pour ne lancer que certains tests, écris `play,language` dans **Only**, ou utilise `phone --only play,language`. `--skip-build` réutilise la dernière copie de test, ce qui fait gagner du temps pendant que tu écris un test. Si tu as changé le jeu, ou `scenes.gd`, construis-la de nouveau.

## Ce que le téléphone sait faire

| Fonction | Ce qu'elle fait |
|---|---|
| `show(screen, language=None)` | va directement à un écran de `scenes.gd` |
| `tap(name)` | touche un bouton, un texte ou un objet du monde 3D, par nom de nœud, chemin ou texte écrit ; `*` remplace n'importe quoi, comme dans `'Star*'` |
| `hold(name, seconds=1)` | garde un doigt sur un bouton, un texte ou un objet 3D : pour marcher, tourner, charger un coup |
| `tap_at(x, y)`, `swipe(x1, y1, x2, y2, seconds)` | touche un point, ou fait glisser un doigt ; en pixels de l'écran |
| `find(name)` | le bouton, texte ou objet 3D visible : `x`, `y` (son milieu), `width`, `height`, `text`, `disabled` ; ou `None` |
| `game()` | ce que renvoie `state()` |
| `screen()` | tout : taille, boutons et textes visibles, et `game` |
| `wait_for(what, ready, seconds=20)` | attend que `ready(game)` soit vrai et renvoie l'état ; si cela n'arrive pas, le test s'arrête |
| `check(what, ok, extra='')` | note une erreur si `ok` est faux, et continue |
| `need(what, ok, extra='')` | la même chose, mais le test s'arrête |
| `picture(name)` | prend une image, vérifie qu'elle n'est pas noire et la renvoie comme image Pillow |
| `home()`, `back_to_game()`, `back_button()` | le bouton d'accueil, le retour au jeu et le bouton Retour |
| `rotate(turns)` | 0 est debout, 1 est un quart de tour |
| `close()`, `open()`, `reopen()` | ferme et ouvre complètement le jeu : un bon moyen de tester les sauvegardes |
| `clear_data()` | efface ce que le jeu a sauvegardé, et le ferme ; appelle ensuite `open()` |
| `frame_times(seconds)` | intervalles entre les images, et images par seconde |

## À savoir

- Un toucher met environ un dixième de seconde à arriver. Pour quelque chose qui bouge, vise là où il sera : voir `test_play` dans l'exemple.
- Le téléphone simulé est lent et irrégulier. Attends un état avec `wait_for` au lieu d'utiliser `time.sleep`.
- Les tests se suivent dans l'ordre où ils sont écrits, et le jeu n'est pas relancé entre l'un et l'autre. Commence chaque test par `show()`, ou par `clear_data()` et `open()`.
- Tant qu'il est allumé, le téléphone simulé écrit 1 ou 2 Go de fichiers temporaires. Phone Lab les supprime quand il éteint le téléphone et après **Stop** ; si un essai a été interrompu autrement, avant le suivant. Il ne touche pas aux fichiers des autres émulateurs.

## Comment les touchers savent où aller

La copie de test de ton jeu a un autoload de plus, `addons/phonelab/agent.gd`. Quand on le lui demande, il écrit la position des boutons, des textes et des objets 3D dans un fichier privé du jeu, et Phone Lab le lit avec `adb`. Les touchers ne sont pas simulés dans le jeu : ils viennent d'Android, donc ils suivent le même chemin qu'un doigt.

L'assistant est ajouté à une copie du projet, dans `.phonelab/copies`. Ton projet n'est pas modifié, et l'assistant se retire tout seul s'il se retrouve un jour dans une version à publier.
