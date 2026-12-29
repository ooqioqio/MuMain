# -*- coding: utf-8 -*-
"""修复 Data/Local/Chs/skill_chs.bmd：技能名 GBK -> UTF-8（v1.51.0 客户端按 UTF-8 解码）。

格式：650 条记录 x 88 字节 + 4 字节 checksum；每条记录 BuxConvert（0xFC,0xCF,0xAB）加密。
Name 为 char[32]，位于每条记录偏移 0。
"""
import os, struct, shutil, datetime, sys

GAME = os.environ.get('MU_GAME_DIR', 'D:/Game/MuMain-v1.51.0-OpenMU-中文整合版')
PATH = os.path.join(GAME, 'Data/Local/Chs/skill_chs.bmd')
REC, N, KEY = 88, 650, bytes([0xFC, 0xCF, 0xAB])
FLAG = 0x5A18

def bux(buf, off, size):
    for i in range(size):
        buf[off + i] ^= KEY[i % 3]

def gcs(buf, size, key):
    dwKey = key & 0xFFFFFFFF
    res = (dwKey << 9) & 0xFFFFFFFF
    ch = 0
    while ch <= size - 4:
        t = struct.unpack_from('<I', buf, ch)[0]
        if ((ch // 4) + key) % 2 == 0:
            res = (res ^ t) & 0xFFFFFFFF
        else:
            res = (res + t) & 0xFFFFFFFF
        if ch % 16 == 0:
            res = (res ^ (((dwKey + res) & 0xFFFFFFFF) >> (((ch // 4) % 8) + 1))) & 0xFFFFFFFF
        ch += 4
    return res

def main():
    raw = open(PATH, 'rb').read()
    assert len(raw) == REC * N + 4, len(raw)
    data = bytearray(raw[:-4])
    old_ck = struct.unpack('<I', raw[-4:])[0]
    assert gcs(data, len(data), FLAG) == old_ck, 'original checksum mismatch'

    # 解密全部记录
    for r in range(N):
        bux(data, r * REC, REC)

    changed, skipped, maxlen = 0, [], 0
    for r in range(N):
        off = r * REC
        nm = bytes(data[off:off + 32]).split(b'\0')[0]
        if not nm:
            continue
        try:
            nm.decode('utf-8')
            continue  # 已是 UTF-8（如纯 ASCII），跳过
        except UnicodeDecodeError:
            pass
        try:
            text = nm.decode('gbk')
        except UnicodeDecodeError:
            skipped.append((r, 'not gbk: %r' % nm))
            continue
        OVERRIDES = {
            '最小魔法攻击力/诅咒力提高': '最小魔攻/诅咒力提高',
            '最大魔法攻击力/诅咒力提高': '最大魔攻/诅咒力提高',
        }
        text = OVERRIDES.get(text, text)
        enc = text.encode('utf-8')
        maxlen = max(maxlen, len(enc))
        if len(enc) > 31:
            skipped.append((r, 'too long (%d): %s' % (len(enc), text)))
            continue
        data[off:off + 32] = enc + b'\0' * (32 - len(enc))
        changed += 1

    # 重新加密
    for r in range(N):
        bux(data, r * REC, REC)
    new_ck = gcs(data, len(data), FLAG)
    out = bytes(data) + struct.pack('<I', new_ck)

    print('changed names:', changed, 'skipped:', len(skipped), 'max utf8 bytes:', maxlen)
    for s in skipped[:10]:
        print('  SKIP', s)
    if '--apply' not in sys.argv:
        print('DRY RUN. add --apply to write.')
        return

    stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    bak = PATH + '.before_gbk2utf8_' + stamp + '.bak'
    shutil.copy2(PATH, bak)
    print('backup:', os.path.basename(bak))
    open(PATH, 'wb').write(out)
    print('written, size', len(out), 'checksum', hex(new_ck))

    # 复核：模拟客户端加载（校验->解密->UTF-8 解码）
    chk = open(PATH, 'rb').read()
    d = bytearray(chk[:-4])
    assert gcs(d, len(d), FLAG) == struct.unpack('<I', chk[-4:])[0]
    for r in range(N):
        bux(d, r * REC, REC)
    samples = []
    for r in (1, 3, 6, 9, 11, 26, 30):
        s = bytes(d[r * REC:r * REC + 32]).split(b'\0')[0].decode('utf-8')
        samples.append((r, s))
    print('post-fix UTF-8 decode OK, samples:', samples)

if __name__ == '__main__':
    main()
