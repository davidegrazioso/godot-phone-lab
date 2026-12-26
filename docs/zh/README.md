# Godot Phone Lab

[English](../../README.md) · [Italiano](../it/README.md) · [Deutsch](../de/README.md) · [Français](../fr/README.md) · [Español](../es/README.md) · [Português](../pt/README.md) · [हिन्दी](../hi/README.md) · **简体中文** · [日本語](../ja/README.md)

自动测试玩家在 Godot 游戏中看到的内容，2D 或 3D（[测试版](checks.md#3d)）都可以。Phone Lab 会替你打开游戏的每个画面，涵盖最常见的手机屏幕规格和每种语言，既在电脑上，也在模拟的 Android 手机上，并告诉你哪里出了问题。只需在编辑器里点一个按钮，或运行一条命令，然后阅读一份简短的摘要。

## 它有什么用

如果有 10 个画面、9 种语言和 4 种手机规格，每次修改之后就有 360 个画面要看。Phone Lab 会替你看。它能发现的问题，举几个例子：

- 标题用英语放得下，但意大利语更长，超出了屏幕。
- 一个按钮盖在了另一个按钮上，而且只在小屏手机上出现。
- 你改了菜单，却没注意到商店也跟着变了：你会看到之前和现在的对比，并有红框标出。
- 有一段文字从来没有翻译成德语。
- 新版本比上一个版本慢。
- 在手机上游戏打不开，或者从主屏幕返回后一直是黑屏。

**它不做什么**：它不会告诉你游戏好不好玩；不会发现规则中的错误，例如分数算错，除非你为此写一个测试；在速度、电量、广告和购买方面，它也不能代替真实的手机。

**你要做什么**：检查一次画面列表，然后点一个按钮并阅读结果。如果某个变化是你想要的，再点另一个按钮接受它。

## 一步一步看它如何工作

第一次使用时，这样让它运行起来：

```mermaid
flowchart TD
    copy["把 addons/phonelab 文件夹复制到你的项目中"] --> plugin["在 项目设置 > 插件 中启用插件"]
    plugin --> check["点击 <b>Check this computer</b>"]
    check --> missing{"缺少什么吗？"}
    missing -- "是" --> install["安装它提示的内容，例如 Python 或 Pillow"]
    install --> check
    missing -- "否" --> create["点击 <b>Create the files</b>：它会找到你的画面"]
    create --> list["检查列表，补充困难的情况"]
    list --> test["点击 <b>Test screens</b>"]
    test --> right{"图片正确吗？"}
    right -- "否" --> fix["修正游戏或列表"]
    fix --> test
    right -- "是" --> accept["点击 <b>All pictures</b> 和 <b>Graphics work</b>：它们成为参考"]
```

之后，每次修改游戏后：

```mermaid
flowchart TD
    change["你修改游戏并保存"] --> test["点击 <b>Test screens</b>"]
    test --> opens["它以每种手机规格和每种语言打开每个画面"]
    opens --> compares["它检查文字、按钮和 3D 物体，并与参考比较"]
    compares --> says{"摘要说了什么？"}
    says -- "<b>THERE ARE PROBLEMS</b>" --> fix["修正游戏"]
    says -- "<b>SOMETHING CHANGED</b>" --> wanted{"这个变化是你想要的吗？"}
    says -- "<b>ALL OK</b>" --> publish{"准备发布了吗？"}
    wanted -- "否" --> fix
    wanted -- "是" --> accept["接受它：它成为新的参考"]
    accept --> publish
    fix --> test
    publish -- "否" --> change
    publish -- "是" --> phone["点击 <b>Test on phone</b> 和 <b>Compare speed</b>"]
    phone --> fine{"一切正常吗？"}
    fine -- "否" --> fix
    fine -- "是" --> real["在真实的手机上试一试，然后发布"]
```

## 它检查什么

- **布局**：超出屏幕的文字和按钮、超出边框或被截断的文字、重叠、字体中缺少的字符、缺失的翻译。第一次运行就能用，不需要任何对照。
- **图片**：每个画面都与参考图比较，变化的地方用红框标出。
- **3D 世界**：消失的、新出现的或换了位置的物体，写在世界里的文字，缺失的摄像机。目前是[测试版](checks.md#3d)。
- **图形工作量**：比以前更消耗显卡的画面，或者无缘无故反复重绘的画面。
- **流畅度**：当前版本与旧版本在同一台电脑上轮流比较，处理器和显卡都会测量。
- **模拟手机**：真实的安装、真实的触摸、主屏幕键、旋转、关闭后重新打开，还有你自己用几行 Python 写的测试。

你的项目只会被读取：手机用的测试副本在别处生成。你的游戏存档不会被改动。

![编辑器中的面板，显示一张有变化的图片](../images/panel.png)

## 需要什么

- 试用时使用的版本是 Godot 4.8。面板至少需要 Godot 4.6。
- Python 3.11 或更新版本，并安装 Pillow：`python -m pip install Pillow`
- 仅手机测试需要：带有模拟手机的 Android Studio（试用时使用的是 Android 14），以及在你的项目中可用的 Android 导出预设。

已在 Windows 11 上试用。macOS 和 Linux 的代码已经写好，但还没有人试过。

## 在你的游戏中使用

1. 把 `addons/phonelab` 文件夹复制到你的项目中。
2. 在“项目 > 项目设置 > 插件”中启用 **Godot Phone Lab**。编辑器底部会出现 **Phone Lab** 面板。
3. 点击 **Check this computer**：它会告诉你缺少什么。然后点击 **Create the files**：它会创建 `phonelab.toml` 和 `tests/phonelab`，并通过读取项目写出第一份画面列表。
4. 检查 `tests/phonelab/scenes.gd` 中的列表，并补充谁也猜不到的困难情况：以极高分数输掉的一局、最长的名字、装满的背包。

```gdscript
extends "res://addons/phonelab/scenes.gd"


func screens() -> Array:
	return ["menu", "shop", "game_over"]


func prepare(screen: String) -> void:
	match screen:
		"menu":
			pass  # 主场景，刚打开时的样子
		"shop":
			await open_scene("res://shop.tscn")  # 通过读取项目找到的
		"game_over":
			game.score = 9999  # 手动添加的困难情况
			game.show_page("game_over")
```

5. 保存，然后点击 **Test screens**。查看图片，如果没有问题，就用 **All pictures** 和 **Graphics work** 把它们设为参考。
6. 把 `addons/phonelab/*` 和 `tests/*` 加入导出预设中要排除的文件：玩家不需要它们。

如果你的游戏有广告，在点击 **Test on phone** 之前请先阅读[这里](configuration.md#ads)。

## 按钮和命令

面板能做的一切，也可以在游戏文件夹中通过终端完成，例如用于自动构建。所有命令都以 `python addons/phonelab/phonelab.py` 开头。

| 按钮 | 命令 | 作用 |
|---|---|---|
| Create the files | `init` | 为新游戏创建文件，并写出第一份画面列表 |
| Check this computer | `doctor` | 说明这台电脑上缺少什么 |
| Test screens | `screens` | 在电脑上检查布局、图片和图形工作量 |
| Test on phone | `phone` | 在模拟手机上测试；需要几分钟 |
| Compare speed | `frames` | 这个版本比旧版本慢吗？ |
| Accept | `accept pictures work defects` | 把上次运行发现的结果设为参考；三个词可以写一个或多个 |

- **Only** 或 `--only menu,shop_*`：选择画面、动画或手机测试。
- **Against** 或 `--against v1.2`：选择旧版本，可以是 git 认识的版本，也可以是一个文件夹。
- `--strict`：与参考不同也算作失败。
- `--skip-build` 会再次使用上一个测试副本，`--leave-on` 不会关闭模拟手机。两者都用于 `phone`。

在面板中，双击图片名称可以按原始大小打开图片。

摘要也会保存在 `.phonelab/<command>/summary.txt` 中：

```
THERE ARE PROBLEMS - Star Catch, screens, 25 checks in 0.2 minutes, 2026-12-26 20:05

NEW LAYOUT DEFECTS: 1
  text outside the screen: Prendi tutte le stelle che cadono  (screen menu; language it; 1080x2400)
```

如果一切正常或只是有变化，程序以 0 结束；如果有错误或新的缺陷，以 1 结束；如果无法运行，以 2 结束。

## 用示例试一试

这个仓库本身就是一个小小的 Godot 游戏 Star Catch，自带测试，插件也已启用。下载后在 Godot 中打开并点击 **Test screens**，或者使用终端：

```
git clone https://github.com/davidegrazioso/godot-phone-lab
cd godot-phone-lab
python addons/phonelab/phonelab.py doctor
python addons/phonelab/phonelab.py screens
```

如果终端找不到 Godot，请把它的路径写入环境变量 `GODOT`。

## 文档

- [画面列表](scenes.md)
- [检查什么，不检查什么](checks.md)
- [在模拟手机上测试](phone-tests.md)
- [设置](configuration.md)
- [出现问题时](troubleshooting.md)

## 它真的能发现缺陷吗？

`python selftest.py` 会用 22 种不同的方式故意弄坏示例和一个小型 3D 场景的副本，并检查每个缺陷是否都被报告，以及正常的游戏是否不会误报。它还会点击面板上的按钮，在一个有多个场景的游戏上试用第一份画面列表，并检查本文档在所有语言中的内容是否一致。修改 Phone Lab 之后请运行它。

## 许可证

[MIT](../../LICENSE)。Android 模拟器属于 Google，不包含在内。
