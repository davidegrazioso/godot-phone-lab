# Configurações

[English](../configuration.md) · [Italiano](../it/configuration.md) · [Deutsch](../de/configuration.md) · [Français](../fr/configuration.md) · [Español](../es/configuration.md) · **Português** · [हिन्दी](../hi/configuration.md) · [简体中文](../zh/configuration.md) · [日本語](../ja/configuration.md)

O arquivo `phonelab.toml` fica na pasta do jogo e vai para o git. `phonelab.local.toml`, ao lado, é para o que depende do seu computador: tem as mesmas configurações, vence o primeiro e deve ficar fora do git. Tudo é opcional.

```toml
languages = ["en"]                          # o primeiro é o usado no celular
scenes = "tests/phonelab/scenes.gd"         # a lista de telas
reference = "tests/phonelab/reference"      # com o que comparar: coloque no git
results = ".phonelab"                       # o que os testes escrevem: deixe fora do git
orientation = "auto"                        # ou "portrait", "landscape"; auto lê o projeto
godot = ""                                  # o programa Godot; também a variável GODOT, ou --godot

# Os formatos de celular. Sem nenhum [[format]] são 4: 1080x2400, 1080x2340, 1080x2220 e 720x1600.
[[format]]
name = "1080x2400"
width = 1080
height = 2400
density = 420

[desktop]
jobs = 0                    # quantas cópias do jogo por vez; com 0 ele decide sozinho
timeout = 240               # segundos
picture_scale = 0.5         # as imagens são guardadas na metade do tamanho
color_tolerance = 14        # diferenças de cor até este valor (0-255) não contam
changed_part = 0.0001       # quanto da imagem precisa mudar
moved_object = 0.01         # objetos 3D: quanto um deles precisa se mover, como parte da tela
work_growth = 1.25          # trabalho gráfico: 1.25 aponta um aumento de um quarto

[frames]
against = ""                # a versão mais antiga, quando não há --against
median_growth = 1.2         # o quadro normal: 1.2 aponta 20% a mais
worst_growth = 1.4          # o pior quadro: 1.4 aponta 40% a mais

[phone]
tests = "tests/phonelab/phone_tests.py"
builtin = ["launch", "screens", "resume", "idle", "smoothness"]
cameras = ["left", "middle", "right"]       # câmeras na tela que são testadas; [] não testa nenhuma
preset = "Android"          # o nome da predefinição em Projeto > Exportar
avd = ""                    # o celular simulado; vazio usa o primeiro
sdk = ""                    # o SDK do Android; também a variável ANDROID_HOME
port = 5580                 # um número par: o celular simulado dos testes é emulator-5580
temporary = ""              # onde ele grava 1 ou 2 GB enquanto está ligado; vazio é a pasta temporária do computador
gpu = "host"                # "swiftshader_indirect" para um computador sem placa de vídeo
window = false              # true mostra o celular simulado
exclude = []                # pastas desnecessárias na cópia de teste, como ["videos", "store/*"]
build_timeout = 900         # segundos
color_tolerance = 60        # como em [desktop]
changed_part = 0.01         # como em [desktop]
idle_seconds = 6            # por quanto tempo o teste idle mede
max_idle_fps = 0            # 0 só escreve o número no resumo
against = ""                # a versão mais antiga, quando não há --against
mean_growth = 1.3           # o intervalo médio entre os quadros: 1.3 aponta 30% a mais
slow_growth = 1.6           # os intervalos mais lentos: 1.6 aponta 60% a mais
```

<a id="ads"></a>

## Anúncios, servidores e outras coisas que não devem ser reais

A cópia de teste abre o seu jogo muitas vezes. Se o jogo tem anúncios, ele deve usar os de teste: clicar nos seus próprios anúncios reais pode fazer com que a sua conta seja suspensa. `[[phone.replace]]` muda um arquivo da **cópia** antes de construí-la, e `forbidden` para tudo se um texto ainda estiver dentro da cópia de teste pronta.

```toml
[phone]
forbidden = ["ca-app-pub-1234567890123456"]      # a sua conta real do AdMob

[[phone.replace]]
file = "scripts/ads.gd"
find = 'const USE_REAL_ADS := true'              # uma expressão regular
with = 'const USE_REAL_ADS := false'
```

Se `find` não estiver no arquivo, o Phone Lab para, para que uma mudança de nome não traga de volta em silêncio os anúncios reais.

## Ambiente para a compilação

```toml
[phone.env]
JAVA_TOOL_OPTIONS = "-Xmx4g"
```

As variáveis em `[phone.env]` são acrescentadas quando a cópia de teste é exportada.
