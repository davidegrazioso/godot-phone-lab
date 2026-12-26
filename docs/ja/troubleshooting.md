# うまく動かないとき

[English](../troubleshooting.md) · [Italiano](../it/troubleshooting.md) · [Deutsch](../de/troubleshooting.md) · [Français](../fr/troubleshooting.md) · [Español](../es/troubleshooting.md) · [Português](../pt/troubleshooting.md) · [हिन्दी](../hi/troubleshooting.md) · [简体中文](../zh/troubleshooting.md) · **日本語**

**Check this computer** または `python addons/phonelab/phonelab.py doctor` で、足りないものがわかります。ログは `.phonelab` にあります。

**パネルに、Phone Lab が起動しなかったと表示される（「Phone Lab did not start」）。** Python か Pillow がないか、Godot が Python を見つけられません。「エディター > エディター設定 > Phone Lab > Python」に Python のプログラムの完全なパスを書いてください。

**パネルが、最後に変更する前のゲームをテストする。** テストはディスク上のファイルを読みます。先にシーンとスクリプトを保存してください。

**Godot が見つからない。** これはターミナルから実行したときだけ起こります。パネルは、自分が動いている Godot を使います。環境変数 `GODOT` を設定するか、`phonelab.local.toml` に `godot = "C:/path/to/Godot.exe"` と書いてください。Windows では隣にある `_console.exe` が自動的に使われます。もう一方はメッセージを出力しないためです。

**テストコピーが作られなかった。** `.phonelab/phone/build.txt` を読んでください。多くの場合、エクスポートテンプレートがないか（エディター > エクスポートテンプレートの管理）、「エディター > エディター設定 > エクスポート > Android」に Java か Android SDK のパスがありません。まず、Godot からゲームをエクスポートできることを確かめてください。

**シミュレートしたスマートフォンが起動しない。** `.phonelab/phone/emulator.txt` を読んでください。BIOS で仮想化を有効にする必要があります（多くは「SVM Mode」または「Intel VT-x」）。同じスマートフォンが Android Studio で開いていたら、閉じてください。ディスクに数 GB の空きも必要です。

**スマートフォンの画像が真っ黒になる。** エミュレーターは、ゲームが最初に保存したシェーダーを読み戻せません。Phone Lab はゲームを開く前にそれを消します。それでも起こる場合は、`gpu = "swiftshader_indirect"` を試してください。

**スマートフォンのテストで、実際にはないエラーが出る。** シミュレートしたスマートフォンには、空いているコンピューターが必要です。ほかの重いプログラムが動いていると、一秒に数フレームまで落ち、タッチが失われます。`screens` と `phone` を同時に実行しないでください。

**別のコンピューターでは画像が変わる。** グラフィックカードが違うと、輪郭の描かれ方が少し違います。基準画像はテストを実行するコンピューターで作るか、`color_tolerance` と `changed_part` を上げてください。スマートフォンの基準は Android のバージョンにも左右されます。

**実行するたびに画像が変わる。** その画面に、ランダムなものか時計を使うものがあります。[画面の一覧](scenes.md)のアドバイスを参照してください。

**自動読み込みが描くものが画像にない。** PC では、ゲームは専用のビューポートで動き、自動読み込みはその外にあります。スマートフォンのテストでは見えます。

**`missing translation` で何も見つからない。** キーの一覧を保持する `.po` ファイルと `Translation` リソースで使えます。`.csv` からインポートした翻訳は標準で圧縮され、一覧を保持しません。「インポート」タブで圧縮を無効にしてください。
