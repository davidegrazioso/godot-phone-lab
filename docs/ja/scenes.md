# 画面の一覧

[English](../scenes.md) · [Italiano](../it/scenes.md) · [Deutsch](../de/scenes.md) · [Français](../fr/scenes.md) · [Español](../es/scenes.md) · [Português](../pt/scenes.md) · [हिन्दी](../hi/scenes.md) · [简体中文](../zh/scenes.md) · **日本語**

ファイル `tests/phonelab/scenes.gd` は、ゲームにどんな画面やアニメーションがあり、それぞれにどうやってたどり着くかを Phone Lab に伝えます。PC とシミュレートしたスマートフォンで同じファイルを使います。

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

`game` は実行中のメインシーンです。画面ごとに起動し直すので、前の画面の影響は残りません。`tree` は `SceneTree` で、自動読み込みは `tree.root.get_node("Name")` にあります。

## 最初の一覧

**Create the files** または `init` は、ゲームを実行せずにプロジェクトを読み取って、最初の一覧を書きます。含まれるもの：

- メインシーン。
- 画面いっぱいに広がるシーンと、ゲームが `change_scene_to_file()` で開くシーン。
- その中に隠れているページ。たとえばボタンを押すと現れるショップ。

これは推測です。画面ではないものは取り除いてください。この方法で開いたページは、ゲームが準備していないため、まだ埋まっていない文字を表示することがあります。難しい場合は推測できないので、手作業で追加してください。言語はプロジェクトの翻訳から読み取ります。

3D のゲームでは、一覧にない場所の名前も知らせます。開く前にゲームが何かを準備しなければならないことが多いからです。そこへの行き方は下で説明します。

`prepare()` で役立つ関数が四つあります：

| 関数 | 内容 |
|---|---|
| `open_scene(path)` | メインシーンの代わりに別のシーンを開く。前に `await` を書いてください。`change_scene_to_file()` を使うゲームに必要です |
| `open_page(page, in_its_way)` | 隠れているページを表示し、邪魔になるページを隠す。シーンのルートからのノードのパスで指定します |
| `wait_for_node(name)` | その名前のノード（ステージなど）をゲームが追加するまで待ち、それを返す。前に `await` を書きます |
| `play_then_stop(seconds)` | ゲームを数秒進めて、そこで止める。秒数は、ゲームが開いた時点、または `wait_for_node()` のノードが現れた時点から数えます。前に `await` を書きます |

### 3D のゲーム

プレイヤーがボタンを押すとステージが開く場合は、同じようにボタンを押して、ステージを待ちます：

```gdscript
func prepare(screen: String) -> void:
	match screen:
		"town_at_night":
			game.get_node("%Night").button_pressed = true
			game.get_node("%Van").pressed.emit()  # プレイヤーと同じように
			await wait_for_node("Town")
			await play_then_stop(1.5)  # 車が道路に落ち、その後すべてが止まる
```

物がひとりでに動くゲームでは、最後に `play_then_stop(seconds)` を書きます。ゲームはその時間だけ進み、いつも物理演算の同じ段階で止まります。これがないと、スマートフォンで撮った二枚の画像は決して同じになりません。

## 定義できるもの

| 関数 | 用途 | 書かない場合 |
|---|---|---|
| `screens()` | 画面の名前（英字、数字、`_` と `-`） | 画面なし |
| `prepare(screen)` | ゲームをその画面にする。`await` を使えます | 何もしない |
| `settle_frames(screen)` | `prepare()` のあとに待つフレーム数。60 で一秒です | 10 |
| `animations()` | なめらかさを測るアニメーションの名前 | アニメーションなし |
| `play(animation)` | そのうちの一つを開始する | 何もしない |
| `animation_frames(animation)` | 測る長さ（フレーム数） | 120 |
| `main_scene()` | 起動するシーン | プロジェクトのメインシーン |
| `set_language(language)` | 言語を切り替える | `TranslationServer.set_locale()` |
| `extra_texts()` | ゲームが自分で描く文字。下を参照 | なし |
| `ignore(screen, kind, what)` | わざと残している不具合に `true` を返す | `false` |
| `state()` | [スマートフォンのテスト](phone-tests.md)が読み取れるゲームの情報 | 空 |

## アドバイス

- **難しい場合を見せる**：最も長い名前、最も大きい数字、いっぱいの持ち物。空の画面は不具合を隠します。
- **ランダムなものは使わない。** 二回実行して同じ画像にならなければなりません。乱数の種を固定し、動くものは重要でなければ `game.set_process(false)` で止めてください。時間は一フレームごとに必ず六十分の一秒進むので、トゥイーンと `AnimationPlayer` はそのままで再現できます。`Time.get_ticks_msec()` と日付は再現できません。
- **コンテナーには一フレーム必要。** それまで隠れていたコンテナーの大きさを使って手作業で配置する場合は、先に `await tree.process_frame` で待ってください。サンプルゲームは `game` 画面でそうしています。
- **セーブデータ**は、PC でテストが始まるときは常に空です。必要なものは `prepare()` で設定してください。

## 自分で描く文字

レイアウトの確認は、`Label`、`RichTextLabel`、ボタンの位置を読み取ります。`_draw()` の中で `draw_string()` を使って描いた文字は、一覧に書かない限り見えません：

```gdscript
func extra_texts() -> Array:
	return [{"text": "Combo x3", "rect": Rect2(40, 200, 180, 40)}]
```

四角形はビューポートの座標で指定します。
