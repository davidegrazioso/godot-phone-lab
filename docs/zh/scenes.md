# 画面列表

[English](../scenes.md) · [Italiano](../it/scenes.md) · [Deutsch](../de/scenes.md) · [Français](../fr/scenes.md) · [Español](../es/scenes.md) · [Português](../pt/scenes.md) · [हिन्दी](../hi/scenes.md) · **简体中文** · [日本語](../ja/scenes.md)

文件 `tests/phonelab/scenes.gd` 告诉 Phone Lab 你的游戏有哪些画面和动画，以及如何到达每一个。电脑和模拟手机使用同一个文件。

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

`game` 是正在运行的主场景。每个画面之前都会重新启动它，所以不会留下前一个画面的任何内容。`tree` 是 `SceneTree`：自动加载节点位于 `tree.root.get_node("Name")`。

## 第一份列表

**Create the files** 或 `init` 会读取项目来写出第一份列表，而不会运行游戏。其中包括：

- 主场景；
- 占满屏幕的场景，以及你的游戏用 `change_scene_to_file()` 打开的场景；
- 隐藏在其中的页面，例如点击按钮后才出现的商店。

这只是一种猜测：请删掉不是画面的内容。以这种方式打开的页面可能会显示尚未填好的文字，因为游戏还没有为它做好准备。困难的情况无法猜到：请手动添加。语言来自项目的翻译。

对于 3D 游戏，它还会列出不在列表中的场所，因为游戏在打开它们之前往往需要先准备一些东西。如何到达那里，见下文。

有四个函数可以在 `prepare()` 中帮忙：

| 函数 | 作用 |
|---|---|
| `open_scene(path)` | 打开另一个场景来代替主场景；前面要写 `await`。使用 `change_scene_to_file()` 的游戏需要它 |
| `open_page(page, in_its_way)` | 显示一个隐藏的页面，并隐藏挡住它的页面；它们是从场景根节点开始的节点路径 |
| `wait_for_node(name)` | 等待游戏添加一个该名称的节点（例如关卡），并返回它；前面要写 `await` |
| `play_then_stop(seconds)` | 让游戏继续运行几秒，从游戏打开时或从 `wait_for_node()` 的节点出现时算起，然后停在那里；前面要写 `await` |

### 3D 游戏

如果关卡是在玩家按下按钮时打开的，你也按下它，然后等待关卡出现：

```gdscript
func prepare(screen: String) -> void:
	match screen:
		"town_at_night":
			game.get_node("%Night").button_pressed = true
			game.get_node("%Van").pressed.emit()  # 和玩家一样
			await wait_for_node("Town")
			await play_then_stop(1.5)  # 货车落到路面上，然后一切停止
```

在物体会自己移动的游戏中，请以 `play_then_stop(seconds)` 结尾。游戏会继续运行这段时间，然后停下，而且总是停在物理运算的同一步。没有它，手机上拍的两张图片永远不会相同。

## 可以定义什么

| 函数 | 用途 | 如果不写 |
|---|---|---|
| `screens()` | 画面的名称（字母、数字、`_` 和 `-`） | 没有画面 |
| `prepare(screen)` | 让游戏进入该画面；可以使用 `await` | 什么也不做 |
| `settle_frames(screen)` | `prepare()` 之后等待的帧数；60 帧为一秒 | 10 |
| `animations()` | 要测量流畅度的动画名称 | 没有动画 |
| `play(animation)` | 启动其中一个 | 什么也不做 |
| `animation_frames(animation)` | 测量多长时间，以帧为单位 | 120 |
| `main_scene()` | 要启动的场景 | 项目的主场景 |
| `set_language(language)` | 切换语言 | `TranslationServer.set_locale()` |
| `extra_texts()` | 游戏自己绘制的文字，见下文 | 无 |
| `ignore(screen, kind, what)` | 对有意保留的缺陷返回 `true` | `false` |
| `state()` | [手机测试](phone-tests.md)可以读取的游戏信息 | 空 |

## 建议

- **展示困难的情况**：最长的名字、最大的数字、装满的背包。空荡荡的画面会掩盖缺陷。
- **不要有随机内容。** 两次运行必须得到相同的图片。请使用固定的随机种子，并在不重要时用 `game.set_process(false)` 停止移动的东西。每一帧时间总是前进六十分之一秒，所以补间动画和 `AnimationPlayer` 本来就可以重复。`Time.get_ticks_msec()` 和日期则不行。
- **容器需要一帧。** 如果你要根据一个此前一直隐藏的容器的大小来手动摆放内容，请先用 `await tree.process_frame` 等待。示例游戏在 `game` 画面中就是这样做的。
- **游戏存档**：在电脑上测试开始时始终为空。请在 `prepare()` 中设置你需要的内容。

## 手动绘制的文字

布局检查读取的是 `Label`、`RichTextLabel` 和按钮的位置。在 `_draw()` 中用 `draw_string()` 绘制的文字对它们来说是看不见的，除非你把它列出来：

```gdscript
func extra_texts() -> Array:
	return [{"text": "Combo x3", "rect": Rect2(40, 200, 180, 40)}]
```

矩形使用视口坐标。
