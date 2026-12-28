# 线上客户端对齐记录（live-v1.51.0）

本分支对应本地正在使用的 MuMain v1.51.0 中文整合版的**上游基线**，未修改任何 MuMain 源码。

## 版本基线

| 项 | 值 |
|---|---|
| 上游 tag | `v1.51.0` = `87d5465d3fffad44f4e4448d0df014809019803d`（发布于 2026-12-02） |
| 官方运行包 | `MuMain-windows-native-x64-release-editor-off-no-data.tar.gz`（430,905,553 字节） |
| 官方资源包 | `data.tar.gz`（480,617,305 字节，Data/ 下约 1.3 万文件） |
| 本地整合版 | `release-version.txt = v1.51.0`，`%APPDATA%\MuMain\client-eaee040c\config.ini` 中 `[LOGIN] Language=Chs`、`[UI] Locale=zh-CN` |

## 关键事实：整合版 Main.exe ≠ 上游 release 的 Main.exe

两边大小均为 36,780,544 字节，但 md5 不同，逐块比对共有 **42 处差异区间**，内容是 UTF-16LE 中文串替换英文 UI 串（例如 `0x18e6770` 处上游 `Del...` → 整合版「删除物品」）。这些中文替换**不在上游 `Game.zh-CN.resx`（仅 416 条）里**，因此从本分支源码编译得到的 `Main.exe` 是英文版，不能逐字节复现整合版二进制。

## 汉化补丁

`patch_d_menu.py` 记录了 2026-12-28 对 D 命令窗口 13 条菜单的汉化（精确 UTF-16LE 唯一匹配、中文更短补 NUL、文件大小不变）：

Command Window→命令窗口、Command (D)→互动菜单（D）、Buy→购买、Party→组队、Whisper→私聊、Guild→战盟、Alliance→联盟、Hostility guild→宣战战盟、Suspend hostilities→停战、Add Friend→添加好友、Follow→跟随、Duel→决斗、Special→特殊。`Trade` 在整合版中原本已是「交易」。

用法：`python patch_d_menu.py <path/to/Main.exe>`，运行前自动备份为 `*.before_zhcn_cmdmenu.bak`。

## 整合包相对上游 release 的额外文件（不进公开仓库）

- `Data/Local/Chs/`、`fonts/`：中文化资源与字体（Webzen 版权美术资源，不上传）
- `config.ini`、`config.ini.template`、`launcher.config`、`Start-Client.bat`、`登录器.exe`：本地化配置与启动器
- `Main.exe.before_zhcn_cmdmenu_20261228.bak`：打补丁前的整合版主程序
- `MUnique.Client.Library.dll`：客户端连接库（编译产物）

长期正道：fork 本仓库后补全 `src/Localization/Game.zh-CN.resx`（可对照 `Game.zh-TW.resx` 的 3019 条），用 `-DMU_LOCALIZATION_OVERLAY_DIR` 重新编译，避免二进制补丁在升级时丢失。

## 许可提醒

MuMain 源自泄露的 S5.2 商业客户端源码且无 LICENSE，`Data/` 为 Webzen 版权素材；本 fork 仅供私人自建服使用，请勿公开分发二进制或商业使用。
