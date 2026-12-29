# 設定

[English](../configuration.md) · [Italiano](../it/configuration.md) · [Deutsch](../de/configuration.md) · [Français](../fr/configuration.md) · [Español](../es/configuration.md) · [Português](../pt/configuration.md) · [हिन्दी](../hi/configuration.md) · [简体中文](../zh/configuration.md) · **日本語**

ファイル `phonelab.toml` はゲームのフォルダーにあり、git に入れます。隣の `phonelab.local.toml` は、使っているコンピューターによって変わる内容のためのものです。設定項目は同じで、一つ目より優先され、git には入れないでください。すべて省略できます。

```toml
languages = ["en"]                          # 最初の言語がスマートフォンで使われます
scenes = "tests/phonelab/scenes.gd"         # 画面の一覧
reference = "tests/phonelab/reference"      # 比べる基準：git に入れてください
results = ".phonelab"                       # テストが書き出すもの：git に入れないでください
orientation = "auto"                        # または "portrait"、"landscape"。auto はプロジェクトの設定を読みます
godot = ""                                  # Godot のプログラム。環境変数 GODOT や --godot でも指定できます

# スマートフォンの画面サイズ。[[format]] を一つも書かないと 4 種類：1080x2400、1080x2340、1080x2220、720x1600。
[[format]]
name = "1080x2400"
width = 1080
height = 2400
density = 420

[desktop]
jobs = 0                    # 同時に動かすゲームの数。0 なら自動で決めます
timeout = 240               # 秒
picture_scale = 0.5         # 画像は半分の大きさで保存されます
color_tolerance = 14        # この値（0-255）までの色の違いは数えません
changed_part = 0.0001       # 画像のどれだけが変われば報告するか
moved_object = 0.01         # 3D の物：画面のどれだけ動いたら報告するか
work_growth = 1.25          # 描画の負荷：1.25 なら四分の一の増加で報告します

[frames]
against = ""                # --against がないときに使う古いバージョン
median_growth = 1.2         # 通常のフレーム：1.2 なら 20% の増加で報告します
worst_growth = 1.4          # 最も悪いフレーム：1.4 なら 40% の増加で報告します

[phone]
tests = "tests/phonelab/phone_tests.py"
builtin = ["launch", "screens", "resume", "idle", "smoothness"]
cameras = ["left", "middle", "right"]       # 試す画面内のカメラ。[] なら何も試しません
preset = "Android"          # 「プロジェクト > エクスポート」のプリセット名
avd = ""                    # シミュレートしたスマートフォン。空なら最初のものを使います
sdk = ""                    # Android SDK。環境変数 ANDROID_HOME でも指定できます
port = 5580                 # 偶数。テスト用のスマートフォンは emulator-5580 になります
temporary = ""              # 動いている間に 1〜2 GB を書き込む場所。空ならコンピューターの一時フォルダー
gpu = "host"                # グラフィックカードのないコンピューターでは "swiftshader_indirect"
window = false              # true ならシミュレートしたスマートフォンを表示します
exclude = []                # テストコピーに不要なフォルダー。例：["videos", "store/*"]
build_timeout = 900         # 秒
color_tolerance = 60        # [desktop] と同じ意味
changed_part = 0.01         # [desktop] と同じ意味
idle_seconds = 6            # idle テストで測る長さ
max_idle_fps = 0            # 0 なら要約に数値を書くだけです
against = ""                # --against がないときに使う古いバージョン
mean_growth = 1.3           # フレーム間隔の平均：1.3 なら 30% の増加で報告します
slow_growth = 1.6           # 最も遅い間隔：1.6 なら 60% の増加で報告します
```

<a id="ads"></a>

## 広告やサーバーなど、本物を使ってはいけないもの

テストコピーはゲームを何度も開きます。ゲームに広告がある場合は、テスト用の広告を使わなければなりません。自分の本物の広告をクリックすると、アカウントが停止されることがあります。`[[phone.replace]]` はビルドの前に**コピー**のファイルを変更し、`forbidden` は、完成したテストコピーの中に指定した文字列が残っていればすべてを止めます。

```toml
[phone]
forbidden = ["ca-app-pub-1234567890123456"]      # あなたの本物の AdMob アカウント

[[phone.replace]]
file = "scripts/ads.gd"
find = 'const USE_REAL_ADS := true'              # 正規表現
with = 'const USE_REAL_ADS := false'
```

`find` がファイルに見つからないと Phone Lab は止まります。名前を変えたために、気づかないうちに本物の広告に戻ってしまうことを防ぎます。

## ビルド用の環境

```toml
[phone.env]
JAVA_TOOL_OPTIONS = "-Xmx4g"
```

`[phone.env]` の変数は、テストコピーをエクスポートするときに追加されます。
