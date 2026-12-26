# A lista de telas

[English](../scenes.md) · [Italiano](../it/scenes.md) · [Deutsch](../de/scenes.md) · [Français](../fr/scenes.md) · [Español](../es/scenes.md) · **Português** · [हिन्दी](../hi/scenes.md) · [简体中文](../zh/scenes.md) · [日本語](../ja/scenes.md)

O arquivo `tests/phonelab/scenes.gd` diz ao Phone Lab quais telas e animações o seu jogo tem, e como chegar a cada uma delas. O mesmo arquivo é usado no PC e no celular simulado.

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

`game` é a cena principal em execução. Ela é iniciada de novo antes de cada tela, então não sobra nada da anterior. `tree` é o `SceneTree`: os autoloads estão em `tree.root.get_node("Name")`.

## A primeira lista

**Create the files**, ou `init`, escreve a primeira lista lendo o projeto, sem executá-lo. Ela contém:

- a cena principal;
- as cenas que preenchem a tela, e as que o seu jogo abre com `change_scene_to_file()`;
- as páginas escondidas dentro delas, como uma loja que aparece quando se aperta um botão.

É um palpite: tire o que não é uma tela. Uma página aberta assim pode mostrar textos ainda não preenchidos, porque o jogo não a preparou. Os casos difíceis não podem ser adivinhados: acrescente-os à mão. Os idiomas vêm das traduções do projeto.

Em um jogo em 3D ele também cita os lugares que não estão na lista, porque muitas vezes o jogo precisa preparar algo antes de abri-los. Mais abaixo está explicado como chegar lá.

Quatro funções ajudam em `prepare()`:

| Função | O que faz |
|---|---|
| `open_scene(path)` | abre outra cena no lugar da principal; escreva `await` antes. Os jogos que usam `change_scene_to_file()` precisam dela |
| `open_page(page, in_its_way)` | mostra uma página escondida, e esconde as páginas que a cobrem; são caminhos de nós, a partir da raiz da cena |
| `wait_for_node(name)` | espera até o jogo adicionar um nó com esse nome, por exemplo uma fase, e o devolve; escreva `await` antes |
| `play_then_stop(seconds)` | deixa o jogo continuar por alguns segundos, contados desde que abriu ou desde o nó de `wait_for_node()`, e depois o para ali; escreva `await` antes |

### Um jogo em 3D

Se uma fase abre quando o jogador aperta um botão, aperte-o também, e espere a fase:

```gdscript
func prepare(screen: String) -> void:
	match screen:
		"town_at_night":
			game.get_node("%Night").button_pressed = true
			game.get_node("%Van").pressed.emit()  # como faz o jogador
			await wait_for_node("Town")
			await play_then_stop(1.5)  # a van cai na estrada, depois tudo para
```

Em um jogo em que as coisas se movem sozinhas, termine com `play_then_stop(seconds)`. O jogo continua por esse tempo e depois para, sempre no mesmo passo da sua física. Sem isso, duas imagens feitas no celular nunca são iguais.

## O que você pode definir

| Função | Para que serve | Se você não a escrever |
|---|---|---|
| `screens()` | nomes das telas (letras, algarismos, `_` e `-`) | nenhuma tela |
| `prepare(screen)` | leva o jogo àquela tela; pode usar `await` | nada |
| `settle_frames(screen)` | quadros a esperar depois de `prepare()`; 60 são um segundo | 10 |
| `animations()` | nomes das animações cuja fluidez é medida | nenhuma animação |
| `play(animation)` | inicia uma delas | nada |
| `animation_frames(animation)` | por quanto tempo medi-la, em quadros | 120 |
| `main_scene()` | a cena a iniciar | a cena principal do projeto |
| `set_language(language)` | muda o idioma | `TranslationServer.set_locale()` |
| `extra_texts()` | textos que o seu jogo desenha sozinho, veja abaixo | nenhum |
| `ignore(screen, kind, what)` | retorna `true` para um defeito que está ali de propósito | `false` |
| `state()` | o que os [testes do celular](phone-tests.md) podem ler do jogo | vazio |

## Conselhos

- **Mostre os casos difíceis**: o nome mais longo, o número mais alto, o inventário cheio. Uma tela vazia esconde defeitos.
- **Nada aleatório.** Dois testes devem dar a mesma imagem. Use sementes fixas, e pare o que se move com `game.set_process(false)` quando não importa. O tempo avança sempre um sessenta avos de segundo por quadro, então tweens e `AnimationPlayer` já são repetíveis. `Time.get_ticks_msec()` e a data não são.
- **Contêineres precisam de um quadro.** Se você posiciona algo à mão usando o tamanho de um contêiner que até agora estava escondido, espere antes por ele com `await tree.process_frame`. O jogo de exemplo faz isso na sua tela `game`.
- **Os jogos salvos** estão sempre vazios quando um teste começa no PC. Defina o que você precisa em `prepare()`.

## Textos desenhados à mão

As verificações de layout leem a posição de `Label`, `RichTextLabel` e botões. Um texto desenhado em `_draw()` com `draw_string()` é invisível para elas, a menos que você o liste:

```gdscript
func extra_texts() -> Array:
	return [{"text": "Combo x3", "rect": Rect2(40, 200, 180, 40)}]
```

O retângulo está em coordenadas do viewport.
