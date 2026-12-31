# 杀戮尖塔 2 · 竖屏试玩版

非官方项目，支持六职业、三幕和 A0 至 A10。游戏名称、素材及原版程序归相应权利人所有。

## Android 安装

从 [v1.0.4 发布页](https://github.com/Chinaolt/sts2-portrait/releases/tag/v1.0.4) 下载 **Portrait-v1.0.4-Android.apk**。请保留原存档，安装前核对文件的 SHA-256。

`d23efef68232eebb0d5c961ffa2163abe95046b3c3278f58b810fb30e65bd88b`

本版调整战斗选牌顺序、跨幕任务与事件界面，补充偷窃草蜢机制及实验体阶段立绘。详见[更新日志](CHANGELOG.md)。

## 源码结构

- `CardCheck.cs` 对接战斗逻辑，`game.js` 和 `base.html` 负责竖屏交互。
- `assemble.py` 组装前端，`wasm.py` 构建移动端战斗桥接，`build_apk.py` 打包和签名。
- `Mobile/` 包含 Android 外壳和清单。

仓库保存对应版本的项目源码，不含原版资源包、游戏 DLL、生成的贴图与音效、开发工具链或私有签名材料。自行构建需另行准备这些依赖并调整脚本中的本地路径。使用自己的密钥签名时无法直接覆盖本发布包。
