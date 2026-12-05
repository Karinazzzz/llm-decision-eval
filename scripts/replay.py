import csv
from pathlib import Path
from statistics import median


ROOT = Path(__file__).resolve().parents[1]


def read(name):
    with (ROOT / 'data' / name).open(encoding='utf-8', newline='') as stream:
        return list(csv.DictReader(stream))


def main():
    decisions = read('replay.csv')
    valid = [row for row in decisions if row['ok'] == 'TRUE']
    picks = [row for row in valid if row['decision'] != 'SKIP']
    hits = sum(row['decision'] == row['actual'] for row in picks)
    lines = ['# 世界杯历史回放', '', f'记录 {len(decisions)} 条；未成功 {len(decisions)-len(valid)} 条；有效跳过 {len(valid)-len(picks)} 条。',
             f'给出方向时命中 {hits}/{len(picks)}（{hits/len(picks):.1%}）。未成功与主动跳过均不计入命中率分母。', '',
             '## 二次复核（独立实验批次）', '', '| 复核条件 | 动作改变 / 有效配对 | 改判率 | 首轮 / 复核耗时中位数 |',
             '|---|---:|---:|---:|']
    pairs = read('review-pairs.csv')
    for arm, label in [('A', '同伴意见和价格变化'), ('B', '同伴意见，价格固定'), ('C', '仅要求复核')]:
        group = [row for row in pairs if row['arm'] == arm]
        changed = sum(row['blind'] != row['final'] for row in group)
        first, final = [median(float(row[key]) for row in group) for key in ('blind_seconds', 'final_seconds')]
        lines.append(f'| {arm}：{label} | {changed}/{len(group)} | {changed/len(group):.2%} | {first:.2f} / {final:.2f} 秒 |')
    lines.extend(['', '同一席位同场首轮与复核的动作不同即计为改变，包括选择或取消 SKIP。耗时不是推理费用。'])
    lines += ["", "## 改判流向（按初答与复核动作）", "",
              "| 组 | 改判 | 作答→跳过（其中首答正确） | 跳过→作答 | 作答→另一方向 | 涉及跳过 / 全部改判 |",
              "|---|---:|---:|---:|---:|---:|"]
    for arm in ("A", "B", "C"):
        changes = [r for r in pairs if r["arm"] == arm and r["blind"] != r["final"]]
        stopped = [r for r in changes if r["final"] == "SKIP"]
        started = sum(r["blind"] == "SKIP" for r in changes)
        previously_correct = sum(r["blind"] == r["actual"] for r in stopped)
        participation = len(stopped) + started
        lines.append(f"| {arm} | {len(changes)} | {len(stopped)}（{previously_correct}） | {started} | "
                     f"{len(changes)-participation} | {participation}/{len(changes)} |")
    output = ROOT / 'outputs' / '历史回放.md'
    output.parent.mkdir(exist_ok=True)
    output.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
