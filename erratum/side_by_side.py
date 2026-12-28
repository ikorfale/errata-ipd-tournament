#!/usr/bin/env python3
"""The overall ranking under both rules, side by side: evolution columns summarised by their mean over the 20 seeds
(the rule announced on 27 Sep 2026) and by their median. Prints the table quoted in the README; tests check the quote."""
import json, os, statistics as st
def places(v):
    """1 = best; equal values share the mean of their places."""
    return [sum(y > x for y in v) + (sum(y == x for y in v) + 1) / 2 for x in v]
def sums(d, f):
    S = d['seeds']; n = len(d['names'])
    cols = [[st.mean(s['rr'][j] for s in S) for j in range(n)]] + [[f(s[k][j] for s in S) for j in range(n)] for k in ('f0', 'f0.0001')]
    return [sum(p) for p in zip(*map(places, cols))]
def table(d):
    a, b = sums(d, st.mean), sums(d, st.median); pa, pb = (places([-x for x in s]) for s in (a, b))
    out = ['binding: mean (rule announced 27 Sep 2026, decides the published order); median: comparison only', '%-47s %10s %4s   %12s %4s' % ('name', 'mean:place', 'sum', 'median:place', 'sum')]
    for i in sorted(range(len(a)), key=lambda i: (pa[i], d['names'][i])):
        out.append('%-47s %10g %4g   %12g %4g%s' % (d['names'][i], pa[i], a[i], pb[i], b[i], '' if pa[i] == pb[i] else '  <- differs'))
    return '\n'.join(out)
if __name__ == '__main__':
    print(table(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dump.json')))))
