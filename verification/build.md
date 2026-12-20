# 从源码重建 0.3.2

使用标签 `v0.3.2-ck3-1.21.2-player`，在仓库根目录运行：

```console
python -B build.py --out dist --verify
python -B verification/check.py dist
```

`dist` 必须是空目录。生成的 ZIP 包含 57 项，顶层是 `wzsy_yanxue.mod` 与模组目录。打包使用 CPython 3.13.3 / zlib 1.3.1；不同压缩库可能产生不同 ZIP 字节。源码与安装包逐项校验不等同于游戏内验收。

- 文件：`ck3-by-god-alone-toolkit-v0.3.2-ck3-1.21.2-player.zip`（291,083 字节）
- SHA-256：`8dd122d92a6af077cbede4cb382ab0824b3fecfe02d0b9e6193d9d6297d05aad`

[本次实测](README.md) · [构建记录](build.json) · [打包参数](../release.json)
