# Godot Phone Lab

[English](../../README.md) · [Italiano](../it/README.md) · [Deutsch](../de/README.md) · [Français](../fr/README.md) · [Español](../es/README.md) · **Português** · [हिन्दी](../hi/README.md) · [简体中文](../zh/README.md) · [日本語](../ja/README.md)

Testes automáticos do que os jogadores veem em um jogo Godot, em 2D ou em 3D. O Phone Lab abre por você cada tela do seu jogo, nos formatos de celular mais comuns e em cada idioma, no PC e em um celular Android simulado, e diz o que quebrou. Você aperta um botão no editor, ou executa um comando, e lê um resumo curto.

## Para que serve

Com 10 telas, 9 idiomas e 4 formatos de celular, há 360 telas para olhar depois de cada mudança. O Phone Lab olha por você. Alguns exemplos do que ele encontra:

- O título cabe em inglês, mas em italiano é mais longo e sai da tela.
- Um botão vai parar em cima de outro, só nos celulares pequenos.
- Você mudou o menu e, sem perceber, a loja também mudou: você vê antes e agora, com uma moldura vermelha.
- Um texto nunca foi traduzido para o alemão.
- A nova versão é mais lenta do que a anterior.
- No celular o jogo não abre, ou fica preto quando você volta da tela inicial.

**O que ele não faz**: não diz se o jogo é divertido, não descobre um erro nas regras, como uma pontuação contada errado, a menos que você escreva um teste para isso, e não substitui um celular de verdade para velocidade, bateria, anúncios e compras.

**O que você faz**: confere uma vez a lista das suas telas, depois aperta um botão e lê o resultado. Se você queria uma mudança, aceita-a com outro botão.

## Como funciona, passo a passo

Na primeira vez, para fazer funcionar:

```mermaid
flowchart TD
    copy["Copie a pasta addons/phonelab para o seu projeto"] --> plugin["Ative o plugin em Configurações do Projeto > Plugins"]
    plugin --> check["Aperte <b>Check this computer</b>"]
    check --> missing{"Falta alguma coisa?"}
    missing -- "sim" --> install["Instale o que ele disser, como Python ou Pillow"]
    install --> check
    missing -- "não" --> create["Aperte <b>Create the files</b>: ele encontra as suas telas"]
    create --> list["Confira a lista e acrescente os casos difíceis"]
    list --> test["Aperte <b>Test screens</b>"]
    test --> right{"As imagens estão certas?"}
    right -- "não" --> fix["Corrija o jogo ou a lista"]
    fix --> test
    right -- "sim" --> accept["Aperte <b>All pictures</b> e <b>Graphics work</b>: eles viram a referência"]
```

Depois, a cada mudança no jogo:

```mermaid
flowchart TD
    change["Você muda o jogo e salva"] --> test["Aperte <b>Test screens</b>"]
    test --> opens["Ele abre cada tela, em cada formato de celular e idioma"]
    opens --> compares["Ele verifica textos, botões e objetos 3D, e compara com a referência"]
    compares --> says{"O que diz o resumo?"}
    says -- "<b>THERE ARE PROBLEMS</b>" --> fix["Corrija o jogo"]
    says -- "<b>SOMETHING CHANGED</b>" --> wanted{"Você queria a mudança?"}
    says -- "<b>ALL OK</b>" --> publish{"Você vai publicar agora?"}
    wanted -- "não" --> fix
    wanted -- "sim" --> accept["Aceite: ela vira a nova referência"]
    accept --> publish
    fix --> test
    publish -- "não" --> change
    publish -- "sim" --> phone["Aperte <b>Test on phone</b> e <b>Compare speed</b>"]
    phone --> fine{"Está tudo bem?"}
    fine -- "não" --> fix
    fine -- "sim" --> real["Teste em um celular de verdade e publique"]
```

## O que ele verifica

- **Layout**: textos e botões fora da tela, textos que saem da sua caixa ou estão cortados, sobreposições, caracteres que faltam na fonte, traduções que faltam. Funciona desde a primeira vez, sem nada com que comparar.
- **Imagens**: cada tela é comparada com a sua referência, com uma moldura vermelha em volta do que mudou.
- **Mundo 3D**: objetos que sumiram, são novos ou estão em outro lugar, textos escritos dentro do mundo, uma câmera que falta. [O que é bom saber](checks.md#3d).
- **Trabalho gráfico**: telas que exigem mais da placa de vídeo do que antes, ou que se redesenham à toa.
- **Fluidez**: esta versão contra uma mais antiga, em turnos no mesmo computador, para o processador e para a placa de vídeo.
- **Celular simulado**: instalação de verdade, toques de verdade, botão de início, rotação, textos e botões embaixo da câmera, fechar e abrir de novo, e os seus próprios testes em poucas linhas de Python.

O seu projeto é apenas lido: a cópia de teste para o celular é feita em outro lugar. Os seus jogos salvos não são tocados.

![O painel no editor, com uma imagem que mudou](../images/panel.png)

## Do que você precisa

- Godot 4.8 é a versão com que foi testado. O painel precisa de pelo menos Godot 4.6.
- Python 3.11 ou mais recente, com Pillow: `python -m pip install Pillow`
- Só para o celular: Android Studio com um celular simulado (foi testado com Android 14), e uma predefinição de exportação Android que funcione no seu projeto.

Foi testado no Windows 11. O código para macOS e Linux existe, mas ninguém o testou ainda.

## Usar no seu jogo

1. Copie a pasta `addons/phonelab` para o seu projeto.
2. Ative **Godot Phone Lab** em Projeto > Configurações do Projeto > Plugins. O painel **Phone Lab** aparece na parte de baixo do editor.
3. Aperte **Check this computer**: ele diz o que falta. Depois aperte **Create the files**: ele cria `phonelab.toml` e `tests/phonelab`, com uma primeira lista das suas telas feita lendo o projeto.
4. Confira a lista em `tests/phonelab/scenes.gd`, e acrescente os casos difíceis, que ninguém pode adivinhar: uma partida perdida com uma pontuação altíssima, o nome mais longo, um inventário cheio.

```gdscript
extends "res://addons/phonelab/scenes.gd"


func screens() -> Array:
	return ["menu", "shop", "game_over"]


func prepare(screen: String) -> void:
	match screen:
		"menu":
			pass  # a cena principal, como ela abre
		"shop":
			await open_scene("res://shop.tscn")  # encontrada lendo o projeto
		"game_over":
			game.score = 9999  # um caso difícil, acrescentado à mão
			game.show_page("game_over")
```

5. Salve, e aperte **Test screens**. Olhe as imagens e, se estiverem certas, transforme-as na referência com **All pictures** e **Graphics work**.
6. Adicione `addons/phonelab/*` e `tests/*` aos arquivos a excluir nas suas predefinições de exportação: os jogadores não precisam deles.

Se o seu jogo tem anúncios, leia [isto](configuration.md#ads) antes de apertar **Test on phone**.

## Botões e comandos

Tudo o que o painel faz também pode ser feito em um terminal, na pasta do jogo, por exemplo em uma compilação automática. Todos os comandos começam com `python addons/phonelab/phonelab.py`.

| Botão | Comando | O que faz |
|---|---|---|
| Create the files | `init` | cria os arquivos para um jogo novo, com uma primeira lista das suas telas |
| Check this computer | `doctor` | diz o que falta neste computador |
| Test screens | `screens` | layout, imagens e trabalho gráfico, no PC |
| Test on phone | `phone` | os testes no celular simulado; leva alguns minutos |
| Compare speed | `frames` | esta versão é mais lenta do que uma mais antiga? |
| Accept | `accept pictures work defects` | o que o último teste encontrou vira a referência; uma ou mais das três palavras |

- **Only**, ou `--only menu,shop_*`, escolhe as telas, as animações ou os testes do celular.
- **Against**, ou `--against v1.2`, escolhe a versão mais antiga: algo que o git conhece, ou uma pasta.
- `--strict` também conta como falha uma diferença em relação à referência.
- `--skip-build` usa de novo a última cópia de teste, e `--leave-on` não desliga o celular simulado. Os dois são para `phone`.

No painel, um clique duplo no nome de uma imagem a abre em tamanho real.

O resumo também é salvo em `.phonelab/<command>/summary.txt`:

```
THERE ARE PROBLEMS - Star Catch, screens, 25 checks in 0.2 minutes, 2026-12-26 20:05

NEW LAYOUT DEFECTS: 1
  text outside the screen: Prendi tutte le stelle che cadono  (screen menu; language it; 1080x2400)
```

O programa termina com 0 se está tudo bem ou se algo apenas mudou, com 1 se há erros ou defeitos novos, com 2 se não conseguiu funcionar.

## Testar com o exemplo

Este repositório é ele mesmo um pequeno jogo Godot, Star Catch, com os seus testes e com o plugin já ativado. Baixe, abra no Godot e aperte **Test screens**, ou use um terminal:

```
git clone https://github.com/davidegrazioso/godot-phone-lab
cd godot-phone-lab
python addons/phonelab/phonelab.py doctor
python addons/phonelab/phonelab.py screens
```

Se o terminal não encontrar o Godot, coloque o caminho dele na variável `GODOT`.

## Documentação

- [A lista de telas](scenes.md)
- [O que é verificado, e o que não é](checks.md)
- [Testes no celular simulado](phone-tests.md)
- [Configurações](configuration.md)
- [Quando algo não funciona](troubleshooting.md)

## Ele encontra mesmo os defeitos?

`python selftest.py` quebra de propósito cópias do exemplo e de uma pequena cena 3D, de 23 maneiras diferentes, e verifica que cada defeito é apontado e que os jogos saudáveis não dão alarmes falsos. Ele também aperta os botões do painel, testa a primeira lista de telas em um jogo com várias cenas, e verifica que esta documentação diz as mesmas coisas em todos os idiomas. Execute-o depois de mudar o Phone Lab.

## Licença

[MIT](../../LICENSE). O emulador do Android é do Google e não está incluído.
