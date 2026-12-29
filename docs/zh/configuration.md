# 设置

[English](../configuration.md) · [Italiano](../it/configuration.md) · [Deutsch](../de/configuration.md) · [Français](../fr/configuration.md) · [Español](../es/configuration.md) · [Português](../pt/configuration.md) · [हिन्दी](../hi/configuration.md) · **简体中文** · [日本語](../ja/configuration.md)

文件 `phonelab.toml` 位于游戏文件夹中，应当加入 git。旁边的 `phonelab.local.toml` 用于与你的电脑有关的内容：它的设置项相同，优先于前者，并且不应加入 git。所有设置都是可选的。

```toml
languages = ["en"]                          # 第一个是在手机上使用的语言
scenes = "tests/phonelab/scenes.gd"         # 画面列表
reference = "tests/phonelab/reference"      # 用来比较的参考：请加入 git
results = ".phonelab"                       # 测试写入的内容：不要加入 git
orientation = "auto"                        # 或 "portrait"、"landscape"；auto 会读取项目设置
godot = ""                                  # Godot 程序；也可以用环境变量 GODOT 或 --godot

# 手机规格。如果没有写任何 [[format]]，则有 4 种：1080x2400、1080x2340、1080x2220 和 720x1600。
[[format]]
name = "1080x2400"
width = 1080
height = 2400
density = 420

[desktop]
jobs = 0                    # 同时运行多少个游戏副本；0 表示自动决定
timeout = 240               # 秒
picture_scale = 0.5         # 图片以一半大小保存
color_tolerance = 14        # 不超过此值（0-255）的颜色差异不算
changed_part = 0.0001       # 图片中必须有多大部分发生变化
moved_object = 0.01         # 3D 物体：移动多远才报告，以屏幕的比例表示
work_growth = 1.25          # 图形工作量：1.25 表示增加四分之一时报告

[frames]
against = ""                # 没有给出 --against 时使用的旧版本
median_growth = 1.2         # 普通帧：1.2 表示增加 20% 时报告
worst_growth = 1.4          # 最差帧：1.4 表示增加 40% 时报告

[phone]
tests = "tests/phonelab/phone_tests.py"
builtin = ["launch", "screens", "resume", "idle", "smoothness"]
cameras = ["left", "middle", "right"]       # 要尝试的屏幕摄像头；[] 表示都不尝试
preset = "Android"          # “项目 > 导出”中预设的名称
avd = ""                    # 模拟手机；留空则使用第一个
sdk = ""                    # Android SDK；也可以用环境变量 ANDROID_HOME
port = 5580                 # 偶数：测试用的模拟手机是 emulator-5580
temporary = ""              # 它开着时写入 1 或 2 GB 的位置；留空则使用电脑的临时文件夹
gpu = "host"                # 没有显卡的电脑请用 "swiftshader_indirect"
window = false              # true 会显示模拟手机
exclude = []                # 测试副本不需要的文件夹，例如 ["videos", "store/*"]
build_timeout = 900         # 秒
color_tolerance = 60        # 与 [desktop] 中相同
changed_part = 0.01         # 与 [desktop] 中相同
idle_seconds = 6            # idle 测试测量多长时间
max_idle_fps = 0            # 0 表示只在摘要中写出数字
against = ""                # 没有给出 --against 时使用的旧版本
mean_growth = 1.3           # 平均帧间隔：1.3 表示增加 30% 时报告
slow_growth = 1.6           # 最慢的帧间隔：1.6 表示增加 60% 时报告
```

<a id="ads"></a>

## 广告、服务器和其他不能使用真实数据的东西

测试副本会多次打开你的游戏。如果游戏有广告，就必须使用测试广告：点击自己的真实广告可能导致账号被停用。`[[phone.replace]]` 会在构建之前修改**副本**中的一个文件；如果某段文字仍然存在于完成的测试副本中，`forbidden` 会停止一切。

```toml
[phone]
forbidden = ["ca-app-pub-1234567890123456"]      # 你真实的 AdMob 账号

[[phone.replace]]
file = "scripts/ads.gd"
find = 'const USE_REAL_ADS := true'              # 正则表达式
with = 'const USE_REAL_ADS := false'
```

如果文件中找不到 `find`，Phone Lab 就会停止，这样改了名称也不会悄悄地让真实广告回来。

## 构建环境

```toml
[phone.env]
JAVA_TOOL_OPTIONS = "-Xmx4g"
```

导出测试副本时，会加入 `[phone.env]` 下的变量。
