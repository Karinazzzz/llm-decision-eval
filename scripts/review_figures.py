"""Draw review flows, paired rates and E03 forecasts directly from the archives."""
from html import escape
from replay import ROOT, read
from score import load, brier

INK = '#18344b'
COLORS = ['#126d69', '#bd552d', '#4d56a3']


def text(x, y, value, size=18, color=INK, weight=500):
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
            f'fill="{color}">{escape(str(value))}</text>')


def save(name, title, height, body):
    picture = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 940 {height}">',
               f'<title>{escape(title)}</title>', '<rect width="100%" height="100%" fill="#f7f9fb"/>',
               '<g font-family="Arial, sans-serif">', text(30, 40, title, 25, INK, 700)]
    (ROOT/'assets'/name).write_text('\n'.join(picture+body+['</g></svg>'])+'\n')


def flow(rows, zh):
    changed = [r for r in rows if r['arm']=='B' and r['blind']!=r['final']]
    stops = [r for r in changed if r['final']=='SKIP']
    starts = [r for r in changed if r['blind']=='SKIP']
    switches = [r for r in changed if 'SKIP' not in (r['final'], r['blind'])]
    titles = ['撤回预测','新增预测','更换方向'] if zh else ['Withdrawn','New picks','Switched outcome']
    body = [text(32,185,len(changed),50,INK,700),text(32,218,'次改判' if zh else 'revisions')]
    y = 98
    for i, group in enumerate([stops, starts, switches]):
        top = y + (i-1)*32
        width = 7*len(group)
        correct = sum(r['blind' if i==0 else 'final']==r['actual'] for r in group)
        color = COLORS[i]
        body.append(f'<path d="M152 {y} C280 {y} 320 {top} 458 {top} v{width} C320 {top+width} 280 {y+width} 152 {y+width}Z" fill="{color}" opacity=".78"/>')
        body.append(text(482,top+width/2+6,f'{len(group)}  {titles[i]}',19,color,700))
        label = ('首答正确' if not i else '复核后正确') if zh else ('initially correct' if not i else 'correct after review')
        body.append(text(698,top+width/2+6,f'{correct} {label}',18))
        y += width
    save('revisions-zh.svg' if zh else 'revisions.svg',
         'B 组 · 同伴意见可见，价格固定' if zh else 'Group B · Peer feedback at fixed prices',375,body)


def rates(rows, zh):
    body = [text(35,78,'已作答命中率 (%)' if zh else 'Accuracy on picks (%)'),
            text(510,78,'空心为初答，实心为复核' if zh else 'Open circle = initial   /   Filled = revised')]
    for tick in range(58,69,2):
        y = 390-(tick-58)*28
        body.extend([text(44,y+6,tick),f'<path d="M80 {y}H885" stroke="#cbd8df"/>'])
    for tick in range(80,95,2):
        body.append(text(80+(tick-80)*56,420,tick))
    body.append(text(355,458,'作答覆盖率 (%)' if zh else 'Coverage (%)'))
    for arm,color in zip('ABC',COLORS):
        group = [r for r in rows if r['arm']==arm]
        points = []
        for stage in ['blind','final']:
            picks = [r for r in group if r[stage]!='SKIP']
            accuracy = sum(r[stage]==r['actual'] for r in picks)/len(picks)
            points.append((90+56*(100*len(picks)/len(group)-80),390-28*(100*accuracy-58)))
        (x,y),(end_x,end_y) = points
        body.extend([f'<path d="M{x} {y} L{end_x} {end_y}" stroke="{color}" stroke-width="4"/>',
                     f'<circle cx="{x}" cy="{y}" r="7" stroke="{color}" stroke-width="3" fill="white"/>',
                     f'<circle cx="{end_x}" cy="{end_y}" r="8" fill="{color}"/>',
                     text(x+15,y+6,arm,22,color,700)])
    save('coverage-zh.svg' if zh else 'coverage.svg',
         '复核前后，覆盖率和命中率怎样变化？' if zh else 'Coverage and accuracy before and after review',480,body)


def match():
    events, forecasts, _ = load()
    names = {'智谱GLM':'GLM','通义千问':'Qwen','豆包':'Doubao'}
    body = [text(30,78,'Model'),text(203,78,'Villa win',18,COLORS[0]),text(370,78,'Draw',18,COLORS[1]),
            text(562,78,'Man City win',18,COLORS[2]),text(810,78,'Brier')]
    def score(row):
        return brier(row['p'],events['E03']['result'])
    for i,row in enumerate(sorted((r for r in forecasts if r['eid']=='E03'),key=score)):
        y=97+i*40
        body.extend([text(30,y+22,names.get(row['who'],row['who'])),text(810,y+22,f'{score(row):.3f}')])
        x=180
        for percent,color in zip(row['raw'],COLORS):
            body.append(f'<rect x="{x}" y="{y}" width="{6*percent}" height="32" fill="{color}"/>')
            body.append(text(x+3*percent-18,y+22,f'{percent}%',17,'white'))
            x+=6*percent
    save('e03.svg','E03 · Aston Villa 2–1 Manchester City',480,body)


if __name__ == '__main__':
    pairs=read('review-pairs.csv')
    for chinese in (False,True):
        flow(pairs,chinese)
        rates(pairs,chinese)
    match()
