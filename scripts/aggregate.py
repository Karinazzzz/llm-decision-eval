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
GAP = r"[^\d/／%％]{0,6}?"
H3 = re.compile(r"^###\s+(.+)$")
PCT = r"[:：\s]*(\d{1,3})\s*[%％]"


def opponent_names(events):
    return {eid: (ev["side"], ev["opp"]) for eid, ev in events.items()}


def extract(text, side, opp):
    """返回 ([视角队胜, 平, 视角队负], 比分, 问题说明)"""
    lines = text.splitlines()
    i = next((k for k, l in enumerate(lines) if "概率" in l), None)
    if i is None:
        return None, "", "回答里没有【概率】那一行"
    line = " ".join(lines[i:i + 2])
    if re.search(r"(?:[-−－]\s*\d+|\d+[.,．]\d+|\d{4,})\s*[%％]", line):
        return None, "", "概率必须是 0 至 100 的整数"
    win = re.search(re.escape(side) + GAP + "胜" + PCT, line)
    draw = re.search("平局?" + PCT, line)
    lose = re.search(re.escape(opp) + GAP + PCT, line)
    if win and draw and lose:
        probs = [int(win.group(1)), int(draw.group(1)), int(lose.group(1))]
    else:
        nums = re.findall(r"(\d{1,3})\s*[%％]", line)
        if len(nums) < 3:
            return None, "", "没找到完整的三项概率"
        probs = [int(x) for x in nums[:3]]

    sline = next((l for l in text.splitlines() if "比分" in l), "")
    m = re.search(re.escape(side) + r"\s*(\d+)\s*[-–—:：比]\s*(\d+)", sline) or re.search(r"(\d+)\s*[-–—:：比]\s*(\d+)", sline)
    sc = f"{m.group(1)}-{m.group(2)}" if m else ""
    return probs, sc, ""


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
