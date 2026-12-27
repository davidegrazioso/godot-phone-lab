# シミュレートしたスマートフォンでのテスト

[English](../phone-tests.md) · [Italiano](../it/phone-tests.md) · [Deutsch](../de/phone-tests.md) · [Français](../fr/phone-tests.md) · [Español](../es/phone-tests.md) · [Português](../pt/phone-tests.md) · [हिन्दी](../hi/phone-tests.md) · [简体中文](../zh/phone-tests.md) · **日本語**

テストは `tests/phonelab/phone_tests.py` に書きます。名前が `test_` で始まる関数はすべてテストになり、`phone` を受け取ります。

```python
def test_play(phone):
    phone.show('menu')                     # scenes.gd の画面へ直接移動
    phone.tap('PlayButton')                # 本物のタッチ、ボタンの真ん中
    phone.wait_for('the round starts', lambda game: game['page'] == 'game')
    phone.picture('round')                 # 結果に残ります
    phone.check('the score starts at zero', phone.game()['score'] == 0)
```

`game` は、[画面の一覧](scenes.md)の `state()` が返すものです：

```gdscript
func state() -> Dictionary:
	return {"page": game.current_page(), "score": game.score}
```

一部のテストだけを実行するには、**Only** に `play,language` と書くか、`phone --only play,language` を使います。`--skip-build` は前回のテストコピーをもう一度使うので、テストを書いている間の時間を節約できます。ゲームや `scenes.gd` を変更したら、作り直してください。

## スマートフォンでできること

| 関数 | 内容 |
|---|---|
| `show(screen, language=None)` | `scenes.gd` の画面へ直接移動する |
| `tap(name)` | ボタン、文字、3D の世界の物にタッチする。ノード名、パス、表示されている文字で指定し、`*` は何にでも一致します（例：`'Star*'`） |
| `hold(name, seconds=1)` | ボタン、文字、3D の物に指を置いたままにする。歩く、曲がる、力をためるときに使います |
| `tap_at(x, y)`、`swipe(x1, y1, x2, y2, seconds)` | 一点にタッチする、または指を滑らせる。画面のピクセルで指定します |
| `find(name)` | 見えているボタン、文字、3D の物：`x`、`y`（その中心）、`width`、`height`、`text`、`disabled`。なければ `None` |
| `game()` | `state()` が返すもの |
| `screen()` | すべて：大きさ、見えているボタンと文字、そして `game` |
| `wait_for(what, ready, seconds=20)` | `ready(game)` が真になるまで待ち、状態を返す。ならなければテストは終了します |
| `check(what, ok, extra='')` | `ok` が偽ならエラーを記録し、続ける |
| `need(what, ok, extra='')` | 同じですが、テストは終了します |
| `picture(name)` | 画像を撮り、真っ黒でないことを確かめ、Pillow の画像として返す |
| `home()`、`back_to_game()`、`back_button()` | ホームボタン、ゲームへ戻る操作、戻るボタン |
| `rotate(turns)` | 0 は縦向き、1 は四分の一回転 |
| `close()`、`open()`、`reopen()` | ゲームを完全に終了して開く。セーブデータのテストに便利です |
| `clear_data()` | ゲームが保存したものを消し、ゲームを終了する。そのあと `open()` を呼んでください |
| `frame_times(seconds)` | フレームの間隔と、一秒あたりのフレーム数 |

## 知っておくこと

- タッチが届くまでに約十分の一秒かかります。動くものには、これから来る位置を狙ってください。サンプルの `test_play` を参照してください。
- シミュレートしたスマートフォンは遅く、不規則です。`time.sleep` を使わず、`wait_for` で状態を待ってください。
- テストは書かれた順に実行され、テストの間でゲームは起動し直されません。各テストは `show()`、または `clear_data()` と `open()` で始めてください。
- シミュレートしたスマートフォンは、動いている間に 1〜2 GB の一時ファイルを書き込みます。Phone Lab は電源を切るときと **Stop** のあとにそれを削除します。ほかの形で中断された場合は、次の実行の前に削除します。ほかのエミュレーターのファイルには触れません。

## タッチする場所がわかる仕組み

ゲームのテストコピーには、自動読み込みが一つ追加されます：`addons/phonelab/agent.gd`。求められると、ボタン、文字、3D の物の位置をゲームの非公開ファイルに書き、Phone Lab が `adb` で読み取ります。タッチはゲームの中でシミュレートされるのではなく、Android から届くので、指と同じ経路を通ります。

この補助スクリプトは、`.phonelab/copies` にあるプロジェクトのコピーに追加されます。プロジェクトは変更されません。万一リリース版に入ってしまっても、補助スクリプトは自分で消えます。
