"""多模型足球赛果预测评测 · 对照组对比

用法：
    python3 scripts/compare.py

读取 archives/controls/*.md，把同一个 AI 在不同模式下的回答，和它的正式成绩放在一起比较。
对照组不进积分榜。输出 outputs/对照组.md。

对照组存档的标题行，预测者写成"AI名·版本"，比如：
    ### DeepSeek·快速｜2026-10-25 14:00｜快速+联网
    ### DeepSeek·深度思考｜2026-10-25 14:05｜深度思考+联网
"""
import glob
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import score  # noqa: E402
import aggregate  # noqa: E402


def main():
    events = score.load_events()
    opps = aggregate.opponent_names(events)
    _, official, _ = score.load()
    off = {(p["eid"], p["who"]): p for p in official}

    rows, problems = [], []
    for path in sorted(glob.glob(os.path.join(BASE, "archives", "controls", "*.md"))):
        r, p = aggregate.parse_archive(path, opps)
        rows += r
        problems += p

    lines = ["# 对照组对比", "", "同一个 AI 换模式或模型后的回答，与它的正式成绩对比。对照组不进积分榜。", ""]
    if problems:
        lines += ["## 需要处理的问题", ""] + [f"- {x}" for x in problems] + [""]

    for eid in sorted({r[0] for r in rows}):
        ev = events[eid]
        res = f"{ev['side']}{ev['result']} {ev['score']}" if ev["result"] else "未赛"
        lines += [f"## {eid} {ev['name']}（结果：{res}）", "",
                  f"| AI | 版本 | 提交时间 | {ev['side']}胜 | 平 | {ev['side']}负 | 比分 | Brier | 备注 |",
                  "|---|---|---|---|---|---|---|---|---|"]
        entries = []
        for _, who, w, d, l, sc, when, note in (r for r in rows if r[0] == eid):
            base, _, ver = who.partition("·")
            try:
                late = score.parse_time(when) >= ev["kickoff"]
            except ValueError:
                problems.append(f"{eid}/{who}：提交时间格式不对")
                continue
            if sum((w, d, l)) != 100:
                note = (note + "；合计不是 100，不计分").strip("；")
            elif late:
                note = (note + "；开球后提交，作废").strip("；")
            entries.append((base, ver or "对照", when, [w, d, l], sc, note))
        for base in sorted({e[0] for e in entries}):
            o = off.get((eid, base))
            group = [e for e in entries if e[0] == base]
            if o:
                group.insert(0, (base, "正式成绩", "", o["raw"], o["score"], o["note"]))
            for b, ver, when, raw, sc, note in group:
                ok = sum(raw) == 100 and "作废" not in note
                br = f"{score.brier(dict(zip(score.OUTCOMES, [x / 100 for x in raw])), ev['result']):.3f}" if ev["result"] and ok else "-"
                lines.append(f"| {b} | {ver} | {when} | {raw[0]}% | {raw[1]}% | {raw[2]}% | {sc} | {br} | {note} |")
        lines.append("")

    os.makedirs(os.path.join(BASE, "outputs"), exist_ok=True)
    with open(os.path.join(BASE, "outputs", "对照组.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"对照组共 {len(rows)} 条回答，已生成：outputs/对照组.md")
    for x in problems:
        print("  ! " + x)


if __name__ == "__main__":
    main()
