# 杀戮尖塔 2 · 竖屏试玩版

非官方项目，支持六职业、三幕和 A0 至 A10。游戏名称、素材及原版程序归相应权利人所有。

## Android 安装

从 [v1.0.3 发布页](https://github.com/Chinaolt/sts2-portrait/releases/tag/v1.0.3) 下载 **Portrait-v1.0.3-Android.apk**。请保留原存档，安装前核对文件的 SHA-256。

`81e3e08dfabde7a544688dc056c8b2a363336179c68876c00610b4cbed737b11`

本版增加敌我战斗音效，可在设置里调节音量。部分动作使用通用采样。详见[更新日志](CHANGELOG.md)。

## 源码结构

- `CardCheck.cs` 对接战斗逻辑，`game.js` 和 `base.html` 负责竖屏交互。
- `assemble.py` 组装前端，`wasm.py` 构建移动端战斗桥接，`build_apk.py` 打包和签名。
- `Mobile/` 包含 Android 外壳和清单。

仓库保存对应版本的项目源码，不含原版资源包、游戏 DLL、生成的贴图与音效、开发工具链或私有签名材料。自行构建需另行准备这些依赖并调整脚本中的本地路径。使用自己的密钥签名时无法直接覆盖本发布包。
