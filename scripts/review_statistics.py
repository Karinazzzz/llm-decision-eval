"""Rebuild README statistics and the pooled outcome reliability diagram offline."""
from collections import Counter
from math import comb, sqrt

from replay import ROOT, read
from score import load


def compare(x, n, y, m):
    """Unadjusted Wald interval for the difference and two-sided Fisher exact p."""
    successes = x + y
    weights = [comb(n, k) * comb(m, successes - k)
               for k in range(max(0, successes - m), min(n, successes) + 1)]
    observed = comb(n, x) * comb(m, y)
    fisher = sum(w for w in weights if w <= observed) / sum(weights)
    a, b = x / n, y / m
    margin = 1.96 * sqrt(a * (1-a) / n + b * (1-b) / m)
    return a-b, a-b-margin, a-b+margin, fisher


def calibration():
    events, predictions, _ = load()
    bins = [[] for _ in range(5)]
    for row in predictions:
        event = events[row['eid']]
        if event['issue'] and event['result']:
            for outcome, probability in row['p'].items():
                bins[min(int(round(probability * 100)) // 20, 4)].append(
                    (probability, outcome == event['result']))
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 520 350" role="img">',
           '<title>Pooled outcome calibration across six fixtures</title>',
           '<rect width="520" height="350" fill="white"/>',
           '<g font-family="sans-serif" font-size="13" fill="#17263a">',
           '<text x="62" y="23">Observed frequency (%)</text>',
           '<text x="260" y="341" text-anchor="middle">Mean forecast probability (%)</text>']
    for tick in range(0, 101, 20):
        x, y = 62+4*tick, 293-2.5*tick
        svg.extend([f'<path d="M62 {y}H462 M{x} 43V293" stroke="#e0e5ea"/>',
                    f'<text x="52" y="{y+4}" text-anchor="end">{tick}</text>',
                    f'<text x="{x}" y="315" text-anchor="middle">{tick}</text>'])
    svg.append('<path d="M62 293L462 43" stroke="#667688" stroke-dasharray="5 4"/>')
    for group in bins:
        if group:
            p = sum(v for v, _ in group)/len(group)
            f = sum(hit for _, hit in group)/len(group)
            x, y = 62+400*p, 293-250*f
            svg.extend([f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{max(2, len(group)**0.5):.2f}" fill="#126e70"/>',
                        f'<text x="{x+11:.2f}" y="{y-5:.2f}">n={len(group)}</text>'])
    (ROOT/'assets'/'calibration.svg').write_text('\n'.join(svg+['</g></svg>'])+'\n')
    print("Probability counts by 20-point bin:", [len(b) for b in bins])


if __name__ == '__main__':
    pairs = read('review-pairs.csv')
    totals = Counter(r['arm'] for r in pairs)
    changed = Counter(r['arm'] for r in pairs if r['blind'] != r['final'])
    for a, b in [('B','C'), ('A','C'), ('A','B')]:
        d, lo, hi, p = compare(changed[a], totals[a], changed[b], totals[b])
        print(f'| {a} − {b} | {100*d:+.2f} | [{100*lo:+.2f}, {100*hi:+.2f}] | {p:.4f} |')
    order = ['HOME', 'DRAW', 'AWAY', 'SKIP']
    transitions = Counter((r['blind'], r['final']) for r in pairs if r['arm']=='B')
    for before in order:
        print('|', before, '|', ' | '.join(str(transitions[before, after]) for after in order), '|')
    calibration()
