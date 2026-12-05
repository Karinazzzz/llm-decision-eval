"""多模型足球赛果预测评测 · 从archives汇总预测，并计分出图

用法：
    python3 scripts/aggregate.py

读取 archives/*.md，从每个 AI 的回答里提取三项概率和最可能比分，
重新生成 predictions.csv，然后自动运行 score.py。
predictions.csv 由本脚本生成，不用手填；要改数据，改存档原文。

存档格式（模板见 archives/第01期.md）：
    ## E01 皇马 vs RB 莱比锡          ← 二级标题以场次ID开头
    ### DeepSeek｜2026-10-21 14:30     ← 预测者｜拿到回答的北京时间｜备注（可选）
    （粘贴 AI 的完整回答）
"""
import csv
import glob
import os
import re
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import score  # noqa: E402
H2 = re.compile(r"^##\s+(E\d+(?:\s*[,，、]\s*E\d+)*)")
SEG = re.compile(r"【场次】\s*(E\d+)")
H3 = re.compile(r"^###\s+(.+)$")


def opponent_names(events):
    return {eid: (ev["side"], ev["opp"], ev.get("home", "")) for eid, ev in events.items()}


def extract(text, side, opp, home=""):
    """Read labelled outcomes and express goals from the nominated team's perspective."""
    names = {side: "win", opp: "loss"}
    if home in names:
        away = opp if home == side else side
        names.update({"主": names[home], "客": names[away],
                      "主队": names[home], "客队": names[away]})
    if "AEK雅典" in names:
        names["AEK"] = names["AEK雅典"]
    teams = "|".join(re.escape(name) for name in sorted(names, key=len, reverse=True))
    field = re.search(r"【概率】([^【]+)", text)
    if not field:
        return None, "", "缺少概率字段"
    raw = field.group(1).strip()
    pattern = rf"(?:(?P<team>{teams})胜|(?P<draw>平局?))\s*[:：]?\s*(?P<value>\d{{1,3}})\s*[%％]"
    values = {}
    for match in re.finditer(pattern, raw):
        key = "draw" if match["draw"] else names[match["team"]]
        if key in values:
            return None, "", "重复的概率标签，请复核"
        values[key] = int(match["value"])
    # Every percentage must be part of exactly one labelled outcome.
    residue = re.sub(pattern, "", raw)
    if set(values) != {"win", "draw", "loss"} or re.search(r"[0-9%％]", residue):
        return None, "", "不能唯一确定三项概率的球队顺序，请复核"

    score_field = re.search(r"【最可能比分】([^【\n]+)", text)
    goals = ""
    if score_field:
        match = re.fullmatch(rf"\s*({teams})\s*(\d+)\s*[-–—:：比]\s*(\d+)\s*({teams})\s*", score_field[1])
        if not match or names[match[1]] == names[match[4]]:
            return None, "", "比分球队顺序不明确，请复核"
        left, right = match[2], match[3]
        if names[match[1]] == "loss":
            left, right = right, left
        goals = f"{left}-{right}"
    return [values["win"], values["draw"], values["loss"]], goals, ""


def parse_archive(path, opps):
    rows, problems = [], []
    eid, head, buf = None, None, []

    def flush():
        if not (eid and head):
            return
        parts = [p.strip() for p in re.split(r"[｜|]", head)]
        who = parts[0]
        when = parts[1] if len(parts) > 1 else ""
        note = parts[2] if len(parts) > 2 else ""
        body = "\n".join(buf).strip()
        if not body:
            return
        ids = re.split(r"\s*[,，、]\s*", eid)
        if len(ids) == 1:
            pieces = {eid: body}
        else:
            parts2 = SEG.split(body)
            pieces = dict(zip(parts2[1::2], parts2[2::2]))
        for one in ids:
            tag = f"{os.path.basename(path)} {one}/{who}"
            if one not in opps:
                problems.append(f"{tag}：场次ID 不在 events.csv 里")
                continue
            if one not in pieces:
                problems.append(f"{tag}：回答里没找到【场次】{one} 这一段")
                continue
            probs, sc, err = extract(pieces[one], *opps[one])
            if err:
                problems.append(f"{tag}：{err}")
                continue
            if not when:
                problems.append(f"{tag}：标题里缺少提交时间")
                continue
            rows.append([one, who, *probs, sc, when, note])

    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            m2, m3 = H2.match(line), H3.match(line)
            if m2:
                flush()
                eid, head, buf = m2.group(1), None, []
            elif m3:
                flush()
                head, buf = m3.group(1), []
            elif head is not None:
                buf.append(line)
    flush()
    return rows, problems


def main():
    events = score.load_events()
    opps = opponent_names(events)
    rows, problems = [], []
    for path in sorted(glob.glob(os.path.join(BASE, "archives", "*.md"))):
        r, p = parse_archive(path, opps)
        rows += r
        problems += p
    with open(os.path.join(BASE, "data", "predictions.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["场次ID", "预测者", "视角队胜", "平局", "视角队负", "最可能比分", "提交时间", "备注"])
        w.writerows(rows)
    print(f"从存档提取到 {len(rows)} 条预测，已写入 predictions.csv")
    for x in problems:
        print("  ! " + x)
    print()
    score.main()


if __name__ == "__main__":
    main()
