# Godot Phone Lab

[English](../../README.md) · [Italiano](../it/README.md) · [Deutsch](../de/README.md) · [Français](../fr/README.md) · [Español](../es/README.md) · [Português](../pt/README.md) · [हिन्दी](../hi/README.md) · [简体中文](../zh/README.md) · **日本語**

Godot ゲームでプレイヤーが目にするものを、2D でも 3D（[ベータ版](checks.md#3d)）でも自動でテストします。Phone Lab はあなたの代わりにゲームのすべての画面を、最も一般的なスマートフォンの画面サイズとすべての言語で、PC 上とシミュレートした Android スマートフォン上で開き、何が壊れたかを知らせます。エディターのボタンを押すか、コマンドを一つ実行して、短い要約を読むだけです。

## 何の役に立つ？

画面が 10、言語が 9、スマートフォンのサイズが 4 あると、変更のたびに 360 の画面を見ることになります。Phone Lab が代わりに見ます。見つけられるものの例：

- 英語では収まるタイトルが、イタリア語では長くて画面からはみ出す。
- 小さなスマートフォンでだけ、ボタンが別のボタンに重なる。
- メニューを変えたら、気づかないうちにショップも変わっていた。以前と今が赤い枠付きで並んで表示されます。
- ドイツ語に一度も翻訳されていない文字がある。
- 新しいバージョンが前のバージョンより遅い。
- スマートフォンでゲームが開かない、またはホーム画面から戻ると真っ黒のままになる。

**しないこと**：ゲームが面白いかどうかは判断しません。得点の数え間違いのようなルールの誤りは、そのためのテストを書かない限り見つけません。速さ、バッテリー、広告、購入については、本物のスマートフォンの代わりにはなりません。

**あなたがすること**：画面の一覧を一度確認し、あとはボタンを押して結果を読みます。意図した変化なら、別のボタンで受け入れます。

## しくみと手順

最初に、使えるようにするまで：

```mermaid
flowchart TD
    copy["addons/phonelab フォルダーをプロジェクトにコピーする"] --> plugin["プロジェクト設定 > プラグイン でプラグインを有効にする"]
    plugin --> check["<b>Check this computer</b> を押す"]
    check --> missing{"足りないものがある？"}
    missing -- "はい" --> install["表示されたものを入れる（Python や Pillow など）"]
    install --> check
    missing -- "いいえ" --> create["<b>Create the files</b> を押す：画面を見つけてくれる"]
    create --> list["一覧を確認して難しい場合を追加する"]
    list --> test["<b>Test screens</b> を押す"]
    test --> right{"画像は正しい？"}
    right -- "いいえ" --> fix["ゲームか一覧を直す"]
    fix --> test
    right -- "はい" --> accept["<b>All pictures</b> と <b>Graphics work</b> を押す：これが基準になる"]
```

その後、ゲームを変更するたびに：

```mermaid
flowchart TD
    change["ゲームを変更して保存する"] --> test["<b>Test screens</b> を押す"]
    test --> opens["すべての画面を、すべてのサイズと言語で開く"]
    opens --> compares["文字、ボタン、3D の物を確認し、基準と比べる"]
    compares --> says{"要約には何と書いてある？"}
    says -- "<b>THERE ARE PROBLEMS</b>" --> fix["ゲームを直す"]
    says -- "<b>SOMETHING CHANGED</b>" --> wanted{"意図した変化？"}
    says -- "<b>ALL OK</b>" --> publish{"もうすぐ公開する？"}
    wanted -- "いいえ" --> fix
    wanted -- "はい" --> accept["受け入れる：新しい基準になる"]
    accept --> publish
    fix --> test
    publish -- "いいえ" --> change
    publish -- "はい" --> phone["<b>Test on phone</b> と <b>Compare speed</b> を押す"]
    phone --> fine{"すべて問題ない？"}
    fine -- "いいえ" --> fix
    fine -- "はい" --> real["本物のスマートフォンで試して公開する"]
```

## 確認する内容

- **レイアウト**：画面からはみ出した文字やボタン、枠からはみ出した文字や途切れた文字、重なり、フォントにない文字、抜けている翻訳。比べるものがなくても、最初の実行から使えます。
- **画像**：すべての画面を基準画像と比べ、変わったところを赤い枠で囲みます。
- **3D の世界**：消えた物、新しい物、位置が変わった物、世界の中に書かれた文字、カメラがない状態。まだ[ベータ版](checks.md#3d)です。
- **描画の負荷**：以前よりグラフィックカードに負担をかける画面や、無駄に描き直しを続ける画面を見つけます。
- **なめらかさ**：今のバージョンと古いバージョンを、同じコンピューターで交互に、プロセッサーとグラフィックカードの両方について比べます。
- **シミュレートしたスマートフォン**：本物のインストール、本物のタッチ、ホームボタン、回転、終了と再起動、そして数行の Python で書くあなた自身のテスト。

プロジェクトは読み取るだけです。スマートフォン用のテストコピーは別の場所に作られます。セーブデータには触れません。

![エディターのパネルと、変化のあった画像](../images/panel.png)

## 必要なもの

- 動作を確認したバージョンは Godot 4.8 です。パネルには Godot 4.6 以上が必要です。
- Python 3.11 以上と Pillow：`python -m pip install Pillow`
- スマートフォンのテストだけに必要：シミュレートしたスマートフォンを用意した Android Studio（Android 14 で確認しました）と、プロジェクトで動作する Android のエクスポートプリセット。

Windows 11 で確認しました。macOS と Linux 用のコードもありますが、まだ誰も試していません。

## 自分のゲームで使う

1. `addons/phonelab` フォルダーをプロジェクトにコピーします。
2. 「プロジェクト > プロジェクト設定 > プラグイン」で **Godot Phone Lab** を有効にします。エディターの下部に **Phone Lab** パネルが表示されます。
3. **Check this computer** を押すと、足りないものがわかります。次に **Create the files** を押すと、`phonelab.toml` と `tests/phonelab` が作られ、プロジェクトを読み取って最初の画面の一覧も書かれます。
4. `tests/phonelab/scenes.gd` の一覧を確認し、誰にも推測できない難しい場合を追加します。とても高い得点で負けたゲーム、最も長い名前、いっぱいの持ち物などです。

```gdscript
extends "res://addons/phonelab/scenes.gd"


func screens() -> Array:
	return ["menu", "shop", "game_over"]


func prepare(screen: String) -> void:
	match screen:
		"menu":
			pass  # メインシーン、開いたときのまま
		"shop":
			await open_scene("res://shop.tscn")  # プロジェクトを読み取って見つけたもの
		"game_over":
			game.score = 9999  # 手作業で追加した難しい場合
			game.show_page("game_over")
```

5. 保存して **Test screens** を押します。画像を見て、問題がなければ **All pictures** と **Graphics work** で基準にします。
6. エクスポートプリセットの除外ファイルに `addons/phonelab/*` と `tests/*` を追加します。プレイヤーには必要ありません。

ゲームに広告がある場合は、**Test on phone** を押す前に[こちら](configuration.md#ads)を読んでください。

## ボタンとコマンド

パネルでできることは、ゲームのフォルダーでターミナルからもすべて実行できます。たとえば自動ビルドで使えます。コマンドはすべて `python addons/phonelab/phonelab.py` で始まります。

| ボタン | コマンド | 内容 |
|---|---|---|
| Create the files | `init` | 新しいゲーム用のファイルを、最初の画面の一覧とともに作る |
| Check this computer | `doctor` | このコンピューターに足りないものを示す |
| Test screens | `screens` | PC 上でレイアウト、画像、描画の負荷を確認する |
| Test on phone | `phone` | シミュレートしたスマートフォンでのテスト。数分かかります |
| Compare speed | `frames` | このバージョンは古いバージョンより遅い？ |
| Accept | `accept pictures work defects` | 前回の実行結果を基準にする。三つの単語のうち一つ以上を書きます |

- **Only** または `--only menu,shop_*`：画面、アニメーション、スマートフォンのテストを選びます。
- **Against** または `--against v1.2`：古いバージョンを選びます。git が知っているもの、またはフォルダーです。
- `--strict`：基準との違いも失敗として扱います。
- `--skip-build` は前回のテストコピーをもう一度使い、`--leave-on` はシミュレートしたスマートフォンの電源を切りません。どちらも `phone` 用です。

パネルで画像の名前をダブルクリックすると、元の大きさで開きます。

要約は `.phonelab/<command>/summary.txt` にも保存されます：

```
THERE ARE PROBLEMS - Star Catch, screens, 25 checks in 0.2 minutes, 2026-12-26 20:05

NEW LAYOUT DEFECTS: 1
  text outside the screen: Prendi tutte le stelle che cadono  (screen menu; language it; 1080x2400)
```

プログラムは、問題がないか変化があっただけなら 0、エラーや新しい不具合があれば 1、実行できなかった場合は 2 で終了します。

## サンプルで試す

このリポジトリ自体が Star Catch という小さな Godot ゲームで、テストが付いていて、プラグインも有効になっています。ダウンロードして Godot で開き、**Test screens** を押すか、ターミナルを使ってください：

```
git clone https://github.com/davidegrazioso/godot-phone-lab
cd godot-phone-lab
python addons/phonelab/phonelab.py doctor
python addons/phonelab/phonelab.py screens
```

ターミナルで Godot が見つからない場合は、環境変数 `GODOT` にそのパスを設定してください。

## ドキュメント

- [画面の一覧](scenes.md)
- [確認すること、しないこと](checks.md)
- [シミュレートしたスマートフォンでのテスト](phone-tests.md)
- [設定](configuration.md)
- [うまく動かないとき](troubleshooting.md)

## 本当に不具合を見つけられる？

`python selftest.py` は、サンプルと小さな 3D シーンのコピーを 22 通りの方法でわざと壊し、どの不具合も報告されること、正常なゲームでは誤報が出ないことを確認します。パネルのボタンも押し、複数のシーンを持つゲームで最初の画面の一覧を試し、このドキュメントの内容がすべての言語で同じであることも確認します。Phone Lab を変更したら実行してください。

## ライセンス

[MIT](../../LICENSE)。Android エミュレーターは Google のもので、同梱していません。
