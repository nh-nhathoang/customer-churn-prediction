"""Plotting helpers for main.ipynb. They only draw: all calculations stay in the notebook."""
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap

BLUE, ORANGE = '#257de0', '#f47230'
INK, MUTED, GRID = '#191919', '#666666', '#e6e6e6'
SHADES = ['#9cc4f2', '#4d94e6', '#0b3d7a']                       # light to dark
BLUES = LinearSegmentedColormap.from_list('blues', ['#eaf2fc', '#257de0', '#0b3d7a'])


def style(ax, title='', xlabel='', ylabel=''):
    """Same look for every chart: title on the left, light grid, no frame."""
    ax.set_title(title, loc='left', fontsize=11, color=INK)
    ax.set_xlabel(xlabel, color=MUTED)
    ax.set_ylabel(ylabel, color=MUTED)
    ax.grid(axis='y', color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ['top', 'right', 'left']:
        ax.spines[side].set_visible(False)
    ax.spines['bottom'].set_color(GRID)
    ax.tick_params(colors=MUTED, length=0)


def rate_bars(ax, table, title, xlabel='', overall=None, colors=BLUE, ylabel='Churn rate (%)', ymax=110):
    """One bar per row of a table with the columns 'rate' (0-1) and 'n'."""
    bars = ax.bar(table.index.astype(str), table['rate'] * 100, color=colors, edgecolor='white', width=0.72)
    for b, r, n in zip(bars, table['rate'], table['n']):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + ymax * 0.012, f'{r * 100:.0f}%\nn={n:,}',
                ha='center', va='bottom', fontsize=9, color=INK,
                bbox={'facecolor': 'white', 'edgecolor': 'none', 'pad': 0.5})
    if overall is not None:                                      # dashed line = average of all customers
        ax.axhline(overall * 100, color=MUTED, linestyle='--', linewidth=1, zorder=1.5)
    ax.set_ylim(0, ymax)
    style(ax, title, xlabel, ylabel)


def paired_bars(ax, table, title, ylabel, fmt, ylim, xlabel=''):
    """Two bars (blue, orange) per row of a table; one column per colour."""
    x, w = np.arange(len(table)), 0.38
    for k, (name, color) in enumerate(zip(table.columns, [BLUE, ORANGE])):
        bars = ax.bar(x + (k - 0.5) * w, table[name], width=w, color=color, edgecolor='white', label=name)
        for b, v in zip(bars, table[name]):
            ax.text(b.get_x() + b.get_width() / 2, v + ylim * 0.012, fmt.format(v), ha='center', fontsize=9, color=INK)
    ax.set_xticks(x)
    ax.set_xticklabels(table.index)
    ax.set_ylim(0, ylim)
    style(ax, title, xlabel, ylabel)
    ax.legend(frameon=False, loc='upper left', fontsize=9, labelcolor=INK)


def lines_by_group(ax, table, title, xlabel, ylabel):
    """One line per column, labelled at its right end."""
    x = np.arange(len(table))
    for name, color in zip(table.columns, SHADES):
        ax.plot(x, table[name], color=color, linewidth=2, marker='o', markersize=5)
        ax.text(x[-1] + 0.1, table[name].iloc[-1], name, fontsize=9, color=INK, va='center')
    ax.set_xticks(x)
    ax.set_xticklabels(table.index)
    ax.set_xlim(-0.2, len(table) - 0.1)
    ax.set_ylim(0, 100)
    style(ax, title, xlabel, ylabel)


def straight_line_check(ax, x, log_odds, label):
    """Points, the best straight line through them, and how well it fits (R squared)."""
    slope, intercept = np.polyfit(x, log_odds, 1)
    ends = np.array([x.min(), x.max()])
    ax.plot(ends, intercept + slope * ends, color=ORANGE, linewidth=2)
    ax.scatter(x, log_odds, s=45, color=BLUE, zorder=3)
    r2 = np.corrcoef(x, log_odds)[0, 1] ** 2
    style(ax, f'{label}: R² = {r2:.2f}')


def season_and_cohorts(monthly, by_month, sizes):
    """Top: active customers per month. Bottom: share of each cohort that buys in the same calendar month."""
    fig, (top, ax) = plt.subplots(2, 1, figsize=(13, 11), sharex=True, gridspec_kw={'height_ratios': [1, 3]})
    x = np.arange(len(monthly))
    top.bar(x, monthly['returning'], color=BLUE, edgecolor='white', label='returning customers')
    top.bar(x, monthly['first purchase'], bottom=monthly['returning'], color=ORANGE, edgecolor='white',
            label='first purchase in the data')
    top.set_ylim(0, 2100)
    style(top, 'Customers active per calendar month', ylabel='Active customers')
    top.legend(frameon=False, loc='upper left', ncol=2, labelcolor=INK)

    ax.imshow(by_month.values, cmap=BLUES, vmin=0, vmax=40, aspect='auto')
    for i, j in zip(*np.where(by_month.notna().values)):
        v = by_month.values[i, j]
        ax.text(j, i, f'{v:.0f}', ha='center', va='center', fontsize=8, color='white' if v > 15 else INK)
    style(ax, '% of each cohort that buys in that calendar month (blank = first month or earlier)',
          ylabel='Month of first purchase')
    ax.grid(False)
    ax.spines['bottom'].set_visible(False)
    ax.set_yticks(range(len(by_month)))
    ax.set_yticklabels([f'{c}  (n={int(sizes[c])})' for c in by_month.index], fontsize=9)
    ax.set_xticks(x)
    ax.set_xticklabels([str(c) for c in monthly.index], rotation=60, ha='right', fontsize=8)
    fig.tight_layout()


def selection_path(ax, table, keep, title):
    """Score after each removal step; the dashed line marks the chosen step."""
    x = np.arange(len(table))
    for name, color in zip(table.columns, [BLUE, ORANGE]):
        ax.plot(x, table[name], color=color, linewidth=2, marker='o', label=name)
        for xi, v in zip(x, table[name]):
            ax.text(xi, v + 0.004, f'{v:.3f}', ha='center', fontsize=9, color=INK,
                    bbox={'facecolor': 'white', 'edgecolor': 'none', 'pad': 1})
    ax.axvline(keep, color=INK, linewidth=1.2, linestyle='--', zorder=0)
    ax.set_xticks(x)
    ax.set_xticklabels(table.index)
    ax.set_ylim(0.70, 0.83)
    style(ax, title, ylabel='ROC-AUC (axis starts at 0.70)')
    ax.legend(frameon=False, loc='upper left', labelcolor=INK)


def coefficients(ax, coef, title):
    """Horizontal bars: orange raises churn risk, blue lowers it."""
    coef = coef.sort_values()
    ax.barh(coef.index, coef, color=[ORANGE if v > 0 else BLUE for v in coef], edgecolor='white', height=0.55)
    for i, v in enumerate(coef):
        ax.text(v + (0.03 if v > 0 else -0.03), i, f'{v:+.2f}', va='center',
                ha='left' if v > 0 else 'right', fontsize=9, color=INK)
    ax.axvline(0, color=INK, linewidth=1)
    ax.set_xlim(-1.05, 1.05)
    style(ax, title, 'Effect on churn risk (log-odds) of one standard deviation more')
    ax.grid(False)


def cost_curve(ax, thresholds, costs, chosen, title, ylabel):
    """Cost for every threshold, with the reference strategies marked."""
    at = dict(zip(np.round(thresholds, 2), costs))
    ax.plot(thresholds, costs, color=BLUE, linewidth=2)
    top = max(costs)
    for t, label, dx, dy in [(0.0, 'contact everyone', 0.02, 0.07), (chosen, f'chosen: {chosen}', -0.05, -0.08),
                             (0.5, 'default: 0.5', 0.03, -0.05), (1.0, 'contact nobody', -0.22, 0.08)]:
        ax.scatter(t, at[t], s=55, zorder=3, color=ORANGE if t == chosen else INK)
        ax.text(t + dx, at[t] + dy * top, f'{label}\ncost {at[t]:,}', fontsize=9, color=INK, va='center')
    ax.set_ylim(0, top * 1.2)
    style(ax, title, 'Threshold', ylabel)


def confusion(ax, matrix, title):
    """Confusion matrix with counts and the share of each actual group."""
    share = matrix / matrix.sum(axis=1, keepdims=True)
    ax.imshow(share, cmap=BLUES, vmin=0, vmax=1, aspect='auto')
    for i in range(2):
        for j in range(2):
            ax.text(j, i, f'{matrix[i, j]:,}\n{share[i, j]:.0%} of row', ha='center', va='center', fontsize=11,
                    color='white' if share[i, j] > 0.45 else INK)
    style(ax, title)
    ax.grid(False)
    ax.spines['bottom'].set_visible(False)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(['predicted: stays', 'predicted: churns'])
    ax.set_yticks([0, 1])
    ax.set_yticklabels(['actually\nstayed', 'actually\nchurned'])
