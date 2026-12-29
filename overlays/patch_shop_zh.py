# -*- coding: utf-8 -*-
"""客户端商城文本简体汉化（IBSCategory / IBSPackage / IBSProduct），GBK 原地写回。"""
import os, re, sys, shutil, datetime, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
_DATA = os.path.join(HERE, 'shop_zh_data.py')
if not os.path.exists(_DATA):
    _DATA = os.path.join(HERE, '_shop_zh_data.py')
sp = importlib.util.spec_from_file_location('sd', _DATA)
sd = importlib.util.module_from_spec(sp); sp.loader.exec_module(sd)
if hasattr(sd, 'EXTRA_DESC'):
    sd.DESC.update(sd.EXTRA_DESC)

GAME = os.environ.get('MU_GAME_DIR', 'D:/Game/MuMain-v1.51.0-OpenMU-中文整合版')
DIRS = [os.path.join(GAME, 'Data/InGameShopScript', v) for v in ('512.2012.084', '512.2012.076')]

LOW_BASE = {k.lower(): v for k, v in sd.BASE.items()}
LOW_GEAR = {k.lower(): v for k, v in sd.GEAR.items()}

# 后缀/修饰（先剥离，后拼接）
MOD_RULES = [
    (re.compile(r'__Red$', re.I), lambda m: '_红'),
    (re.compile(r'_Blue 1\+1$', re.I), lambda m: '_蓝 1+1'),
    (re.compile(r'_BLUE$', re.I), lambda m: '_蓝'),
    (re.compile(r'_Red$', re.I), lambda m: '_红'),
    (re.compile(r'_Day$'), lambda m: '_天'),
    (re.compile(r'-(\d+)\s*EA$', re.I), lambda m: '-%s个' % m.group(1)),
    (re.compile(r'_CARD$', re.I), lambda m: '_卡'),
    (re.compile(r'_Platinum$', re.I), lambda m: '_白金'),
    (re.compile(r'_Nov_Event$', re.I), lambda m: '_11月活动'),
    (re.compile(r'_Stamp Event$', re.I), lambda m: '_印章活动'),
    (re.compile(r'_BUG Event$', re.I), lambda m: '_BUG活动'),
    (re.compile(r'_Event\*{0,3}$', re.I), lambda m: '_活动' + m.group(0).replace('_Event', '').replace('_event', '')),
    (re.compile(r'_Time Attack_?$', re.I), lambda m: '_限时挑战'),
    (re.compile(r'_Reward for DC$', re.I), lambda m: '_DC奖励'),
    (re.compile(r'_Compensation$', re.I), lambda m: '_补偿'),
    (re.compile(r'_Bonus(\(\d\))?$', re.I), lambda m: '_奖励' + (m.group(1) or '')),
    (re.compile(r'_P$'), lambda m: '_P'),
    (re.compile(r'-P$'), lambda m: '-P'),
    (re.compile(r'-ALL$', re.I), lambda m: '-全'),
    (re.compile(r'_S$'), lambda m: '_S'),
    (re.compile(r'_固魄概$'), lambda m: ''),
    (re.compile(r'_魄概阂啊$'), lambda m: ''),
    (re.compile(r'\(固荤侩\)$'), lambda m: ''),
    (re.compile(r'\(NORMAL\)$', re.I), lambda m: '(普通)'),
    (re.compile(r'\(Normal\)$', re.I), lambda m: '(普通)'),
    (re.compile(r'_(\d+) Bundle$', re.I), lambda m: '_%s连包' % m.group(1)),
    (re.compile(r'\s+Event$'), lambda m: ' 活动'),
    (re.compile(r'\*{1,3}$'), lambda m: m.group(0)),
]

# 时间表达（剥离并译为中文）
TIME_RULES = [
    (re.compile(r'\s*-\s*(\d+)(?:st|nd|rd|th) day$', re.I), lambda m: ' - 第%s天' % m.group(1)),
    (re.compile(r'\s*\((\d+)\s*days?\)$', re.I), lambda m: '(%s天)' % m.group(1)),
    (re.compile(r'\s*\[(\d+)\s*days?\]$', re.I), lambda m: '[%s天]' % m.group(1)),
    (re.compile(r'_(\d+)\s*days?(\s+-\s+\d+th day)?$', re.I), lambda m: '_%s天' % m.group(1)),
    (re.compile(r'-(\d+)\s*days?$', re.I), lambda m: '-%s天' % m.group(1)),
    (re.compile(r'\s+(\d+)\s*days?$', re.I), lambda m: ' %s天' % m.group(1)),
    (re.compile(r'_\((\d+)\s*wcoin\s*p\)$', re.I), lambda m: ' (%s W币P)' % m.group(1)),
    (re.compile(r'\s*\((\d+)\s*wcoin\s*p\)$', re.I), lambda m: ' (%s W币P)' % m.group(1)),
    (re.compile(r'\(\s*(\d+)\s*\)\)$'), lambda m: ' (%s)' % m.group(1)),
    (re.compile(r'\s*\((\d+)\)$'), lambda m: ' (%s)' % m.group(1)),
]

WCOIN_P = re.compile(r'\s*\((\d+)\s*wcoin\s*p\)$', re.I)


def is_zh(s):
    return bool(re.search(r'[\u4e00-\u9fff]', s or ''))


def read_text(path):
    """按 BOM 判断编码读取：UTF-8 BOM / UTF-16LE / 否则 GBK(CP936)。"""
    b = open(path, 'rb').read()
    if b[:3] == b'\xef\xbb\xbf':
        return b[3:].decode('utf-8')
    if b[:2] == b'\xff\xfe':
        return b.decode('utf-16-le')
    return b.decode('gbk', errors='replace')


def lookup(s):
    if not s:
        return None
    if s in sd.EXACT:
        return sd.EXACT[s]
    if s in sd.BASE:
        return sd.BASE[s]
    if s in sd.GEAR:
        return sd.GEAR[s]
    k = s.lower()
    if k in LOW_BASE:
        return LOW_BASE[k]
    if k in LOW_GEAR:
        return LOW_GEAR[k]
    return None


def tr_bracket(inner):
    """方括号内容。"""
    t = inner.strip()
    if t in ('+GP', 'GP', '+GP_EVENT'):
        return '+GP活动' if t == '+GP_EVENT' else t
    if t in ('Normal', 'Master', 'Discount', '10+3', '5+1'):
        return {'Normal': '普通', 'Master': '大师', 'Discount': '折扣'}.get(t, t)
    if t == 'Box of kundun +5':
        return '昆顿之箱 +5'
    r = tr_name(t, allow_bracket=True)
    return r if r else inner


def tr_core(s, allow_mods=True):
    s0 = s.strip()
    if s0 in sd.EXACT:
        return sd.EXACT[s0]
    # 活动奖励装备
    m = re.match(r'^Event\s+[Rr]eward\s*-\s*(.+)$', s0)
    if m:
        g = m.group(1).strip()
        v = sd.GEAR.get(g) or sd.GEAR.get(g.title()) or lookup(g)
        if v:
            return '活动奖励 - ' + v
        return None
    # 第 1/2 期幸运券
    m = re.match(r'^(1st|2nd)\s+(Lucky\s+.+)$', s0, re.I)
    if m:
        v = lookup(m.group(2).strip())
        if v:
            return '第%s期 %s' % ('1' if m.group(1).lower() == '1st' else '2', v)
    # 数字 GP / Goblin Point
    m = re.match(r'^(\d+)\s+Goblin\s+Points?$', s0, re.I)
    if m:
        return '%s 哥布林点数' % m.group(1)
    m = re.match(r'^\d+\s*GP$', s0, re.I)
    if m:
        return s0
    m = re.match(r'^GP[-\s]?(\d+)$', s0, re.I)
    if m:
        return 'GP-%s' % m.group(1)
    # 混沌卡 金/迷你 等级后缀 _1.._13
    m = re.match(r'^Chaos Card\s+(GOLD|Mini)\s*_(\d+)$', s0, re.I)
    if m:
        return '混沌卡（%s）_%s' % ('金' if m.group(1).lower() == 'gold' else '迷你', m.group(2))
    # Rare Item Ticket N
    m = re.match(r'^Rare Item Ticket\s+(\d+)$', s0, re.I)
    if m:
        return '稀有物品券 %s' % m.group(1)
    # Jewel of X [N]
    m = re.match(r'^(.+?)\s*\[(\d+)\]$', s0)
    if m:
        base = lookup(m.group(1).strip())
        if base:
            return '%s [%s]' % (base, m.group(2))
    # 直接查
    v = lookup(s0)
    if v:
        return v
    # 前缀 +11 / +13
    m = re.match(r'^(\+\d+)\s+(.+)$', s0)
    if m:
        v = tr_name(m.group(2), allow_bracket=False)
        if v:
            return '%s %s' % (m.group(1), v)
    # B-1 / D-2 / G-3 前缀
    m = re.match(r'^([BDG])-(\d+)\s+(.+)$', s0)
    if m:
        v = tr_name(m.group(3), allow_bracket=False)
        if v:
            return '%s-%s %s' % (m.group(1), m.group(2), v)
    # B-/D-/G- 前缀
    m = re.match(r'^([BDG])-(.+)$', s0)
    if m:
        v = tr_name(m.group(2), allow_bracket=False)
        if v:
            return '%s-%s' % (m.group(1), v)
    # Ex 700 UBT 尾缀
    m = re.match(r'^(.+?)\s+Ex\s*700\s*UBT$', s0, re.I)
    if m:
        v = tr_name(m.group(1), allow_bracket=False)
        if v:
            return '%s Ex 700 UBT' % v
    # 基名 + 数字（如 Sign of Lord 255）
    m = re.match(r'^(.+?)\s+(\d+)$', s0)
    if m:
        v = lookup(m.group(1).strip())
        if v:
            return '%s %s' % (v, m.group(2))
    if not allow_mods:
        return None
    # 后缀/时间剥离
    cur = s0
    mods = []
    for _ in range(6):
        hit = False
        for pat, fn in MOD_RULES + TIME_RULES:
            mm = pat.search(cur)
            if mm and mm.start() > 0:
                mods.insert(0, fn(mm))
                cur = cur[:mm.start()].strip()
                hit = True
                break
        if not hit:
            break
    if mods:
        v = tr_core(cur, allow_mods=False)
        if v is not None:
            return v + ''.join(mods)
    return None


def tr_name(name, allow_bracket=True):
    if not name:
        return None
    s = name.strip()
    if not s:
        return None
    if s in sd.EXACT:
        return sd.EXACT[s]
    # 嵌套方括号 [[...]]
    m = re.match(r'^(\[+)(.*?)(\]+)$', s)
    if m and len(m.group(1)) == len(m.group(3)) > 1:
        r = tr_name(s[1:-1], allow_bracket=True)
        if r:
            return '[' + r + ']'
    v = tr_core(s)
    if v:
        return v
    if allow_bracket:
        # 前导 [..] 组
        prefix = []
        rest = s
        while rest.startswith('['):
            j = rest.find(']')
            if j < 0:
                break
            inner = rest[1:j]
            t = tr_bracket(inner)
            if t == inner and inner not in ('+GP', 'GP', '+GP_EVENT', 'Normal', 'Master', 'Discount', '10+3', '5+1'):
                # 方括号内容无法翻译（如 [+GP] 已处理），若内部为纯符号可保留
                if not any(c.isalpha() for c in inner):
                    t = inner
                else:
                    return None
            prefix.append('[' + t + ']')
            rest = rest[j + 1:]
        if prefix:
            if not rest.strip():
                return ''.join(prefix)
            r = tr_name(rest.strip(), allow_bracket=False)
            if r:
                return ''.join(prefix) + r
    return None


def fix_category(path):
    lines = read_text(path).splitlines()
    out, left = [], []
    for ln in lines:
        if not ln.strip():
            out.append(ln); continue
        f = ln.split('@')
        if len(f) > 1 and f[1] in sd.CAT:
            f[1] = sd.CAT[f[1]]
        elif len(f) > 1 and any(c.isalpha() for c in f[1]) and not re.search(r'[\u4e00-\u9fff]', f[1]):
            left.append(f[1])
        out.append('@'.join(f))
    return '\n'.join(out), left


def fix_package(path):
    raw = read_text(path)
    lines = raw.splitlines()
    out, left_name, left_desc = [], [], []
    for ln in lines:
        if not ln.strip():
            out.append(ln); continue
        f = ln.split('@')
        if len(f) != 27:
            out.append(ln); continue
        # 名称
        nm = f[3]
        t = tr_name(nm)
        if t:
            f[3] = t
        elif not is_zh(nm):
            left_name.append(nm)
        # 描述
        d = f[6]
        if d.strip():
            if d in sd.DESC:
                f[6] = sd.DESC[d]
            elif d.strip() in sd.DESC:
                f[6] = sd.DESC[d.strip()]
            elif not is_zh(d) and re.search(r'[A-Za-z]', d):
                left_desc.append(d)
        # 货币单位（字段 14/15）
        ump = dict(sd.UNIT); ump.setdefault('Point', '哥布林点数')
        for idx in (14, 15):
            if idx < len(f) and f[idx] in ump:
                f[idx] = ump[f[idx]]
        out.append('@'.join(f))
    return '\n'.join(out), left_name, left_desc


def fix_product(path):
    raw = read_text(path)
    lines = raw.splitlines()
    out, left = [], []
    for ln in lines:
        if not ln.strip():
            out.append(ln); continue
        f = ln.split('@')
        if len(f) != 17:
            out.append(ln); continue
        nm = f[1]
        t = tr_name(nm)
        if t:
            f[1] = t
        elif not is_zh(nm):
            left.append(nm)
        # 期间类型 f[2] = PropertyName：客户端仅解析不显示，保持原样（含韩文残留）
        # 单位 UnitName（会显示在数量/天数后）
        UNIT_MAP = {'EA': '个', 'Sec.': '秒', 'Day(s)': '天',
                    'WReward': '哥布林点数', '&nbsp;': ''}
        if f[4] in UNIT_MAP:
            f[4] = UNIT_MAP[f[4]]
        out.append('@'.join(f))
    return '\n'.join(out), left


def main():
    apply = '--apply' in sys.argv
    all_left = {'cat': [], 'name': [], 'desc': [], 'prod': []}
    results = {}
    for d in DIRS:
        pcat = os.path.join(d, 'IBSCategory.txt')
        ppkg = os.path.join(d, 'IBSPackage.txt')
        pprod = os.path.join(d, 'IBSProduct.txt')
        cat_s, lcat = fix_category(pcat)
        pkg_s, lnm, ld = fix_package(ppkg)
        prod_s, lprod = fix_product(pprod)
        results[d] = ((pcat, cat_s), (ppkg, pkg_s), (pprod, prod_s))
        for k, v in (('cat', lcat), ('name', lnm), ('desc', ld), ('prod', lprod)):
            for x in v:
                if x not in all_left[k]:
                    all_left[k].append(x)
        print('==', os.path.basename(d))
        print('  category untranslated:', len(lcat), lcat[:5])
        print('  package names untranslated:', len(lnm), 'unique', len(set(lnm)))
        print('  package desc untranslated:', len(ld), 'unique', len(set(ld)))
        print('  product names untranslated:', len(lprod), 'unique', len(set(lprod)))
    summary = os.path.join(HERE, '_shop_left.txt')
    with open(summary, 'w', encoding='utf-8') as f:
        for k in ('cat', 'name', 'desc', 'prod'):
            f.write('### %s (%d)\n' % (k, len(all_left[k])))
            for x in all_left[k]:
                f.write(x + '\n')
    print('left list ->', summary)
    if not apply:
        print('DRY RUN (use --apply)')
        return
    # 备份并写入
    stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    for d, items in results.items():
        for path, content in items:
            bak = path + '.before_zh_' + stamp + '.bak'
            if not os.path.exists(bak):
                shutil.copy2(path, bak)
            with open(path, 'wb') as f:
                f.write(b'\xef\xbb\xbf' + content.encode('utf-8'))
    print('written.')


if __name__ == '__main__':
    main()
