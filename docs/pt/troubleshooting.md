# Quando algo não funciona

[English](../troubleshooting.md) · [Italiano](../it/troubleshooting.md) · [Deutsch](../de/troubleshooting.md) · [Français](../fr/troubleshooting.md) · [Español](../es/troubleshooting.md) · **Português** · [हिन्दी](../hi/troubleshooting.md) · [简体中文](../zh/troubleshooting.md) · [日本語](../ja/troubleshooting.md)

**Check this computer**, ou `python addons/phonelab/phonelab.py doctor`, diz o que falta. Os registros ficam em `.phonelab`.

**O painel diz que o Phone Lab não iniciou (“Phone Lab did not start”).** Falta o Python ou o Pillow, ou o Godot não encontra o Python. Escreva o caminho completo do programa Python em Editor > Configurações do Editor > Phone Lab > Python.

**O painel testa o jogo como ele era antes da última mudança.** Os testes leem os arquivos no disco: salve antes as cenas e os scripts.

**O Godot não é encontrado.** Isso só acontece em um terminal: o painel usa o Godot em que está. Defina a variável `GODOT`, ou escreva `godot = "C:/path/to/Godot.exe"` em `phonelab.local.toml`. No Windows, o `_console.exe` ao lado dele é usado automaticamente, porque o outro não escreve as suas mensagens.

**A cópia de teste não foi construída.** Leia `.phonelab/phone/build.txt`. Normalmente faltam os modelos de exportação (Editor > Gerenciar Modelos de Exportação), ou o caminho do Java ou do SDK do Android não está em Editor > Configurações do Editor > Exportar > Android. Primeiro, certifique-se de que você consegue exportar o jogo pelo Godot.

**O celular simulado não inicia.** Leia `.phonelab/phone/emulator.txt`. A virtualização precisa estar ativada na BIOS (muitas vezes “SVM Mode” ou “Intel VT-x”). Se o mesmo celular simulado estiver aberto no Android Studio, feche-o. Ele também precisa de alguns GB livres no disco.

**As imagens no celular estão pretas.** O emulador não consegue reler os shaders que o jogo salvou na primeira vez. O Phone Lab os apaga antes de abrir o jogo. Se ainda acontecer, experimente `gpu = "swiftshader_indirect"`.

**Os testes do celular dão erros que não existem.** O celular simulado precisa de um computador livre. Com outros programas pesados abertos, ele cai para poucos quadros por segundo e perde toques. Não execute `screens` e `phone` ao mesmo tempo.

**As imagens mudam em outro computador.** Placas de vídeo diferentes desenham as bordas de um jeito um pouco diferente. Faça as imagens de referência no computador que executa os testes, ou aumente `color_tolerance` e `changed_part`. As referências do celular também dependem da versão do Android.

**Uma imagem muda a cada teste.** Algo naquela tela é aleatório, ou usa o relógio. Veja os conselhos em [A lista de telas](scenes.md).

**O que um autoload desenha não está nas imagens.** No PC, o jogo roda em um viewport próprio, e os autoloads ficam fora dele. Já os testes no celular os veem.

**`missing translation` não encontra nada.** Funciona com arquivos `.po` e com recursos `Translation` que mantêm a sua lista de chaves. As traduções importadas de `.csv` são comprimidas por padrão e não a mantêm: desative a compressão na aba Importar.
