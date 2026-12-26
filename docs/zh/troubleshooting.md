# 出现问题时

[English](../troubleshooting.md) · [Italiano](../it/troubleshooting.md) · [Deutsch](../de/troubleshooting.md) · [Français](../fr/troubleshooting.md) · [Español](../es/troubleshooting.md) · [Português](../pt/troubleshooting.md) · [हिन्दी](../hi/troubleshooting.md) · **简体中文** · [日本語](../ja/troubleshooting.md)

**Check this computer** 或 `python addons/phonelab/phonelab.py doctor` 会说明缺少什么。日志在 `.phonelab` 中。

**面板提示 Phone Lab 没有启动（“Phone Lab did not start”）。** 缺少 Python 或 Pillow，或者 Godot 找不到 Python。请在“编辑器 > 编辑器设置 > Phone Lab > Python”中填写 Python 程序的完整路径。

**面板测试的是上次修改之前的游戏。** 测试读取的是磁盘上的文件：请先保存场景和脚本。

**找不到 Godot。** 这只会在终端中发生：面板使用它所在的 Godot。请设置环境变量 `GODOT`，或在 `phonelab.local.toml` 中写入 `godot = "C:/path/to/Godot.exe"`。在 Windows 上会自动使用它旁边的 `_console.exe`，因为另一个程序不会输出消息。

**测试副本没有构建成功。** 请阅读 `.phonelab/phone/build.txt`。通常是缺少导出模板（编辑器 > 管理导出模板），或者“编辑器 > 编辑器设置 > 导出 > Android”中没有填写 Java 或 Android SDK 的路径。请先确认你能够从 Godot 导出游戏。

**模拟手机无法启动。** 请阅读 `.phonelab/phone/emulator.txt`。必须在 BIOS 中开启虚拟化（通常叫“SVM Mode”或“Intel VT-x”）。如果同一个模拟手机已在 Android Studio 中打开，请将其关闭。它还需要磁盘上有几 GB 的可用空间。

**手机上的图片是黑的。** 模拟器无法重新读取游戏第一次保存的着色器。Phone Lab 会在打开游戏之前删除它们。如果仍然出现，请尝试 `gpu = "swiftshader_indirect"`。

**手机测试报告了并不存在的错误。** 模拟手机需要电脑处于空闲状态。如果同时运行其他繁重的程序，它会降到每秒只有几帧，并且会丢失触摸。请不要同时运行 `screens` 和 `phone`。

**在另一台电脑上图片发生变化。** 不同的显卡绘制边缘的方式略有不同。请在运行测试的电脑上制作参考图片，或者调高 `color_tolerance` 和 `changed_part`。手机的参考图片还取决于 Android 的版本。

**某张图片每次运行都会变化。** 该画面中有随机内容，或者使用了时钟。请参阅[画面列表](scenes.md)中的建议。

**自动加载节点绘制的内容不在图片中。** 在电脑上，游戏在自己的视口中运行，而自动加载节点在视口之外。手机上的测试则能看到它们。

**`missing translation` 什么也没找到。** 它适用于 `.po` 文件和保留键列表的 `Translation` 资源。从 `.csv` 导入的翻译默认是压缩的，不保留键列表：请在“导入”选项卡中关闭压缩。
