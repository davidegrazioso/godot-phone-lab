# 在模拟手机上测试

[English](../phone-tests.md) · [Italiano](../it/phone-tests.md) · [Deutsch](../de/phone-tests.md) · [Français](../fr/phone-tests.md) · [Español](../es/phone-tests.md) · [Português](../pt/phone-tests.md) · [हिन्दी](../hi/phone-tests.md) · **简体中文** · [日本語](../ja/phone-tests.md)

把你的测试写在 `tests/phonelab/phone_tests.py` 中。每个名称以 `test_` 开头的函数都是一个测试，并会收到 `phone`。

```python
def test_play(phone):
    phone.show('menu')                     # 直接进入 scenes.gd 中的一个画面
    phone.tap('PlayButton')                # 真实的触摸，在按钮的正中
    phone.wait_for('the round starts', lambda game: game['page'] == 'game')
    phone.picture('round')                 # 保存在结果中
    phone.check('the score starts at zero', phone.game()['score'] == 0)
```

`game` 是[画面列表](scenes.md)中 `state()` 返回的内容：

```gdscript
func state() -> Dictionary:
	return {"page": game.current_page(), "score": game.score}
```

如果只想运行部分测试，请在 **Only** 中填写 `play,language`，或使用 `phone --only play,language`。`--skip-build` 会再次使用上一个测试副本，在编写测试时可以节省时间。如果你修改了游戏或 `scenes.gd`，请重新构建。

## 手机能做什么

| 函数 | 作用 |
|---|---|
| `show(screen, language=None)` | 直接进入 `scenes.gd` 中的一个画面 |
| `tap(name)` | 触摸一个按钮、文字或 3D 世界中的物体，可以用节点名称、路径或显示的文字；`*` 代表任意内容，例如 `'Star*'` |
| `hold(name, seconds=1)` | 让手指一直按在按钮、文字或 3D 物体上：用来行走、转向、蓄力 |
| `tap_at(x, y)`、`swipe(x1, y1, x2, y2, seconds)` | 触摸一个点，或拖动手指；以屏幕像素为单位 |
| `find(name)` | 可见的按钮、文字或 3D 物体：`x`、`y`（它的中心）、`width`、`height`、`text`、`disabled`；或者 `None` |
| `game()` | `state()` 返回的内容 |
| `screen()` | 全部信息：大小、可见的按钮和文字，以及 `game` |
| `wait_for(what, ready, seconds=20)` | 等到 `ready(game)` 为真，然后返回状态；如果一直没有发生，测试结束 |
| `check(what, ok, extra='')` | 如果 `ok` 为假就记录一个错误，然后继续 |
| `need(what, ok, extra='')` | 同上，但测试结束 |
| `picture(name)` | 截图，检查它不是全黑，并以 Pillow 图像返回 |
| `home()`、`back_to_game()`、`back_button()` | 主屏幕键、返回游戏、返回键 |
| `rotate(turns)` | 0 是竖直，1 是旋转四分之一圈 |
| `close()`、`open()`、`reopen()` | 彻底关闭和打开游戏：测试存档的好办法 |
| `clear_data()` | 删除游戏保存的内容并关闭游戏；之后请调用 `open()` |
| `frame_times(seconds)` | 帧间隔和每秒帧数 |

## 须知

- 一次触摸大约需要十分之一秒才能到达。对于移动的东西，请瞄准它将要到达的位置：参见示例中的 `test_play`。
- 模拟手机又慢又不稳定。请用 `wait_for` 等待某个状态，而不要使用 `time.sleep`。
- 测试按照书写的顺序运行，两个测试之间不会重新启动游戏。每个测试请以 `show()` 开始，或者以 `clear_data()` 和 `open()` 开始。
- 模拟手机开着时会写入 1 或 2 GB 的临时文件。Phone Lab 在关闭手机时以及按下 **Stop** 之后会删除它们；如果某次运行以其他方式中断，则在下一次运行之前删除。它不会动其他模拟器的文件。

## 触摸如何知道该点哪里

游戏的测试副本多了一个自动加载脚本 `addons/phonelab/agent.gd`。收到请求时，它会把按钮、文字和 3D 物体的位置写入游戏的一个私有文件，Phone Lab 再通过 `adb` 读取。触摸不是在游戏内部模拟的：它们来自 Android，所以与手指走的是同一条路径。

这个助手只会加入 `.phonelab/copies` 中的项目副本。你的项目不会被改动；万一助手进入了发布版本，它也会自行移除。
