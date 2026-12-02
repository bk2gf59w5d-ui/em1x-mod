# 安装与回滚

## 前提

- 相机：OM-D E-M1X（型号码 134）
- 基础固件：官方 **v2.4**（`OLY_E_134_2400_0000_0000.BIN`）
- 一张 **FAT32** SD 卡（≤32 GB 最稳；SDXC 大卡可能被相机拒绝）
- 满电电池

## 生成 Stage13

从 Release 下载 Stage13 Builder 并解压，运行：

```powershell
.\build-stage13.ps1
```

或：

```cmd
build-stage13.cmd
```

生成器会从 OM 官方服务器下载 E-M1X v2.4，并生成 `out\E1349999.BIN`。

## 生成基础 video_fcs 版本

```bash
python scripts/download_fw.py E134
python scripts/make_patched_fw.py OLY_E_134_2400_0000_0000.BIN E1349999.BIN video_fcs
python scripts/verify_bin.py E1349999.BIN
```

`verify_bin.py` 应输出 `8/8 checksum OK` 以及两个补丁点匹配。

## 刷机

1. 相机**完全关机**。
2. 在卡根目录建大写 `DCOLYMP`，把 `E1349999.BIN` 放进去。
3. 卡插入**卡槽 1**（UHS-II）。
4. **按住 OK 键**，然后开机，保持 2–3 秒再松开。
5. 屏幕黑、机身正面橙色 LED 常亮 = 正在刷写（约 2–4 分钟）。
   **绝不能断电、拔卡或关机。**
6. LED 快速闪烁 = 完成。关机 → 正常开机。
7. 在相机菜单里格式化 SD 卡后再使用。

## 验证

- 设置菜单显示固件版本 **2.4**（修改版不会改版本号）。
- 视频：4K/FHD 可超过 30 分钟（仍受 2 GB 分片 / 5 MOV 文件限制）。
- 景深合成：装非 Pro 镜头（如松下镜头）测试是否可用。

## 回滚

用官方 v2.4 固件按同样流程刷回：

1. 把官方 `OLY_E_134_2400_0000_0000.BIN` 改名 `E1349999.BIN`；
2. 放入 `DCOLYMP`，按住 OK 开机；
3. LED 快速闪烁后完成。

建议构建前把官方 BIN 备份到另一张卡或电脑。

## 常见问题

- **按 OK 开机没反应**：卡不是 FAT32 / 文件名或目录不对 / 电池不足 / 插错卡槽。
- **相机提示卡不能用**：多为 SDXC 大卡被格成 FAT32，换 ≤32 GB SDHC 卡。
- **刷完异常**：立即用官方固件刷回；若无法进入刷机模式，尝试满电电池与卡槽 2。
