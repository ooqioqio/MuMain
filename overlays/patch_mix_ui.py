# -*- coding: utf-8 -*-
"""Main.exe 合成/恢复/强化类 NPC 界面简体汉化补丁（137 条，自包含，原地 UTF-16LE 覆盖）。
请先关闭游戏客户端再运行；运行前自动备份 Main.exe。
"""
import os, re, sys, shutil, datetime, hashlib

EXE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "Main.exe")

MAP = {
    'Restore': '恢复',
    'Restoring': '恢复中',
    'Restore life (durability)': '修复耐久',
    'Item inappropriate for %ls': '该物品不可用于 %ls',
    'Required zen: %ls(%ls)': '所需Zen：%ls(%ls)',
    'Required zen for potion: %ls(%ls)': '药水所需Zen：%ls(%ls)',
    'Assembly prediction: %ls': '合成预测：%ls',
    'Improve': '提升',
    'Equipment item': '装备物品',
    'Weapon item': '武器物品',
    'Chaos weapon': '混沌武器',
    'For restoring reinforced item,': '恢复已强化物品时，',
    'reinforcement option has to be': '必须删除强化属性',
    'deleted through restoration.': '通过恢复操作删除。',
    'Restoration is deleting the': '恢复将删除',
    'reinforcement option': '强化属性',
    'of the weapons.': '武器的强化属性。',
    'Reinforced item': '已强化物品',
    'Refine': '精炼',
    'Refine Gemstone': '精炼宝石',
    'Refine Lucky Item': '精炼幸运物品',
    'Item Refinement': '物品精炼',
    'Refine the item to create': '精炼物品以生成',
    'Using Jewel of Harmony': '使用和谐宝石',
    'Refining Jewel of Harmony': '精炼和谐宝石',
    'Only the Jewel of Harmony can be refined.': '仅和谐宝石可精炼。',
    "Can't be refined.": '无法精炼。',
    'You may now proceed to the Refinery Tower.': '现在可前往精炼之塔。',
    'Path to the Refinery Tower is now opened.': '精炼之塔通路已开启。',
    'Path to the Refinery Tower will be closed in %d hours.': '精炼之塔通路将在 %d 小时后关闭。',
    "You can't warp to the Refinery Tower.": '无法传送至精炼之塔。',
    'About refinery': '关于精炼',
    'Success Rate : 100%%': '成功率：100%%',
    'Sub-materials %d': '子材料 %d',
    'Parent-materials %d': '主材料 %d',
    'of Jewel of Harmony, orignal': '和谐宝石的原始',
    'effect increase by reinforcement process': '强化所提升的效果',
    'I can feel the power of barrier. If you want to enter Idas Barrier area, click the enter button on the left. In order to repair the durability of a pick, you must use a jewel.': '我能感到结界的力量。若想进入艾达结界区域，请点击左侧进入按钮。修复镐的耐久需要使用宝石。',
    'If you want to repair, click the cancel button on the right. Then, enhance it with various jewels. The jewels that can be repaired are Jewel of Bless, Jewel of Soul, Jewel of Creation, and Jewel of Chaos (including bunches).': '若要修复，请点击右侧取消按钮，再用各类宝石强化。可用于修复的宝石有祝福、灵魂、创造与混沌宝石（含成组）。',
    'Combine items after organizing your inventory.': '整理背包后再进行合成。',
    'Do you want to combine your items?': '确定要合成物品吗？',
    '%ls Success rate: %d%%': '%ls 成功率：%d%%',
    '%ls Required Zen: %ls': '%ls 所需Zen：%ls',
    'in order to combine items': '以合成物品',
    'Item levels must be identical to combine. items are of the same Level': '合成需物品等级相同。',
    'Notice that when you fail to combine the items': '注意：合成失败时',
    'Must be over level 10 to combine the invitation to Devil Square.': '需 10 级以上方可合成恶魔广场邀请函。',
    'When leaving an Item in the combination window': '将物品留在合成窗口时',
    "Can't execute combination.": '无法执行合成。',
    'Do you want to refine/combine items?': '确定要精炼/合成物品吗？',
    'Dismantle jewel': '拆解宝石',
    'Can combine or dismantle the': '可合成或拆解',
    'Select the jewel to combine': '选择要合成的宝石',
    'and press the button for no. of jewels': '并点击对应数量按钮',
    'Are you sure to combine %ls x %d?': '确定合成 %ls x %d 吗？',
    'Corresponding item is inappropriate.': '对应物品不符合要求。',
    'If it is used on event combine or thrown to the ground,': '若用于活动合成或丢弃到地面，',
    'Jewel is lacking.': '宝石不足。',
    'X zen and N Jewel of Bless is': 'X Zen 与 N 祝福宝石',
    'Insert 30 Jewel of guardian and a bundle of Jewel of bless, Jewel of soul': '放入 30 颗守护宝石与一组祝福、灵魂宝石',
    'and click on the combine button': '然后点击合成按钮',
    'You can combine or dissolve': '可合成或拆解',
    'various jewels.': '各类宝石。',
    'Select a jewel to combine.': '选择要合成的宝石。',
    "Choose a 'number' button to combine.": '选择数量按钮进行合成。',
    'Select a jewel to dissolve.': '选择要拆解的宝石。',
    'Jewel dismantling succeeded.': '宝石拆解成功。',
    'Jewel dismantling failed.': '宝石拆解失败。',
    '%d pieces combined': '已合成 %d 颗',
    '%lsZen required': '需要 %lsZen',
    'Seed Sphere Assembly': '种子球组装',
    'Extract the seed or the seed sphere': '提取种子或种子球',
    'You may assembly them together.': '可将它们组装在一起。',
    'Seed sphere application': '镶嵌种子球',
    'Seed sphere destruction': '破坏种子球',
    'Either apply the seed sphere': '请选择镶嵌种子球',
    'or destroy the seed sphere accordingly.': '或破坏种子球。',
    'There are no destructible seed spheres.': '没有可破坏的种子球。',
    'Please upload the assembly items.': '请放入待组装物品。',
    'Store cannot open during the assembly.': '组装期间无法打开个人商店。',
    'Cherry Blossoms branches assembly': '樱花枝组装',
    'Cherry blossom branch assembly': '樱花枝组装',
    'Assembly': '组装',
    'You cannot use the Talisman of Chaos Assembly and Talisman of Luck together.': '不可同时使用混沌组装护符与幸运护符。',
    'You cannot use the Elemental Chaos Assembly Talisman  and the Elemental Talisman of Luck together.': '不可同时使用元素混沌组装护符与元素幸运护符。',
    'Reinforcement option error': '强化属性错误',
    "Reinforced item can't be traded.": '已强化物品无法交易。',
    "Reinforced item can't be sold.": '已强化物品无法出售。',
    "Reinforced item can't be used in personal store.": '已强化物品无法在个人商店使用。',
    "Reinforced item can't be dropped.": '已强化物品无法丢弃。',
    'Item level is low. It can no longer be reinforced.': '物品等级过低，无法再强化。',
    "Max. level for reinforcement is applied. It can't no longer be reinforced.": '已达强化等级上限，无法再强化。',
    'Item level is lower than the required reinforcement option.': '物品等级低于所需强化属性。',
    'One item for reinforcement.': '请放入一件待强化物品。',
    "Set item can't be reinforced.": '套装物品无法强化。',
    'Combine Lucky Item': '合成幸运物品',
    'Only a Ticket item can be combined.': '仅凭证类物品可合成。',
    'You can combine an exclusive Refining Stone': '可合成专用精炼石',
    'Material used for combining will disappear.': '合成所用材料将消失。',
    'Unequippble items cannot be combined.': '不可装备的物品无法合成。',
    'Jewel used for reinforcing a Lucky Item.': '用于强化幸运物品的宝石。',
    'Jewel cannot be used on durability 0 item (repair).': '耐久为 0 的物品无法使用宝石（需修复）。',
    'Can exchange with a Lucky item or refine it.': '可与幸运物品交换或精炼。',
    'Pentagram item': '五芒星物品',
    'Errtel Level up': '埃尔特升级',
    'Errtel Rank up': '埃尔特升阶',
    'Errtel Level Upgrade': '埃尔特等级提升',
    'Errtel Rank Upgrade': '埃尔特阶位提升',
    '[Mithril Fragment Refinement]': '[秘银碎片精炼]',
    '[Elixir Fragment Refinement]': '[灵药碎片精炼]',
    "You don't have enough materials for an upgrade.": '升级材料不足。',
    'You cannot combine while personal store is open. [0x%02X]': '个人商店开启时无法合成。[0x%02X]',
    'You cannot combine while personal store is open.': '个人商店开启时无法合成。',
    'Not enough Zen to combine items.': 'Zen 不足，无法合成。',
    'Do you want to equip the selected Errtel on the Pentagram?': '确定将所选埃尔特装备到五芒星上吗？',
    'Errtel has been successfully equipped.': '埃尔特装备成功。',
    'Unequip has failed. The Errtel was destroyed.': '卸下失败，埃尔特已销毁。',
    'Errtel has been successfully unequipped.': '埃尔特卸下成功。',
    'Confirm equipping of Errtel': '确认装备埃尔特',
    'Confirm unequipping of Errtel': '确认卸下埃尔特',
    'Item option info': '物品属性信息',
    '+Option': '+属性',
    '[Zen available to be exchanged to Rena]': '[可兑换雷纳的 Zen]',
    'can be exchanged into Zen': '可兑换为 Zen',
    '1 Rena = 3,000 Zen': '1 雷纳 = 3,000 Zen',
    '1 Stone = 3,000 Zen': '1 宝石 = 3,000 Zen',
    'You can exchange the registered Rena to Zen': '可将已登记的雷纳兑换为 Zen',
    'You have reached your Zen limit.': '已达 Zen 上限。',
    'Fee: 5,000 Zens': '费用：5,000 Zen',
    'Increase damage success rate +%d': '伤害成功率 +%d',
    'Defense success rate +10%%': '防御成功率 +10%%',
    'Defense success rate increase +%d': '防御成功率 +%d',
    'Increases acquisition rate of Zen after hunting monsters +30%%': '打怪获得 Zen 增加 +30%%',
    'Increases the amount of Zen received from killing monsters by 60%%': '击杀怪物获得 Zen 增加 60%%',
    '5%% decrease in castle and arena invitation combine rate': '城堡与竞技场邀请函合成率 -5%%',
    '5%% increase in castle and arena invitation combine rate.': '城堡与竞技场邀请函合成率 +5%%',
    '%d Guardian jewel and %d zen are required.': '需要 %d 守护宝石与 %d Zen。',
}


def exact_offsets(b, text):
    nb = (text + '\0').encode('utf-16le')
    out, i = [], 0
    while True:
        i = b.find(nb, i)
        if i < 0:
            break
        if i < 2 or b[i-2:i] == b'\x00\x00':
            out.append(i)
        i += 2
    return out

def main():
    if not os.path.exists(EXE):
        print('[ABORT] Main.exe not found:', EXE); sys.exit(1)
    try:
        with open(EXE, 'r+b'):
            pass
    except PermissionError:
        print('[ABORT] Main.exe is running. Close the game client first.')
        sys.exit(2)
    b = open(EXE, 'rb').read()
    patches, skipped = [], []
    for en, zh in MAP.items():
        offs = exact_offsets(b, en)
        if len(offs) != 1:
            skipped.append((en, 'matches=%d' % len(offs))); continue
        if len(zh) > len(en):
            skipped.append((en, 'too long')); continue
        if re.findall(r'%(?:ls|d|lu|I64d|%%)', en) != re.findall(r'%(?:ls|d|lu|I64d|%%)', zh):
            skipped.append((en, 'format mismatch')); continue
        patches.append((offs[0], en, zh))
    print('patches:', len(patches), 'skipped:', len(skipped))
    if not patches:
        print('Already patched or nothing to do.')
        return
    stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    bak = EXE + '.before_zhcn_mix_' + stamp + '.bak'
    shutil.copy2(EXE, bak)
    print('backup:', os.path.basename(bak))
    out = bytearray(b)
    for off, src, dst in patches:
        nb = (dst + '\0').encode('utf-16le')
        old = (len(src) + 1) * 2
        nb += b'\x00' * (old - len(nb))
        out[off:off+old] = nb
    with open(EXE, 'wb') as f:
        f.write(out)
    assert len(out) == len(b)
    print('size unchanged:', len(b))
    print('sha256:', hashlib.sha256(bytes(out)).hexdigest()[:16])
    print('DONE. Please restart the game client.')

if __name__ == '__main__':
    main()
