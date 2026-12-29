# O que é verificado

[English](../checks.md) · [Italiano](../it/checks.md) · [Deutsch](../de/checks.md) · [Français](../fr/checks.md) · [Español](../es/checks.md) · **Português** · [हिन्दी](../hi/checks.md) · [简体中文](../zh/checks.md) · [日本語](../ja/checks.md)

## No PC: `screens`

Cada tela, em cada formato e idioma, é aberta duas vezes: sem janela para o layout, e com uma janela pequena para as imagens. O jogo roda dentro de um viewport do tamanho do celular, com as configurações de esticamento do seu projeto, então o tamanho do seu monitor não importa.

### Layout

Ele vem da posição dos nós, não da imagem, então não precisa de referência e funciona desde a primeira vez. O resumo é em inglês:

| No resumo | Significado |
|---|---|
| `text outside the screen`, `button outside the screen` | texto ou botão fora da tela, mesmo que em parte; o que está em um `ScrollContainer`, ou em um nó que recorta o seu conteúdo, não conta. Os botões para os dedos, `TouchScreenButton`, estão incluídos |
| `text leaves its box` | o texto passa para fora do `Panel`, `PanelContainer`, `ColorRect` ou `NinePatchRect` em que está |
| `text is cut` | um `Label`, `RichTextLabel` ou botão que encurta o texto para fazê-lo caber |
| `texts overlap`, `buttons overlap`, `text and button overlap` | textos e botões que se sobrepõem; o que uma caixa opaca cobre não conta |
| `characters missing from the font` | a fonte mostraria um quadradinho vazio, ou pegaria o caractere do sistema, que muda de celular para celular |
| `missing translation` | uma chave que os outros idiomas têm e este não |
| `text partly hidden by an object` | só para textos escritos dentro de um mundo 3D, com `Label3D` |
| `3D world without a camera` | há objetos 3D, mas nenhuma câmera que os mostre |
| `text under the camera`, `button under the camera` | só no celular simulado: uma câmera na tela cobre parte de um texto, ou mais de um décimo de um botão |

Um defeito que por enquanto precisa ficar vai para os conhecidos com **Known defects**, ou `accept defects`: a partir daí só os novos são apontados. Um defeito que está ali de propósito vai em `ignore()`, na [lista de telas](scenes.md).

### Imagens

Cada imagem é comparada com a que está em `tests/phonelab/reference/desktop`. Se mudou, os resultados contêm um arquivo cujo nome começa com `CHANGED_`: antes à esquerda, agora à direita, com uma moldura vermelha em volta da diferença.

![Uma imagem que mudou: antes à esquerda, agora à direita](../images/changed.png)

Uma mudança não é uma falha: está tudo bem se você a queria. **All pictures**, ou `accept pictures`, faz dela a nova referência. Com `--strict` ela conta como falha, o que é útil em uma compilação automática.

### Objetos do mundo 3D

O lugar de cada objeto 3D na tela é comparado com o que ele tinha, no primeiro formato e no primeiro idioma. O resumo diz `3D object gone` (sumiu), `new 3D object` (novo) ou `3D object moved` (mudou de lugar) quando ele se moveu mais de 1% da tela, com o nome do objeto. Se quase tudo se moveu, ele diz isso em uma linha só: provavelmente a câmera está em outro lugar.

Também são mudanças, e não erros: **All pictures** aceita tudo junto com as imagens. As partículas ficam de fora, porque nunca estão duas vezes no mesmo lugar.

### Trabalho gráfico

É o número de chamadas de desenho e de formas enviadas à placa de vídeo, incluindo as sombras, e de nós que se redesenham a cada quadro, para uma tela parada. Ao contrário dos quadros por segundo, esses números não dependem do PC. Um aumento de mais de um quarto é apontado. O terceiro número ajuda a encontrar um rótulo que é atualizado o tempo todo sem mudar.

## No PC: `frames`

Esta versão é mais lenta do que uma mais antiga? As duas executam as mesmas animações em turnos no mesmo PC. O Phone Lab mede o tempo que cada quadro exige do processador, sem janela, e depois da placa de vídeo, com uma janela pequena. Para cada quadro vale o turno mais rápido, para que os outros programas não atrapalhem. São 3 turnos, e até 6 se algo parecer mais lento. Duas coisas são apontadas:

- `SLOWER FRAMES`: o quadro normal leva pelo menos 20% a mais, e pelo menos 0,3 ms a mais de processador ou 0,1 ms a mais de placa de vídeo.
- `A NEW STUTTER`: o pior quadro leva pelo menos 40% a mais, e pelo menos 2 ms a mais de processador ou 1 ms a mais de placa de vídeo.

A placa de vídeo de um PC é muito mais rápida do que a de um celular, então uma diferença pequena aqui pode ser grande lá. O número de uma versão sozinha não significa nada: só a comparação importa.

A versão mais antiga é uma tag, um branch ou um commit do git, ou uma pasta (o caminho começa na pasta do jogo). Ela recebe o `addons/phonelab` e a lista de telas de hoje, então uma animação que usa algo que a versão mais antiga não tinha não pode ser comparada.

## No celular simulado: `phone`

| Teste | O que faz |
|---|---|
| `launch` | sem dados salvos, o jogo abre e mostra alguma coisa |
| `screens` | cada tela em cada formato: as mesmas verificações de layout, feitas pelo jogo no celular, e imagens comparadas com `reference/phone` |
| `resume` | botão de início e volta: o jogo está em primeiro plano, responde e não está preto |
| `idle` | quantas vezes por segundo a primeira tela é desenhada enquanto ninguém a toca, com um limite se você definir `max_idle_fps` |
| os seus | veja [Testes no celular simulado](phone-tests.md) |
| `smoothness` | só com `--against`: os intervalos entre os quadros, contados pelo Android, comparados com a versão mais antiga |

Depois de cada teste, o registro do celular é examinado em busca de erros de script, fechamentos inesperados e travamentos.

<a id="cameras"></a>

### Câmeras na tela

Muitos celulares têm uma câmera dentro da tela, ou um recorte. No fim de `screens`, no primeiro formato, o Android finge ter uma no canto superior esquerdo, depois um recorte no meio, depois uma câmera no canto superior direito, e cada tela é aberta de novo com cada uma delas. As imagens têm um nome que começa com `camera_`, e não são comparadas com nenhuma referência. A forma preta que aparece nelas é a área que o Android pede aos jogos para deixar livre, um pouco maior do que a câmera.

Esquerda e direita são as de um celular em pé. Na horizontal, a mesma câmera fica perto de um polegar, e perto do outro quando o celular é virado para o outro lado. Por isso, um jogo na horizontal que pode virar, com `Sensor Landscape` como orientação nas configurações do projeto, é testado nos dois sentidos. O resumo diz então `turned the other way`, e o nome da imagem contém `turned`.

Para abrir espaço, um jogo pergunta onde está a câmera com `DisplayServer.get_display_cutouts()`, ou que parte da tela está livre com `DisplayServer.get_display_safe_area()`. O que está dentro de um `ScrollContainer` não conta. Com `cameras`, nas [configurações](configuration.md), você escolhe quais testar.

<a id="3d"></a>

## Jogos em 3D

O que é verificado em 2D também é verificado em 3D: textos e botões, imagens, trabalho gráfico, fluidez, e o celular simulado com toques de verdade, inclusive em objetos 3D. Além disso, o Phone Lab olha para dentro do mundo: os objetos, os textos e a câmera. As imagens no PC são feitas com o renderizador que o seu projeto usa nos celulares.

Foi testado com uma cena pequena e com um jogo completo, Truck Town, um dos exemplos oficiais do Godot. Em cópias desse jogo quebradas de 16 maneiras diferentes ele percebeu as 16, e no jogo saudável não deu alarmes falsos. O que é bom saber:

- Ele não sabe onde um objeto deveria estar: ele diz o que mudou em relação à referência. Olhe com atenção as primeiras imagens.
- Um `GridMap` não é verificado como objeto, e um `MultiMeshInstance3D` conta como um só objeto: o que muda dentro deles só é notado na imagem.
- Só um `MeshInstance3D` que não é transparente e não tem esqueleto pode esconder um texto.
- Em um jogo em que a câmera se move, um texto do mundo cortado pela borda da tela pode ser normal. Aceite-o uma vez com **Known defects**, ou coloque-o em `ignore()`.
- Um celular sofre muito mais com o 3D do que um PC: compare também com `phone --against`, e teste em um celular de verdade.

## O que não é verificado

A velocidade real, o calor e a bateria de um celular, o som, anúncios e compras de verdade, serviços como o Play Games, câmeras e recortes de outras formas e tamanhos, e se o jogo é bonito e divertido. Um celular simulado usa o processador e a placa de vídeo do PC, então continue testando o seu jogo em um celular de verdade também.
