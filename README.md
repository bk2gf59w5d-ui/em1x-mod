[![Release](https://img.shields.io/github/v/release/bk2gf59w5d-ui/em1x-mod?display_name=tag&sort=semver)](https://github.com/bk2gf59w5d-ui/em1x-mod/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/)

# OM-D E-M1X Stage13 固件研究记录

> 非官方社区项目，与 OM Digital Solutions 无关。修改固件存在无法开机、
> 功能异常和数据损失风险，详见 [DISCLAIMER.md](DISCLAIMER.md)。

Stage13 是基于官方 **E-M1X v2.4** 的本地研究构建，把六套自定义 LOOK、视频
限时解除和景深合成镜头白名单解除合并到一起。**本仓库不包含、也不重新分发
完整的官方或修改后固件二进制。**

## 下载 Stage13 Builder

- [Windows 单文件生成器](https://github.com/bk2gf59w5d-ui/em1x-mod/releases/download/v2.1.0/EM1X-Stage13-Builder.exe)
  （9,522,015 字节，SHA-256 `5DCDEF19D3129445A82A4755450CDCCD31BFAF1B0AB8C0C884604B4F21D66490`）
- [源码与补丁包](https://github.com/bk2gf59w5d-ui/em1x-mod/releases/download/v2.1.0/EM1X-Stage13-Builder-v2.1.0.zip)

两个附件都不包含任何 `BIN` 固件。Windows 单文件生成器只包含 Python 运行时、
生成脚本和 8.8 KB 的 Stage13 补丁清单，因此体积约 9.5 MB，而不是 126 MB。

## QLUT048 + 3:2 XPan（v2.3.0）

Release v2.3.0 提供 Stage13 → QLUT048 + 3:2 XPan 的差分补丁，不包含完整
固件。相机已确认：

- 将 **`Q-LUT`** 绑定到自定义按键；
- 短按按键开启/关闭 QLUT；
- 按住按键并拨盘选择 Q1–Q8；
- 当前槽位显示在拍照界面左下角、画面模式上方；
- Vivid、Nature、Muted、Portrait 下 Q1–Q8 输出正常。

补丁还包含 E-M1X QLUT 状态持久化、上一代颗粒引擎，以及 3:2 菜单映射到
隐藏 XPan ID8 的 65:24 几何。

用法：

```powershell
python scripts\make_stage13.py --download out\E1349999.BIN
python scripts\apply_qlut048_3to2_xpan.py out\E1349999.BIN out\E1349999_QLUT048.BIN
```

`QLU40.BIN` 与 `QLU41.BIN` 放在 SD 卡根目录。详细说明：
[docs/QLUT048_3TO2_XPAN.md](docs/QLUT048_3TO2_XPAN.md)。

## 获取方式与边界

相机固件属于厂商的受版权保护软件。请通过 OM Digital Solutions 的官方更新
工具获取原厂固件，并自行判断所在地法律及软件许可协议是否允许修改。

Release 提供 **Stage13 Builder**，不包含完整相机固件：

- 从 OM 官方服务器下载 E-M1X v2.4；
- 校验官方固件 SHA-256；
- 应用 Stage13 的 793 字节变化；
- 本地生成并验证 `E1349999.BIN`；
- 输出 `DCOLYMP` 刷机文件；
- 不向 GitHub 上传生成后的固件。

仓库同时提供：

- `video_fcs` 基础补丁的构建和校验脚本；
- Stage13 的结构记录、构建指纹和验证结果；
- 固件容器、校验和与补丁位置的逆向研究笔记。

本仓库不提供 Stage13 或官方固件的第三方镜像。

## 快速生成

下载 `EM1X-Stage13-Builder-v2.1.0.zip`，解压后：

- Windows：双击 `build-stage13.cmd`；
- PowerShell：运行 `.\build-stage13.ps1`；
- 已下载官方固件：

```powershell
python scripts\make_stage13.py OLY_E_134_2400_0000_0000.BIN out\E1349999.BIN
```

- 未下载官方固件：

```powershell
python scripts\make_stage13.py --download out\E1349999.BIN
```

Windows 用户也可以直接运行 `EM1X-Stage13-Builder.exe`。程序会从 OM 官方
服务器下载 v2.4、校验官方 SHA-256、在本地生成固件，并在输出后再次校验
Stage13 SHA-256。

生成成功应显示：

```text
SHA256: 1aa9812cc8d041ebee0106e48c37bef7f42582fa1e1cd319d86449f18218b96e
8/8 block checksums verified
Stage13 generation: PASS
```

## Stage13 研究构建指纹

| 项目 | 值 |
|---|---|
| 相机 | OM-D E-M1X，型号代码 `1340` |
| 基础固件 | 官方 v2.4，`OLY_E_134_2400_0000_0000.BIN` |
| 显示版本 | `2.4`，修改版不提升菜单版本号 |
| 本地研究文件名 | `E1349999.BIN`（不随仓库分发） |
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

## E-M1X 卡刷流程

修改固件可能导致无法开机、功能异常或数据损失。确认你已经生成本地测试镜像、
核对 SHA-256，并保留官方恢复固件。

### 1. 准备 SD 卡

1. 使用一张容量**小于 32 GB**的 SDHC 卡；
2. 先把空卡插入 E-M1X；
3. 在相机菜单中执行 **格式化**，让相机自己建立正确的文件系统；
4. 相机完全关机、拔下电池，再取出 SD 卡。

不要把其他相机或电脑格式化的卡直接拿来刷机，也不要使用容量超过 32 GB 的卡。

### 2. 复制固件

通过读卡器连接电脑，在 SD 卡根目录建立以下结构和大小写：

```text
SD 卡根目录/
└── DCOLYMP/
    └── E1349999.BIN
```

- 文件夹名必须是全大写 **`DCOLYMP`**；
- 文件名必须是全大写 **`E1349999.BIN`**；
- 不要把 `DCOLYMP` 再套入其他文件夹；
- 写完后安全弹出读卡器。

### 3. 进入刷机模式

1. 确认相机已经关机，电池已经取下；
2. 把装有 `DCOLYMP/E1349999.BIN` 的 SD 卡插入**卡槽 1**；
3. 把相机电源拨杆拨到 **ON**；
4. 保持相机无电池状态，按住 **AEL/AFL** 键；
5. 在不松开 AEL/AFL 键的情况下插入满电电池；
6. 锁紧电池仓；
7. 松开 **AEL/AFL** 键。

操作正确时，相机前端的对焦辅助灯会亮起并保持常亮。

### 4. 等待完成

1. 对焦辅助灯常亮表示正在写入固件；
2. 等待数分钟，期间绝不能拔卡、拔电池、断电或关机；
3. 对焦辅助灯开始**闪烁**，表示刷机完成；
4. 关闭相机，取出 SD 卡；
5. 正常装入电池并开机检查。

如果没有出现前端对焦辅助灯常亮，立即停止操作，重新检查卡容量、`DCOLYMP`
大小写、`E1349999.BIN` 文件名和电池安装时序。

详细说明：[docs/INSTALL.md](docs/INSTALL.md)。

## 回滚

如需恢复，请使用 OM 官方 E-M1X v2.4 固件。将官方固件命名为
`E1349999.BIN`，放入 `DCOLYMP`，再按上面的 AEL/AFL 卡刷流程写回。

## 验证范围

- Stage13 的 8 个容器块全部通过校验和；
- 上述本地研究构建的 SHA-256 与记录一致；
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

该脚本生成的是基础 `video_fcs` 版本，不包含 Stage13 的六套 LOOK。仓库目前
不提供 Stage13 的完整构建产物。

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

Stage13 is an unofficial research build based on the official OM-D E-M1X
firmware v2.4. It combines six custom LOOKs, the video recording-time limit
patch and the focus-stacking lens-whitelist patch. Complete firmware binaries
are not redistributed by this repository. It does not provide internal 4:2:2
10-bit recording. Flashing modified firmware is irreversible unless you keep a
recovery image.
