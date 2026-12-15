"""Independently check report outputs and plot the stated membership functions.

Run: python verify_report.py
Uses scalar piecewise interpolation, separately from compute_fuzzy.py.
"""
import contextlib
import io
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
T_SETS = [(0, 0, 15, 25), (15, 25, 35), (25, 35, 40, 40)]
H_SETS = [(0, 0, 30, 50), (30, 50, 70), (50, 70, 100, 100)]
RULES = [[0, 0, 1], [0, 1, 2], [1, 2, 2]]
CASES = [(10, 20), (20, 60), (25, 50), (32, 85), (40, 100)]


def membership(x, points):
    if len(points) == 3:
        a, b, d = points
        c = b
    else:
        a, b, c, d = points
    if b <= x <= c:
        return 1.0
    if a < x < b:
        return (x - a) / (b - a)
    if c < x < d:
        return (d - x) / (d - c)
    return 0.0


def evaluate(t, h, modified=False, count=11):
    t_sets = T_SETS[:2] + [(20, 30, 40, 40)] if modified else T_SETS
    levels = [0.0] * 3
    for i, a in enumerate(t_sets):
        for j, b in enumerate(H_SETS):
            k = RULES[i][j]
            levels[k] = max(levels[k], min(membership(t, a), membership(h, b)))
    grid = np.linspace(0, 100, count)
    weights = np.array([
        max(min(levels[k], membership(u, p)) for k, p in enumerate(H_SETS))
        for u in grid
    ])
    assert weights.sum() > 0
    return float(grid @ weights / weights.sum()), float(weights.sum())


if __name__ == '__main__':
    with contextlib.redirect_stdout(io.StringIO()):
        import compute_fuzzy as original
    for t, h in CASES:
        for modified in (False, True):
            result, denominator = evaluate(t, h, modified)
            assert abs(result - original.evaluate_fuzzy(t, h, modified)[0]) < 1e-10
            print(t, h, 'modified=', modified, 'output=', result, 'denominator=', denominator)
    print('Grid refinement:')
    for t, h in CASES:
        print(t, h, [(m, evaluate(t, h, count=m)[0]) for m in (11, 101, 1001)])
    for sets, high in ((T_SETS, 40), (H_SETS, 100)):
        for x in np.linspace(0, high, 1001):
            assert abs(sum(membership(x, p) for p in sets) - 1) < 1e-12
    print('All ten outputs agree; original input partitions cover the sampled domains.')

    fig, axes = plt.subplots(3, 1, figsize=(7, 8), constrained_layout=True)
    specs = [
        (T_SETS, 40, ['Cool ($A_1$)', 'Warm ($A_2$)', 'Hot ($A_3$)'], 'Temperature', 'Temperature (°C)'),
        (H_SETS, 100, ['Dry ($B_1$)', 'Normal ($B_2$)', 'Wet ($B_3$)'], 'Relative humidity', 'Humidity (%)'),
        (H_SETS, 100, ['Slow ($C_1$)', 'Medium ($C_2$)', 'Fast ($C_3$)'], 'Fan-speed command', 'Command (%)'),
    ]
    for ax, (sets, high, labels, title, xlabel) in zip(axes, specs):
        x = np.linspace(0, high, 1001)
        for points, label, color in zip(sets, labels, ['#2864B7', '#16804A', '#BD352F']):
            ax.plot(x, [membership(v, points) for v in x], label=label, color=color, linewidth=1.8)
            for edge in (0, high):
                if membership(edge, points) == 1:
                    ax.plot(edge, 1, 'o', color=color, markersize=4)
        ax.set(xlim=(-high * .02, high * 1.02), ylim=(-.04, 1.06), title=title,
               xlabel=xlabel, ylabel='Membership grade')
        ax.grid(alpha=.25)
        ax.legend(loc='center right', fontsize=9)
    fig.savefig(ROOT / 'src' / 'membership_verified.png', dpi=220)
    plt.close(fig)
