# O que é verificado

[English](../checks.md) · [Italiano](../it/checks.md) · [Deutsch](../de/checks.md) · [Français](../fr/checks.md) · [Español](../es/checks.md) · **Português** · [हिन्दी](../hi/checks.md) · [简体中文](../zh/checks.md) · [日本語](../ja/checks.md)

## No PC: `screens`

Cada tela, em cada formato e idioma, é aberta duas vezes: sem janela para o layout, e com uma janela pequena para as imagens. O jogo roda dentro de um viewport do tamanho do celular, com as configurações de esticamento do seu projeto, então o tamanho do seu monitor não importa.

### Layout

Ele vem da posição dos nós, não da imagem, então não precisa de referência e funciona desde a primeira vez. O resumo é em inglês:

| No resumo | Significado |
|---|---|
| `text outside the screen`, `button outside the screen` | texto ou botão fora da tela, mesmo que em parte; o que está em um `ScrollContainer`, ou em um nó que recorta o seu conteúdo, não conta |
| `text leaves its box` | o texto passa para fora do `Panel`, `PanelContainer`, `ColorRect` ou `NinePatchRect` em que está |
| `text is cut` | um `Label`, `RichTextLabel` ou botão que encurta o texto para fazê-lo caber |
| `texts overlap`, `buttons overlap`, `text and button overlap` | textos e botões que se sobrepõem; o que uma caixa opaca cobre não conta |
| `characters missing from the font` | a fonte mostraria um quadradinho vazio, ou pegaria o caractere do sistema, que muda de celular para celular |
| `missing translation` | uma chave que os outros idiomas têm e este não |

Um defeito que por enquanto precisa ficar vai para os conhecidos com **Known defects**, ou `accept defects`: a partir daí só os novos são apontados. Um defeito que está ali de propósito vai em `ignore()`, na [lista de telas](scenes.md).

### Imagens

Cada imagem é comparada com a que está em `tests/phonelab/reference/desktop`. Se mudou, os resultados contêm um arquivo cujo nome começa com `CHANGED_`: antes à esquerda, agora à direita, com uma moldura vermelha em volta da diferença.

![Uma imagem que mudou: antes à esquerda, agora à direita](../images/changed.png)

Uma mudança não é uma falha: está tudo bem se você a queria. **All pictures**, ou `accept pictures`, faz dela a nova referência. Com `--strict` ela conta como falha, o que é útil em uma compilação automática.

### Trabalho gráfico

É o número de chamadas de desenho e de formas enviadas à placa de vídeo, e de nós que se redesenham a cada quadro, para uma tela parada. Ao contrário dos quadros por segundo, esses números não dependem do PC. Um aumento de mais de um quarto é apontado. O terceiro número ajuda a encontrar um rótulo que é atualizado o tempo todo sem mudar.

## No PC: `frames`

Esta versão é mais lenta do que uma mais antiga? As duas executam as mesmas animações em turnos no mesmo PC, sem janela. O número é o tempo de que o processador precisa para cada quadro, e para cada quadro vale o turno mais rápido, para que os outros programas não atrapalhem. São 3 turnos, e até 6 se algo parecer mais lento. Duas coisas são apontadas:

- `SLOWER FRAMES`: o quadro normal leva pelo menos 20% a mais, e pelo menos 0,3 ms a mais.
- `A NEW STUTTER`: o pior quadro leva pelo menos 40% a mais, e pelo menos 2 ms a mais.

Ele não mede a placa de vídeo. O número de uma versão sozinha não significa nada: só a comparação importa.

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

## Jogos em 3D

As imagens, o trabalho gráfico, a fluidez e o celular simulado funcionam como em 2D. As verificações de layout olham só para textos e botões: um objeto do mundo 3D no lugar errado só é notado porque a imagem mudou. `frames` não mede a placa de vídeo, que em 3D costuma ter mais trabalho: compare a fluidez também com `phone --against`, e teste em um celular de verdade. As imagens no PC são feitas com o renderizador que o seu projeto usa nos celulares.

## O que não é verificado

A velocidade real, o calor e a bateria de um celular, o som, anúncios e compras de verdade, serviços como o Play Games, recortes e câmeras na tela, e se o jogo é bonito e divertido. Um celular simulado usa o processador e a placa de vídeo do PC, então continue testando o seu jogo em um celular de verdade também.
