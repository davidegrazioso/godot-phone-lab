# सेटिंग्स

[English](../configuration.md) · [Italiano](../it/configuration.md) · [Deutsch](../de/configuration.md) · [Français](../fr/configuration.md) · [Español](../es/configuration.md) · [Português](../pt/configuration.md) · **हिन्दी** · [简体中文](../zh/configuration.md) · [日本語](../ja/configuration.md)

`phonelab.toml` फ़ाइल गेम के फ़ोल्डर में होती है और git में जाती है। उसके साथ रखी `phonelab.local.toml` उन चीज़ों के लिए है जो आपके कंप्यूटर पर निर्भर करती हैं: उसमें वही सेटिंग्स होती हैं, वह पहली पर भारी पड़ती है, और उसे git से बाहर रहना चाहिए। सब कुछ वैकल्पिक है।

```toml
languages = ["en"]                          # पहली भाषा फ़ोन पर इस्तेमाल होती है
scenes = "tests/phonelab/scenes.gd"         # स्क्रीनों की सूची
reference = "tests/phonelab/reference"      # जिससे तुलना करनी है: इसे git में रखें
results = ".phonelab"                       # टेस्ट जो लिखते हैं: इसे git से बाहर रखें
orientation = "auto"                        # या "portrait", "landscape"; auto प्रोजेक्ट से पढ़ता है
godot = ""                                  # Godot प्रोग्राम; GODOT वेरिएबल या --godot से भी

# फ़ोन के आकार। कोई [[format]] न हो तो 4 होते हैं: 1080x2400, 1080x2340, 1080x2220 और 720x1600।
[[format]]
name = "1080x2400"
width = 1080
height = 2400
density = 420

[desktop]
jobs = 0                    # एक साथ गेम की कितनी कॉपियाँ; 0 ख़ुद तय करता है
timeout = 240               # सेकंड
picture_scale = 0.5         # तस्वीरें आधे आकार में रखी जाती हैं
color_tolerance = 14        # रंग में इतने तक (0-255) का फ़र्क़ नहीं गिना जाता
changed_part = 0.0001       # तस्वीर का कितना हिस्सा बदलना चाहिए
moved_object = 0.01         # 3D चीज़ें: कोई चीज़ स्क्रीन के कितने हिस्से जितनी खिसकनी चाहिए
work_growth = 1.25          # ग्राफ़िक्स का काम: 1.25 एक चौथाई की बढ़ोतरी बताता है

[frames]
against = ""                # पुराना संस्करण, जब --against न दिया हो
median_growth = 1.2         # सामान्य फ़्रेम: 1.2 का मतलब 20% ज़्यादा होने पर बताना
worst_growth = 1.4          # सबसे ख़राब फ़्रेम: 1.4 का मतलब 40% ज़्यादा होने पर बताना

[phone]
tests = "tests/phonelab/phone_tests.py"
builtin = ["launch", "screens", "resume", "idle", "smoothness"]
cameras = ["left", "middle", "right"]       # स्क्रीन के अंदर के कैमरे जो आज़माए जाते हैं; [] कोई नहीं आज़माता
preset = "Android"          # Project > Export में प्रीसेट का नाम
avd = ""                    # सिम्युलेटेड फ़ोन; ख़ाली हो तो पहला लेता है
sdk = ""                    # Android SDK; ANDROID_HOME वेरिएबल से भी
port = 5580                 # एक सम संख्या: टेस्ट का सिम्युलेटेड फ़ोन emulator-5580 है
temporary = ""              # चालू रहते समय यह 1 या 2 GB कहाँ लिखता है; ख़ाली हो तो कंप्यूटर का अस्थायी फ़ोल्डर
gpu = "host"                # बिना ग्राफ़िक्स कार्ड वाले कंप्यूटर के लिए "swiftshader_indirect"
window = false              # true सिम्युलेटेड फ़ोन को दिखाता है
exclude = []                # टेस्ट कॉपी में ग़ैर-ज़रूरी फ़ोल्डर, जैसे ["videos", "store/*"]
build_timeout = 900         # सेकंड
color_tolerance = 60        # [desktop] जैसा ही
changed_part = 0.01         # [desktop] जैसा ही
idle_seconds = 6            # idle टेस्ट कितनी देर मापता है
max_idle_fps = 0            # 0 सारांश में केवल संख्या लिखता है
against = ""                # पुराना संस्करण, जब --against न दिया हो
mean_growth = 1.3           # फ़्रेम के बीच का औसत अंतराल: 1.3 का मतलब 30% ज़्यादा होने पर बताना
slow_growth = 1.6           # सबसे धीमे अंतराल: 1.6 का मतलब 60% ज़्यादा होने पर बताना
```

<a id="ads"></a>

## विज्ञापन, सर्वर और दूसरी चीज़ें जो असली नहीं होनी चाहिए

टेस्ट कॉपी आपके गेम को कई बार खोलती है। अगर गेम में विज्ञापन हैं, तो उसे टेस्ट वाले विज्ञापन ही इस्तेमाल करने चाहिए: अपने ही असली विज्ञापनों पर क्लिक करने से आपका खाता निलंबित हो सकता है। `[[phone.replace]]` बनने से पहले **कॉपी** की एक फ़ाइल बदलता है, और `forbidden` सब कुछ रोक देता है अगर कोई टेक्स्ट तैयार टेस्ट कॉपी के अंदर अब भी मौजूद है।

```toml
[phone]
forbidden = ["ca-app-pub-1234567890123456"]      # आपका असली AdMob खाता

[[phone.replace]]
file = "scripts/ads.gd"
find = 'const USE_REAL_ADS := true'              # एक रेगुलर एक्सप्रेशन
with = 'const USE_REAL_ADS := false'
```

अगर `find` फ़ाइल में नहीं मिलता, तो Phone Lab रुक जाता है, ताकि नाम बदलने से असली विज्ञापन चुपचाप वापस न आ जाएँ।

## बिल्ड के लिए एनवायरनमेंट

```toml
[phone.env]
JAVA_TOOL_OPTIONS = "-Xmx4g"
```

टेस्ट कॉपी एक्सपोर्ट करते समय `[phone.env]` के नीचे लिखे वेरिएबल जोड़े जाते हैं।
