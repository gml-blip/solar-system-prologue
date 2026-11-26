# Qwen Studio 普通话男声

本目录附有成片使用的 14 句 WAV 原始旁白、试听片段、Qwen Studio 生成脚本和混音脚本。

| 参数 | 本片设置 |
|---|---|
| 服务地址 | `http://127.0.0.1:7860` |
| 音色设计模型 | `Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign` |
| 音色名称 | 太阳系科普旁白·标准普通话男声 |
| 旁白合成模型 | `Qwen/Qwen3-TTS-12Hz-1.7B-Base` |
| 语言 | `Chinese` |
| 逐句合成种子 | `1729` |
| 输出格式与语速 | WAV，合成原速 |
| 混音输出 | 48 kHz 立体声，成片音轨为 AAC 256 kbps |

**音色设计提示词**

> 一位三十岁的男性科普纪录片旁白，使用标准普通话，接近中央广播电视台的标准字音，但用自然谈话的语气。没有地域口音，不加儿化，不拖长尾音，平翘舌与前后鼻音准确。中等偏从容的语速，短句连贯，数字和科学术语清晰。

**音色设计参考文案**

> 太阳是离地球最近的恒星。落在窗台上的阳光，大约八分二十秒前就离开了太阳。它的核心温度约为一千五百万摄氏度。

在仓库根目录运行 `python qwen-voice/mix-mandarin.py`，即可使用提交中的 WAV 重新混音。混音需要 Python、NumPy、Pillow 和 PATH 中的 FFmpeg。每句文案见 `generate-mandarin.py`，各句进入的秒数见 `mix-mandarin.py` 中的 `segments`。

如需在本地 Studio 中重新生成音色和配音，可将现有 WAV 备份到其他目录，再运行 `python qwen-voice/generate-mandarin.py`。脚本会在本地 Studio 创建音色并保存音色 ID。种子用于逐句合成，初次音色设计使用 Studio 默认设置。要复现本片所用的旁白，请直接使用仓库中的原始 WAV。

[Qwen Studio 官方 API 文档](https://github.com/hangry-labs/faster-qwen3-tts-studio/blob/main/docs/API.md)
