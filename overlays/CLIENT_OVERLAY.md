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

`patch_mix_ui.py` 记录了 2026-12-29 对合成/恢复/强化类 NPC 界面的 **137 条**简体汉化（精确 UTF-16LE 唯一匹配、中文更短补 NUL、格式符 `%ls/%d/%%/%I64d` 一致、文件大小不变）。覆盖艾达（Aida）恢复与精炼之塔、玛雅哥布林混沌合成、宝石合成/拆解、种子球组装、埃尔特/五芒星、幸运物品、强化属性与 Zen 成功率提示；例如 `Restore`→恢复、`Item inappropriate for %ls`→该物品不可用于 %ls、`Required zen: %ls(%ls)`→所需Zen：%ls(%ls)、`Assembly prediction: %ls`→合成预测：%ls、`Restoration is deleting the`→恢复将删除。

用法：`python patch_mix_ui.py [path/to/Main.exe]`（不带参数则取脚本同目录 `Main.exe`），运行前自动备份为 `*.before_zhcn_mix_*.bak`；重复运行会自动识别已打补丁并跳过。客户端目录另附 `一键汉化合成界面.bat`（占用检测 + 调用本脚本）。

`patch_full_zhcn.py` 是 2026-12-29 的**全量简体汉化**（2561 条），取代上述 137 条合成界面补丁：以 `Game.en.resx` 3225 条为全集，排除 408 条 `Game.zh-CN.resx` 已有项、196 条 exe 未唯一匹配、54 条技术标识/URL/占位符/数字等级表；其余由 Windows `LCMapStringW` 繁转简 + MU 国服术语校正（Zen→金币、Guild→战盟、Lorencia→勇者大陆、Noria→仙踪林、Atlans→亚特兰蒂斯、Dark Wizard→魔法师、檔案→文件、程式→程序、駭客→黑客等）+ 137 条合成界面人工精校 + 76 条补充人工精校（新版显示/视频调优与阴影说明、连接状态、聊天命令模板、任务/合成/商店标签）构成。与 `patch_mix_ui.py` 同样的原地 UTF-16LE 覆盖规则，格式符 `%ls/%d/%lu/%llu/%I64d/%%` 与英文侧严格一致，文件大小不变。

用法：`python patch_full_zhcn.py [path/to/Main.exe]`；客户端目录另附 `一键全面汉化.bat`（先恢复原始基线备份再打全量补丁）。另：`config.ini` 的 `[UI] Font=Noto Sans SC` 修复了旧 GDI 文本管线（商店/技能栏/顶部公告）中文方框问题，须重开客户端生效。

## 数据文件补丁（2026-12-29 第二批）

`patch_skill_names_utf8.py`：修复底部技能栏/技能列表中文显示为方框。根因不是字体而是编码——`Data/Local/Chs/skill_chs.bmd`（650 条 × 88 字节 + 4 字节校验，每条记录独立 BuxConvert 轮转 XOR 密钥 `0xFC,0xCF,0xAB`，校验 `GenerateCheckSum2(buf, 0x5A18)`）里技能名是 GBK，而 v1.51.0 的 `CopySkillAttributeFromSource` 用 `CMultiLanguage::ConvertFromUtf8`（`CP_UTF8`）解码，GBK 字节不是合法 UTF-8 就退化成替换符 → 方框。补丁逐条把 `Name`（`char[32]`，偏移 0）由 GBK 转 UTF-8 并重算校验和：399 条变更、0 条跳过、最长 30 字节（`最小魔法攻击力/诅咒力提高`→`最小魔攻/诅咒力提高` 等 2 条超 31 字节的做了缩短），文件大小仍为 57,204 字节。用法：`python patch_skill_names_utf8.py [--apply]`（`MU_GAME_DIR` 可覆盖游戏目录，默认 `D:/Game/MuMain-v1.51.0-OpenMU-中文整合版`），写前备份 `*.before_gbk2utf8_*.bak`，已 UTF-8 的条目自动跳过（幂等）。

`patch_shop_zh.py` + `shop_zh_data.py`：X 商城（`Data/InGameShopScript/512.2012.084` 与 `512.2012.076` 两套）全量简体汉化。客户端 `CShopList` 按 BOM 判编码（无 BOM→ANSI/CP_ACP，UTF-8 BOM→CP_UTF8），故写回统一为 **UTF-8 with BOM**、保留 LF 与原末尾无换行，字段分隔 `@` 与行数/字段数不变。覆盖：`IBSCategory.txt` 13 个分类名；`IBSPackage.txt` 212 行包名（203 个唯一）、130 条包描述、字段 14/15 货币单位；`IBSProduct.txt` 2720 行产品名（717 个唯一）、字段 4 单位（EA→个、Sec.→秒、Day(s)→天、WReward→哥布林点数、`&nbsp;`→空）。产品名走词典（205 基础商品 + 70 装备 + 42 精确 + 130 描述）叠加后缀/时间规则（`_Red/_BLUE/_CARD/_Platinum/_Event*/_Nov_Event/_Stamp Event/_Time Attack/_P/_Bonus`、`- Nth day`、`(N days)`、`_Nday`、`(N wcoin p)` 等）与结构规则（`[..]`/`[[..]]` 方括号、`+11` 前缀、`B-/D-/G-` 前缀、`Chaos Card GOLD_n`、`1st/2nd Lucky .. Ticket`、`Ex 700 UBT`）。字段 2 `PropertyName` 客户端仅解析不显示且原值为韩文残留，保持原样。空跑（不带 `--apply`）输出未译清单 `_shop_left.txt`，当前 0 条；写前备份 `*.before_zh_*.bak`，对已含中文的条目幂等跳过。

## 整合包相对上游 release 的额外文件（不进公开仓库）

- `Data/Local/Chs/`、`fonts/`：中文化资源与字体（Webzen 版权美术资源，不上传）
- `config.ini`、`config.ini.template`、`launcher.config`、`Start-Client.bat`、`登录器.exe`：本地化配置与启动器
- `Main.exe.before_zhcn_cmdmenu_20261228.bak`：打补丁前的整合版主程序
- `MUnique.Client.Library.dll`：客户端连接库（编译产物）

长期正道：fork 本仓库后补全 `src/Localization/Game.zh-CN.resx`（可对照 `Game.zh-TW.resx` 的 3019 条），用 `-DMU_LOCALIZATION_OVERLAY_DIR` 重新编译，避免二进制补丁在升级时丢失。

## 快捷键调整：奇迹助手 Home → F6（2026-12-29）

**源码已同步修正**（上游源码保持原样时用 `patch_helper_f6.py` 打二进制）：

| 文件 | 修改 |
|---|---|
| `src/source/UI/HUD/HotKey.cpp:352` | `IsPress(VK_HOME)` → `IsPress(VK_F6)`（F6 开关奇迹助手） |
| `src/source/UI/Social/SocialWindowManager.cpp:301` | `PressKey(VK_F6)` → `PressKey(VK_HOME)`（关闭全部窗口挪到 Home，避免一键双触发） |
| `src/Localization/Game.zh-CN.resx` | 补 `Home - Toggle MU Helper` = `F6 - 开关奇迹助手`（键名保持英文不变，其它语言 resx 仍为 Home 文案） |

注意：从本 fork 源码重新编译后，`Main.exe` 已自带 F6，**不要再跑 `patch_helper_f6.py`**（脚本会因字节不符校验失败，不会误改）；该脚本只用于未改源码的官方 exe。

`patch_helper_f6.py`：源码里没有可配置的按键表，两处都是硬编码，因此直接改 `Main.exe` 的 3 处字节（大小不变、PE 头不动）：

| 位置 | 原指令 | 改后 | 对应源码 |
|---|---|---|---|
| RVA `0x42cc4a`（文件 `0x42c04a`） | `B9 24 00 00 00` `mov ecx, 24h` | `mov ecx, 75h` | `HotKey.cpp:352` `IsPress(VK_HOME)` → `IsPress(VK_F6)`，`MUHelper::g_MuHelper.Toggle()` |
| RVA `0x1d9632`（文件 `0x1d8a32`） | `B9 75 00 00 00` `mov ecx, 75h` | `mov ecx, 24h` | `SocialWindowManager.cpp:301` `PressKey(VK_F6)` → `PressKey(VK_HOME)`（原「关闭全部窗口」挪到 Home，避免一键双触发） |
| 文件 `0x19c2e30` | `Home - 切换 MU Helper` | `F6 - 开关奇迹助手` | 提示文案，UTF-16LE 原地覆盖、短补 NUL |

依据：`IsPress` = `CNewKeyInput::IsPress`（`0x550af0`，按键表与 `PressKey` 的 `KeyState[256]` 相互独立），`PressKey` = `0x9fa6e0`（`IsKeyDown` + 边沿检测）。全文件只有 1 处 `mov ecx, 24h` 紧邻 `mov ecx, 42h/5ah`（'B'/'Z' 同函数分支），可唯一定位；`F6` 的 6 个立即数引用中只有 1 个是按键（其余是 `PlayBuffer` 音效 id `0x75`）。`DefaultCamera.cpp` 里的 `VK_HOME` 只在 `ENABLE_EDIT2` 编辑器模式生效，游戏内不受影响。用法：`python patch_helper_f6.py [--apply]`，写前备份 `Main.exe.before_helper_f6_*.bak`，重复运行自动识别已打补丁。

## 许可提醒

MuMain 源自泄露的 S5.2 商业客户端源码且无 LICENSE，`Data/` 为 Webzen 版权素材；本 fork 仅供私人自建服使用，请勿公开分发二进制或商业使用。
