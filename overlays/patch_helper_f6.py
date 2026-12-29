# -*- coding: utf-8 -*-
"""把「奇迹助手开关」快捷键从 Home 改为 F6（顺带把 F6 原有的「关闭全部窗口」挪到 Home，避免一键双触发）。

三处原地补丁（Main.exe 大小不变、PE 头不动）：
  1. CHotKey::UpdateKeyEvent   IsPress(VK_HOME) -> IsPress(VK_F6)   RVA 0x42cc4a  `mov ecx, 24h` -> `mov ecx, 75h`
  2. CUIWindowMgr::DoAction    PressKey(VK_F6)  -> PressKey(VK_HOME) RVA 0x1d9632  `mov ecx, 75h` -> `mov ecx, 24h`
  3. 文案 "Home - 切换 MU Helper" -> "F6 - 开关奇迹助手"（UTF-16LE 原地覆盖，短补 NUL）

依据（MuMain v1.51.0 源码 + 反汇编核对）：
  HotKey.cpp:352        else if (mu::ui::window::IsPress(VK_HOME) && !g_pChatInputBox->HaveFocus()) MUHelper::g_MuHelper.Toggle();
  SocialWindowManager.cpp:301  if (PressKey(VK_F6)) { ... HideAllWindow(TRUE, TRUE); }
  IsPress = 0x550af0（CNewKeyInput::IsPress），PressKey = 0x9fa6e0（带边沿检测的全局函数，KeyState[256]）
用法：python patch_helper_f6.py [--apply]，默认只做校验并打印将要修改的字节。
"""
import os, sys, shutil, datetime

GAME = os.environ.get('MU_GAME_DIR', 'D:/Game/MuMain-v1.51.0-OpenMU-中文整合版')
PATH = os.path.join(GAME, 'Main.exe')

TEXT_RAW, TEXT_RVA = 0x400, 0x1000
# (文件偏移, 原字节, 新字节, 说明)
CODE_PATCHES = [
    (0x42c04a, b'\xb9\x24\x00\x00\x00', b'\xb9\x75\x00\x00\x00',
     'HotKey::UpdateKeyEvent  IsPress(VK_HOME) -> IsPress(VK_F6)'),
    (0x1d8a32, b'\xb9\x75\x00\x00\x00', b'\xb9\x24\x00\x00\x00',
     'CUIWindowMgr::DoAction  PressKey(VK_F6) -> PressKey(VK_HOME)'),
]
OLD_TXT = 'Home - 切换 MU Helper'
NEW_TXT = 'F6 - 开关奇迹助手'


def main():
    apply = '--apply' in sys.argv
    raw = bytearray(open(PATH, 'rb').read())
    assert raw[:2] == b'MZ', 'not a PE file'
    size0 = len(raw)

    todo_code, todo_txt = [], []
    for off, old, new, desc in CODE_PATCHES:
        cur = bytes(raw[off:off + len(old)])
        if cur == new:
            print('ALREADY', hex(off), desc)
        elif cur == old:
            todo_code.append((off, old, new, desc))
            print('PATCH  ', hex(off), cur.hex(' '), '->', new.hex(' '), '|', desc)
        else:
            print('UNEXPECTED', hex(off), cur.hex(' '), 'expected', old.hex(' '), '|', desc)
            return 3

    old_w = OLD_TXT.encode('utf-16-le')
    new_w = NEW_TXT.encode('utf-16-le')
    assert len(new_w) <= len(old_w)
    i = raw.find(old_w)
    if i >= 0 and raw.find(old_w, i + 1) < 0:
        todo_txt.append((i, old_w, new_w))
        print('PATCH  ', hex(i), repr(OLD_TXT), '->', repr(NEW_TXT), '(%d -> %d chars)' % (len(OLD_TXT), len(NEW_TXT)))
    elif raw.find(new_w) >= 0:
        print('ALREADY', 'hint text ->', NEW_TXT)
    else:
        print('UNEXPECTED: hint string not found uniquely')
        return 3

    if not todo_code and not todo_txt:
        print('nothing to do (already patched)')
        return 0
    if not apply:
        print('DRY RUN. add --apply to write.')
        return 0

    stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    bak = PATH + '.before_helper_f6_' + stamp + '.bak'
    shutil.copy2(PATH, bak)
    print('backup:', os.path.basename(bak))

    for off, old, new, _ in todo_code:
        raw[off:off + len(new)] = new
    for off, old_w, new_w in todo_txt:
        raw[off:off + len(old_w)] = new_w + b'\x00' * (len(old_w) - len(new_w))

    assert len(raw) == size0
    open(PATH, 'wb').write(bytes(raw))
    print('written, size', size0, 'unchanged')

    # 复核
    chk = open(PATH, 'rb').read()
    assert chk[:2] == b'MZ' and len(chk) == size0
    print('verify:', chk[0x42c04a:0x42c04f].hex(' '), '|', chk[0x1d8a32:0x1d8a37].hex(' '), '|', NEW_TXT)


if __name__ == '__main__':
    sys.exit(main() or 0)
