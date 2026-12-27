# Testes no celular simulado

[English](../phone-tests.md) · [Italiano](../it/phone-tests.md) · [Deutsch](../de/phone-tests.md) · [Français](../fr/phone-tests.md) · [Español](../es/phone-tests.md) · **Português** · [हिन्दी](../hi/phone-tests.md) · [简体中文](../zh/phone-tests.md) · [日本語](../ja/phone-tests.md)

Escreva os seus testes em `tests/phonelab/phone_tests.py`. Cada função cujo nome começa com `test_` é um teste e recebe o `phone`.

```python
def test_play(phone):
    phone.show('menu')                     # direto para uma tela de scenes.gd
    phone.tap('PlayButton')                # um toque de verdade, no meio do botão
    phone.wait_for('the round starts', lambda game: game['page'] == 'game')
    phone.picture('round')                 # guardada nos resultados
    phone.check('the score starts at zero', phone.game()['score'] == 0)
```

`game` é o que `state()` retorna na [lista de telas](scenes.md):

```gdscript
func state() -> Dictionary:
	return {"page": game.current_page(), "score": game.score}
```

Para executar só alguns testes, escreva `play,language` em **Only**, ou use `phone --only play,language`. `--skip-build` usa de novo a última cópia de teste, o que economiza tempo enquanto você escreve um teste. Se você mudou o jogo, ou `scenes.gd`, construa-a de novo.

## O que o celular sabe fazer

| Função | O que faz |
|---|---|
| `show(screen, language=None)` | vai direto para uma tela de `scenes.gd` |
| `tap(name)` | toca um botão, um texto ou um objeto do mundo 3D, pelo nome do nó, caminho ou texto escrito; `*` vale por qualquer coisa, como em `'Star*'` |
| `hold(name, seconds=1)` | mantém um dedo em um botão, um texto ou um objeto 3D: para andar, virar, carregar um golpe |
| `tap_at(x, y)`, `swipe(x1, y1, x2, y2, seconds)` | toca um ponto, ou arrasta um dedo; em pixels da tela |
| `find(name)` | o botão, texto ou objeto 3D visível: `x`, `y` (o seu centro), `width`, `height`, `text`, `disabled`; ou `None` |
| `game()` | o que `state()` retorna |
| `screen()` | tudo: tamanho, botões e textos visíveis, e `game` |
| `wait_for(what, ready, seconds=20)` | espera até `ready(game)` ser verdadeiro e retorna o estado; se não acontecer, o teste termina |
| `check(what, ok, extra='')` | anota um erro se `ok` for falso, e continua |
| `need(what, ok, extra='')` | o mesmo, mas o teste termina |
| `picture(name)` | captura uma imagem, verifica que ela não está preta e a retorna como imagem do Pillow |
| `home()`, `back_to_game()`, `back_button()` | o botão de início, a volta ao jogo e o botão Voltar |
| `rotate(turns)` | 0 é em pé, 1 é um quarto de volta |
| `close()`, `open()`, `reopen()` | fecha e abre o jogo por completo: uma boa maneira de testar os jogos salvos |
| `clear_data()` | apaga o que o jogo salvou, e o fecha; depois chame `open()` |
| `frame_times(seconds)` | intervalos entre os quadros, e quadros por segundo |

## Bom saber

- Um toque leva cerca de um décimo de segundo para chegar. Se algo se move, mire onde ele vai estar: veja `test_play` no exemplo.
- O celular simulado é lento e irregular. Espere por um estado com `wait_for` em vez de usar `time.sleep`.
- Os testes são executados na ordem em que estão escritos, e o jogo não é reiniciado entre um e outro. Comece cada teste com `show()`, ou com `clear_data()` e `open()`.
- Enquanto está ligado, o celular simulado grava 1 ou 2 GB de arquivos temporários. O Phone Lab os apaga quando desliga o celular e depois de **Stop**; se uma execução foi interrompida de outra forma, antes da seguinte. Ele não mexe nos arquivos de outros emuladores.

## Como os toques sabem para onde ir

A cópia de teste do seu jogo tem um autoload a mais, `addons/phonelab/agent.gd`. Quando pedem, ele escreve a posição de botões, textos e objetos 3D em um arquivo privado do jogo, e o Phone Lab o lê com `adb`. Os toques não são simulados dentro do jogo: eles vêm do Android, então passam pelo mesmo caminho que um dedo.

O ajudante é adicionado a uma cópia do projeto, em `.phonelab/copies`. O seu projeto não é alterado, e o ajudante se remove sozinho se um dia for parar em uma versão para publicar.
