"""Patch MuMain v1.51.0 Main.exe D-menu labels from English to Simplified Chinese.

Usage: python patch_d_menu.py [path/to/Main.exe]
Replaces 13 exact standalone UTF-16LE string literals with equal-or-shorter Chinese
strings padded with NULs. File size is unchanged; all other bytes are verified
identical. Creates a .bak next to the target before writing.
"""
import os
import sys
import shutil
import hashlib

EXE = sys.argv[1] if len(sys.argv) > 1 else 'Main.exe'
BAK = EXE + '.before_zhcn_cmdmenu.bak'

MAP = {
    'Command Window': '命令窗口',
    'Command (D)': '互动菜单（D）',
    'Buy': '购买',
    'Party': '组队',
    'Whisper': '私聊',
    'Guild': '战盟',
    'Alliance': '联盟',
    'Hostility guild': '宣战战盟',
    'Suspend hostilities': '停战',
    'Add Friend': '添加好友',
    'Follow': '跟随',
    'Duel': '决斗',
    'Special': '特殊',
}


def exact_offsets(b, text):
    nb = text.encode('utf-16le')
    out = []
    i = 0
    while True:
        i = b.find(nb, i)
        if i < 0:
            break
        if (i < 2 or b[i - 2:i] == b'\x00\x00') and b[i + len(nb):i + len(nb) + 2] == b'\x00\x00':
            out.append(i)
        i += 2
    return out


def main():
    data = bytearray(open(EXE, 'rb').read())
    orig = bytes(data)
    print('size:', len(data), 'sha256:', hashlib.sha256(orig).hexdigest()[:16])

    plan = []
    for en, zh in MAP.items():
        offs = exact_offsets(orig, en)
        assert len(offs) == 1, f'{en}: expected exactly 1 exact occurrence, got {offs}'
        off = offs[0]
        en_b, zh_b = en.encode('utf-16le'), zh.encode('utf-16le')
        assert len(zh_b) <= len(en_b), f'{en}: Chinese longer than English'
        plan.append((en, zh, off, en_b, zh_b))

    if not os.path.exists(BAK):
        shutil.copy2(EXE, BAK)
        print('backup created:', BAK)

    for en, zh, off, en_b, zh_b in plan:
        data[off:off + len(zh_b)] = zh_b
        data[off + len(zh_b):off + len(en_b)] = b'\x00' * (len(en_b) - len(zh_b))
        print(f'  0x{off:08x}  {en!r:22} -> {zh!r}  ({len(en_b)} -> {len(zh_b)} bytes)')

    with open(EXE, 'wb') as f:
        f.write(data)

    new = open(EXE, 'rb').read()
    assert len(new) == len(orig)
    for en, zh, off, en_b, zh_b in plan:
        assert new[off:off + len(zh_b)] == zh_b
        assert new[off + len(zh_b):off + len(en_b)] == b'\x00' * (len(en_b) - len(zh_b))
        assert new[off + len(en_b):off + len(en_b) + 2] == b'\x00\x00'
    changed = sum(1 for a, b in zip(orig, new) if a != b)
    print('patched bytes changed:', changed, 'sha256:', hashlib.sha256(new).hexdigest()[:16])
    print('OK')


if __name__ == '__main__':
    main()
