# 从源码重建 0.3.1

[返回项目](../README.md) · [打包参数](../release.json) · [构建记录](build.json) · [图片与记录校验表](evidence.json) · [版本差异](versions.json)

使用标签 `v0.3.1-ck3-1.21.2-player` 对应的原始文件，在仓库根目录执行下列命令。构建工具只依赖 Python 3.10 或更高版本的标准库。本次对照使用 CPython 3.13.3、zlib 1.3.1。

```console
python -B build.py --out dist --verify
python -B verification/check.py dist
```

`dist` 应为空或尚未创建。重复构建时换一个空目录即可。构建只打包 `mod/` 里的文件，保留相对路径、时间戳、文件顺序和压缩参数，写入后逐项与仓库文件比较。`--verify` 还会与预期文件清单和整个 ZIP 的 SHA-256 比较。

已下载 ZIP 时，第二条命令的参数可以直接改为保存这个文件的目录。省略目录则只检查本地源码、构建记录和实测材料。压缩库版本或换行转换可能影响整包哈希，请同时检查源码与运行环境。校验通过只证明内容与记录一致，不能代替游戏内测试。

| 文件 | 字节数 |
| --- | ---: |
| `ck3-by-god-alone-toolkit-v0.3.1-ck3-1.21.2-player.zip` | 287,444 |

**SHA-256**

```text
dd995d37ef6bf494945debdd5653781957f8b1756cfeee5a92bc954623cc96b3
```

共 53 个文件。根目录是 `wzsy_yanxue.mod` 和 `wzsy_yanxue/`。手册与仓库中的说明、实测截图和检查脚本均不进入游戏安装包。
