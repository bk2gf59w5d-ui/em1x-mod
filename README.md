[![Release](https://img.shields.io/github/v/release/bk2gf59w5d-ui/em1x-mod?display_name=tag&sort=semver)](https://github.com/bk2gf59w5d-ui/em1x-mod/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/)

# OM-D E-M1X Stage13 自定义固件

> 非官方社区项目，与 OM Digital Solutions 无关。修改固件存在无法开机、
> 功能异常和数据损失风险，详见 [DISCLAIMER.md](DISCLAIMER.md)。

Stage13 基于官方 **E-M1X v2.4** 构建，把六套自定义 LOOK、视频限时解除和
景深合成镜头白名单解除合并到同一个 `E1349999.BIN`。

## 下载

完整固件作为 GitHub Release 附件发布：

**[下载 E1349999.BIN](https://github.com/bk2gf59w5d-ui/em1x-mod/releases/download/v2.0.0/E1349999.BIN)**

文件超过 GitHub 普通 Git 仓库的 100 MB 单文件限制，因此不放入源码历史。
下载后可直接用于 SD 卡刷机，也可重命名为 `E1349999.BIN`。

## 固件信息

| 项目 | 值 |
|---|---|
| 相机 | OM-D E-M1X，型号代码 `1340` |
| 基础固件 | 官方 v2.4，`OLY_E_134_2400_0000_0000.BIN` |
| 显示版本 | `2.4`，修改版不提升菜单版本号 |
| 更新文件名 | `E1349999.BIN` |
| 文件大小 | 126,222,368 字节 |
| SHA-256 | `1AA9812CC8D041EBEE0106E48C37BEF7F42582FA1E1CD319D86449F18218B96E` |
| 官方 v2.4 SHA-256 | `275995EC4CBE58FC40D0A54F670FD4308E2261584FA4C0B1089206A4250CB712` |
| 容器校验 | 8/8 块通过 |
| 差异范围 | 仅主代码块；793 字节、116 段差异 |

## 包含内容

### 六套自定义 LOOK

- Astia
- Portra 400
- Classic Neg
- Eterna
- Polaroid
- Cross Proc.

这些 LOOK 通过修改版中的自定义影像数据提供，不新增官方固件原本不存在的影像
模式枚举。实际显示名称和行为可能受相机中的自定义设置、语言和固件状态影响。

### 视频 29:59 限时解除

`_get_limits` 中的 1740 秒限制被改为大值，使 4K/FHD 录像可超过 29 分 59 秒。
相机仍会按原设计以约 2 GB 分片，最多生成 5 个连续 MOV 文件；这不是无限单文件录制。

### 景深合成镜头白名单解除

景深合成时的镜头白名单分支被强制通过，可尝试让更多 AF 镜头启用机身景深
合成。该功能属于实验性修改，非原厂支持组合可能出现对焦步进、合成失败或画面
异常。

## 不包含的功能

本固件**没有也不能提供机内 4:2:2 10-bit 录像**。

E-M1X 的普通录像链路使用 H.264 8-bit 4:2:0；主固件中没有 OM-1 系列的 HEVC、
H.265 或 10-bit 视频编码路径。修改 SPS、提高 Level 或改显示码率不会产生真实的
10-bit 4:2:2 数据。需要高动态范围素材时应使用官方 HDMI RAW 外录方案。

其他限制：

- 不增加 4K 50/60p。
- 不移植 OM-1 的 AI 主体识别。
- 不保证所有第三方镜头支持景深合成。
- 不解除一次录制最多 5 个 MOV 分片的限制。

## 刷机步骤

1. 准备一张 FAT32/VFAT SDHC 卡，建议不超过 32 GB；
2. 在卡根目录建立大写目录 `DCOLYMP`；
3. 把下载的固件改名为 `E1349999.BIN` 并放入 `DCOLYMP`；
4. 相机完全关机，电池电量充足，卡插入**卡槽 1**；
5. **按住 OK 键**再开机；
6. 屏幕黑屏、机身橙色 LED 常亮表示正在写入；
7. 等待 LED 快速闪烁，期间绝不能断电、拔卡或关机；
8. 完成后关机，再正常开机；确认版本和功能后按需要格式化 SD 卡。

详细说明：[docs/INSTALL.md](docs/INSTALL.md)。

## 回滚

下载 OM 官方 E-M1X v2.4 固件，将其改名为 `E1349999.BIN`，用相同流程刷回。
建议刷机前把官方 v2.4 固件保存在电脑和另一张 SD 卡上。

## 验证范围

- Stage13 的 8 个容器块全部通过校验和；
- 当前发布文件 SHA-256 与上表一致；
- 视频限时与景深合成补丁点匹配；
- 该文件已在 OM-Emu 的 E-M1X 模型中加载，完成基础启动、拍摄、回放和菜单会话。

模拟器不能验证真实传感器、硬件编码器、录像质量、发热和长期稳定性。刷机前请
确认文件哈希，并准备好官方恢复固件。

更完整的结构记录见 [docs/VERIFICATION.md](docs/VERIFICATION.md)。

## 从官方固件构建基础补丁

仓库中的脚本仍可复现 v1 的视频和景深补丁：

```bash
python scripts/download_fw.py E134
python scripts/make_patched_fw.py OLY_E_134_2400_0000_0000.BIN E1349999.BIN video_fcs
python scripts/verify_bin.py E1349999.BIN --fcs
```

该脚本生成的是基础 `video_fcs` 版本，不包含 Stage13 的六套 LOOK。Stage13
的完整产物以上面的 Release 附件为准。

## 致谢

- mu-43 论坛《Modified firmware looking for users》的 ABel、PhotoDmiK、r8n、mmasee 等
- 43rumors 对修改固件项目的整理
- `oly_fw_tools` 的解包与校验和算法
- OM-Emu 的 E-M1X 研究模型

## License

仓库中的脚本和原创文档采用 MIT License。相机固件及其衍生内容版权归原权利人，
本项目与 OM Digital Solutions 无关联，也不提供任何担保。

---

## English summary

Stage13 is an unofficial build based on the official OM-D E-M1X firmware v2.4.
It combines six custom LOOKs, the video recording-time limit patch and the
focus-stacking lens-whitelist patch. The full 126 MB firmware is distributed as
a GitHub Release asset. It does not provide internal 4:2:2 10-bit recording.
Flashing modified firmware is irreversible unless you keep a recovery image.
