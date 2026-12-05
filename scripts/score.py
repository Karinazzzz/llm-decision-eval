"""多模型足球赛果预测评测 · 计分与出图

用法：
    python3 scripts/score.py        # 处理最新一期
    python3 scripts/score.py 2      # 处理第 2 期

读取 events.csv 与 predictions.csv，输出：
    outputs/积分榜.md    累计积分榜与每场明细（发稿时参考）
    outputs/第XX期卡片.html  浏览器打开后截图，直接用作图文配图

计分：三项 Brier 分 = Σ(预测概率 − 实际结果)²，范围 0–2，越低越准。
各猜 1/3 的"均匀猜测"固定得 0.667，作为及格参照线。
只用 Python 标准库。
"""
import csv
import html
import os
import sys
from datetime import datetime

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "outputs")
OUTCOMES = ["胜", "平", "负"]
ALIASES = {"胜": "胜", "W": "胜", "平": "平", "D": "平", "负": "负", "L": "负"}
UNIFORM = 2 / 3


def read_csv(name):
    path = os.path.join(BASE, "data", name)
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [r for r in csv.DictReader(f) if any((v or "").strip() for v in r.values())]


def parse_time(s):
    return datetime.strptime(s.strip(), "%Y-%m-%d %H:%M")


def brier(probs, result):
    return sum((probs[k] - (1.0 if k == result else 0.0)) ** 2 for k in OUTCOMES)


def load_events():
    events = {}
    for r in read_csv("events.csv"):
        res = ALIASES.get((r["结果"] or "").strip().upper()) or ALIASES.get((r["结果"] or "").strip())
        events[r["场次ID"].strip()] = {
            "id": r["场次ID"].strip(),
            "issue": int(r["期数"]),
            "name": r["比赛"].strip(),
            "side": (r.get("视角队") or "皇马").strip(),
            "opp": r["对手"].strip(),
            "home": (r.get("主队") or "").strip(),
            "kickoff": parse_time(r["开球_北京"]),
            "result": res,
            "score": (r["比分"] or "").strip(),
        }

    return events


def load():
    events = load_events()
    preds, problems, seen = [], [], set()
    for i, r in enumerate(read_csv("predictions.csv"), start=2):
        eid, who = r["场次ID"].strip(), r["预测者"].strip()
        tag = f"predictions.csv 第 {i} 行（{who} / {eid}）"
        if eid not in events:
            problems.append(f"{tag}：场次ID 不在 events.csv 里")
            continue
        if (eid, who) in seen:
            problems.append(f"{tag}：同一预测者同一场重复提交，只计第一条")
            continue
        try:
            raw = [int(r[c]) for c in ("视角队胜", "平局", "视角队负")]
        except ValueError:
            problems.append(f"{tag}：概率必须是整数")
            continue
        if sum(raw) != 100 or min(raw) < 0:
            problems.append(f"{tag}：三项合计 {sum(raw)}，必须等于 100，本条不计分")
            continue
        try:
            submitted = parse_time(r["提交时间"])
        except ValueError:
            problems.append(f"{tag}：提交时间格式应为 2026-10-21 20:30")
            continue
        if submitted >= events[eid]["kickoff"]:
            problems.append(f"{tag}：开球后才提交，作废")
            continue
        seen.add((eid, who))
        preds.append({
            "eid": eid,
            "who": who,
            "p": dict(zip(OUTCOMES, [x / 100 for x in raw])),
            "raw": raw,
            "score": (r["最可能比分"] or "").strip(),
            "note": (r["备注"] or "").strip(),
        })
    return events, preds, problems


def norm_score(s):
    return s.replace(" ", "").replace("：", "-").replace(":", "-").replace("—", "-").replace("–", "-")


def leaderboard(events, preds):
    board = {}
    for p in preds:
        ev = events[p["eid"]]
        if not ev["result"] or ev["issue"] == 0:
            continue
        b = board.setdefault(p["who"], {"n": 0, "sum": 0.0, "hit": 0, "exact": 0})
        b["n"] += 1
        b["sum"] += brier(p["p"], ev["result"])
        top = max(OUTCOMES, key=lambda k: p["p"][k])
        b["hit"] += int(top == ev["result"])
        b["exact"] += int(bool(ev["score"]) and norm_score(p["score"]) == norm_score(ev["score"]))
    rows = [dict(who=w, avg=b["sum"] / b["n"], **b) for w, b in board.items()]
    rows.sort(key=lambda x: (x["avg"], -x["n"]))
    return rows


def write_md(events, preds, rows, problems):
    lines = ["# 多模型足球赛果预测评测 · 积分榜", "", "数据来源：本仓库的存档与赛果表。", ""]
    if problems:
        lines += ["## 需要处理的问题", ""] + [f"- {x}" for x in problems] + [""]
    lines += ["## 累计积分榜（只算已有结果的场次）", ""]
    if rows:
        lines += ["| 排名 | 预测者 | 场次 | 平均 Brier（越低越准） | 方向猜中 | 比分猜中 |", "|---|---|---|---|---|---|"]
        for i, r in enumerate(rows, 1):
            lines.append(f"| {i} | {r['who']} | {r['n']} | {r['avg']:.3f} | {r['hit']}/{r['n']} | {r['exact']}/{r['n']} |")
        lines += ["", f"参照线：各猜 1/3 的均匀猜测 = {UNIFORM:.3f}。高于这条线，说明还不如瞎猜。", ""]
    else:
        lines += ["还没有已出结果的场次。", ""]
    lines += ["## 每场明细", ""]
    for ev in sorted(events.values(), key=lambda e: e["kickoff"]):
        ps = [p for p in preds if p["eid"] == ev["id"]]
        res = f"{ev['side']}{ev['result']} {ev['score']}".strip() if ev["result"] else "未赛"
        tag = "，练习赛不计入积分榜" if ev["issue"] == 0 else ""
        lines += [f"### {ev['id']} {ev['name']}（北京 {ev['kickoff']:%m-%d %H:%M}，结果：{res}{tag}）", ""]
        if not ps:
            lines += ["暂无提交。", ""]
            continue
        lines += [f"| 预测者 | {ev['side']}胜 | 平 | {ev['side']}负 | 比分 | Brier | 备注 |", "|---|---|---|---|---|---|---|"]
        for p in ps:
            b = f"{brier(p['p'], ev['result']):.3f}" if ev["result"] else "-"
            lines.append(f"| {p['who']} | {p['raw'][0]}% | {p['raw'][1]}% | {p['raw'][2]}% | {p['score']} | {b} | {p['note']} |")
        lines.append("")
    with open(os.path.join(OUT, "积分榜.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


CSS = """
body{margin:0;background:#F4F3EE;font-family:-apple-system,"PingFang SC","Hiragino Sans GB",sans-serif;color:#1F1E1B}
.card{width:1080px;box-sizing:border-box;margin:24px auto;background:#FFF;border-radius:20px;padding:48px 56px}
.kicker{font-size:22px;color:#6B6A64;margin:0 0 8px}
h1{font-size:40px;font-weight:600;margin:0 0 6px}
.sub{font-size:22px;color:#6B6A64;margin:0 0 32px}
.row{display:grid;grid-template-columns:150px 1fr 120px;gap:18px;align-items:center;margin:14px 0;font-size:24px}
.bar{display:flex;height:40px;border-radius:8px;overflow:hidden}
.bar span{display:flex;align-items:center;justify-content:center;color:#FFF;font-size:20px;white-space:nowrap}
.w{background:#185FA5}.d{background:#9C9A92}.l{background:#C2413B}
.legend{display:flex;gap:28px;font-size:20px;color:#6B6A64;margin:28px 0 0}
.legend i{display:inline-block;width:16px;height:16px;border-radius:4px;margin-right:8px;vertical-align:-2px}
.res{margin:28px 0 0;padding:18px 24px;background:#F4F3EE;border-radius:12px;font-size:24px}
table{width:100%;border-collapse:collapse;font-size:24px}
th{font-size:20px;color:#6B6A64;font-weight:400;text-align:left;padding:10px 8px;border-bottom:1px solid #DDD}
td{padding:16px 8px;border-bottom:1px solid #EEE}
td.num{font-variant-numeric:tabular-nums}
tr.ref td{color:#8A8880;font-size:20px}
.foot{font-size:18px;color:#8A8880;margin:24px 0 0}
"""


def bar(raw):
    parts = []
    for cls, v in zip(("w", "d", "l"), raw):
        if v > 0:
            label = f"{v}%" if v >= 8 else ""
            parts.append(f'<span class="{cls}" style="width:{v}%">{label}</span>')
    return '<div class="bar">' + "".join(parts) + "</div>"


def write_html(issue, events, preds, rows):
    e = html.escape
    label = "练习赛" if issue == 0 else f"第 {issue} 期"
    cards = []
    for ev in sorted((x for x in events.values() if x["issue"] == issue), key=lambda x: x["kickoff"]):
        key = (lambda p: brier(p["p"], ev["result"])) if ev["result"] else (lambda p: -p["p"]["胜"])
        ps = sorted((p for p in preds if p["eid"] == ev["id"]), key=key)
        body = []
        for p in ps:
            tail = f"{brier(p['p'], ev['result']):.3f}" if ev["result"] else (f"猜 {e(p['score'])}" if p["score"] else "")
            body.append(f'<div class="row"><b>{e(p["who"])}</b>{bar(p["raw"])}<span>{tail}</span></div>')
        if not ps:
            body.append('<p class="sub">还没有提交。</p>')
        res = ""
        if ev["result"]:
            res = f'<div class="res">实际结果：{e(ev["side"])}{e(ev["result"])}　{e(ev["score"])}　（右侧数字为本场 Brier 分，越低越准）</div>'
        cards.append(
            f'<div class="card"><p class="kicker">多模型足球赛果预测评测 · {label}</p>'
            f'<h1>{e(ev["name"])}</h1><p class="sub">北京时间 {ev["kickoff"]:%m月%d日 %H:%M} 开球 · 常规时间赛果</p>'
            + "".join(body)
            + f'<div class="legend"><span><i class="w"></i>{e(ev["side"])}胜</span><span><i class="d"></i>平局</span><span><i class="l"></i>{e(ev["opp"])}胜</span></div>'
            + res + "</div>"
        )
    if rows and issue != 0:
        trs = "".join(
            f'<tr><td>{i}</td><td><b>{e(r["who"])}</b></td><td class="num">{r["avg"]:.3f}</td>'
            f'<td class="num">{r["hit"]}/{r["n"]}</td><td class="num">{r["exact"]}/{r["n"]}</td></tr>'
            for i, r in enumerate(rows, 1)
        )
        cards.append(
            f'<div class="card"><p class="kicker">多模型足球赛果预测评测 · 第 {issue} 期后</p><h1>累计积分榜</h1>'
            '<p class="sub">平均 Brier 分越低越准</p><table><tr><th>排名</th><th>预测者</th><th>平均 Brier</th><th>方向猜中</th><th>比分猜中</th></tr>'
            + trs
            + f'<tr class="ref"><td></td><td>参照：各猜 1/3</td><td class="num">{UNIFORM:.3f}</td><td></td><td></td></tr></table>'
            '<p class="foot">Brier 分 = 三个结果上（预测概率 − 实际）² 之和，范围 0–2。只评估判断准确度，不构成任何投注建议。</p></div>'
        )
    doc = f'<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><title>多模型足球赛果预测评测 {label}</title><style>{CSS}</style></head><body>{"".join(cards)}</body></html>'
    path = os.path.join(OUT, f"第{issue:02d}期卡片.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(doc)
    return path


def main():
    os.makedirs(OUT, exist_ok=True)
    events, preds, problems = load()
    if not events:
        sys.exit("events.csv 里还没有场次。")
    issue = int(sys.argv[1]) if len(sys.argv) > 1 else max(ev["issue"] for ev in events.values())
    rows = leaderboard(events, preds)
    write_md(events, preds, rows, problems)
    through_issue = [pred for pred in preds if events[pred['eid']]['issue'] <= issue]
    path = write_html(issue, events, preds, leaderboard(events, through_issue))
    print(f"有效提交 {len(preds)} 条，正式积分榜上已计分的预测者 {len(rows)} 个（练习赛不计入）。")
    for x in problems:
        print("  ! " + x)
    print("已生成：outputs/积分榜.md")
    print(f"已生成：{os.path.relpath(path, BASE)}（浏览器打开后截图）")


if __name__ == "__main__":
    main()
