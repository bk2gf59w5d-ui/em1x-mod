[![Release](https://img.shields.io/github/v/release/bk2gf59w5d-ui/em1x-mod?display_name=tag&sort=semver)](https://github.com/bk2gf59w5d-ui/em1x-mod/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/)

# E-M1X v2.4 自定义固件补丁（视频限时 + 景深合成）

> 非官方项目，与 OM Digital Solutions 无关。刷机有风险，详见 [DISCLAIMER.md](DISCLAIMER.md)。

本项目提供**构建脚本**，在本机下载 OM 官方 E-M1X v2.4 固件并打补丁，生成可刷机的 `E1349999.BIN`。
仓库**不包含**官方或修改后的固件二进制（版权 + GitHub 100 MB 单文件限制）。

## 功能

| 补丁 | 效果 | 状态 |
|---|---|---|
| 视频限时 | `_get_limits` 中 1740 秒（29:59）→ `0x70707070` 秒，等同解除；实际仍受 2 GB 分片 / 5 个 MOV 文件限制 | 移植自社区实测的 E-M1 II v3.6 补丁 |
| 景深合成 | 镜头白名单检查恒通过，任意 AF 镜头可用机身景深合成 | 实验性，未在 E-M1X 实机验证 |

## 快速开始

```bash
# 1) 下载官方 E-M1X v2.4 固件（约 126 MB）
python scripts/download_fw.py E134

# 2) 生成修改版（video 或 video_fcs）
python scripts/make_patched_fw.py OLY_E_134_2400_0000_0000.BIN E1349999.BIN video_fcs

# 3) 验证结构、校验和与补丁点
python scripts/verify_bin.py E1349999.BIN
```

Windows 用户也可以直接运行：

```powershell
.\build.ps1            # 默认 video_fcs
.\build.ps1 -Mode video
```

## 刷机

1. FAT32 卡（≤32 GB 最稳），根目录建 `DCOLYMP`；
2. 把 `E1349999.BIN` 放进 `DCOLYMP`；
3. 相机满电、关机，卡插**卡槽 1**；
4. **按住 OK 键**开机，橙色 LED 常亮 → 快速闪烁完成（约 2–4 分钟），中途绝不断电；
5. 关机 → 正常开机 → 相机内格式化卡。

详细步骤与回滚：[docs/INSTALL.md](docs/INSTALL.md)。

## 验证记录

- 官方 v2.4：`OLY_E_134_2400_0000_0000.BIN`，SHA-256 `275995ec4cbe58fc40d0a54f670fd4308e2261584fa4c0b1089206a4250cb712`
- video_fcs 版：SHA-256 `940e87193d29aed768767beda29d4ef91fdc9afcd455476131428f3beedff7c3`
- 8/8 块校验和通过；主代码仅 10 字节变化（8 视频 + 2 景深）+ 块校验和
- 详见 [docs/VERIFICATION.md](docs/VERIFICATION.md)

## 补丁位置（解包后主代码）

| 偏移 | 原字节 | 新字节 | 说明 |
|---|---|---|---|
| `0x33E3C8` | `C8 09` | `C8 04` | mode 4 分支改到大值路径 |
| `0x33E3CC` | `2C CC 06 CA 05 2C 20 1C` | `FC CC 70 70 70 70 CB CB` | `mov 1740` → `mov 0x70707070` |
| `0x68BEB2` | `C9 04` | `CB CB` | 景深合成白名单检查 |

## 致谢

- mu-43 论坛《Modified firmware looking for users》的 ABel、PhotoDmiK、r8n、mmasee 等
- 43rumors 对破解项目的整理
- `oly_fw_tools`（解包/校验和算法参考）

## License

脚本采用 MIT（见 [LICENSE](LICENSE)）。相机固件版权归 OM Digital Solutions 所有，本仓库不分发固件。

---

## English summary

Unofficial patch builder for the OM-D E-M1X (firmware v2.4). It downloads the official firmware
from OM's server, removes the 29:59 video limit and disables the focus-stacking lens whitelist,
recomputes block checksums and writes `E1349999.BIN` for the SD-card update procedure.
No firmware binaries are redistributed. Use at your own risk.
