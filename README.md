# 太阳系序章 · 太阳

一部 65 秒的中文竖屏科普短片。镜头从太阳核心出发，跟随阳光来到地球，最后选中下一集的水星。

[下载完整视频 · Qwen 标准普通话男声版](./太阳系序章-Qwen标准普通话男声版.mp4)

[查看 Qwen Studio 参数、配音脚本和原始旁白](./qwen-voice)

[下载原声音版](./太阳系序章-65秒-地球新版.mp4)

| 时间 | 分段 |
|---|---|
| 00–10 秒 | [选中太阳](./太阳序章-开头10秒-v2.mp4) |
| 10–20 秒 | [窗台上的阳光](./太阳序章-第10至20秒.mp4) |
| 20–34 秒 | [太阳核心与核聚变](./太阳序章-第20至34秒-剖面新版.mp4) |
| 34–46 秒 | [光离开太阳](./太阳序章-第34至46秒.mp4) |
| 46–56 秒 | [阳光抵达地球](./太阳序章-第46至56秒-地球新版.mp4) |
| 56–65 秒 | [下一站，水星](./太阳序章-第56至65秒.mp4) |

## 制作与素材

项目使用 Python、NumPy、Pillow 和 FFmpeg 生成竖屏画面和音频。原制作环境为 Windows，字幕使用系统字体。将 FFmpeg 加入 PATH 后，可按时间顺序运行分段脚本。窗台场景由 Blender 生成，仓库提供已渲染的窗台序列。片中太阳内部、水星地表和粒子动画均为程序化示意。

地球镜头使用 Three.js、Puppeteer 和阿波罗 17 号地球照片。运行 npm ci --prefix .threejs-earth-renderer 后，依次运行 python earth-arrival/render.py 和 python earth_arrival_edit.py。可通过 CHROME_PATH 指定本机 Chrome。原始第 46–56 秒视频作为合成输入随附。

太阳观测纹理来自 [NASA SDO / AIA](https://sdo.gsfc.nasa.gov/)，地球照片来自 [NASA 阿波罗 17 号任务](https://commons.wikimedia.org/wiki/File:The_Earth_seen_from_Apollo_17.jpg)。地球逐帧导出流程改编自 [vibe-motion/skills](https://github.com/vibe-motion/skills/tree/main/threejs-earth-render)，Three.js 授权见 [LICENSE](./earth-arrival/LICENSE)。


