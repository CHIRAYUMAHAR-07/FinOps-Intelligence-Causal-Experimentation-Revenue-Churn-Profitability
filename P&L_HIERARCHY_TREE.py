fig, ax = plt.subplots(figsize=(16, 8), facecolor=DARK)
ax.set_facecolor(CARD)
fig.suptitle('🔷  VIZ 4: P&L Hierarchy Tree (Recursive CTE SQL — BigQuery)',
             fontsize=14, fontweight='bold', color=WHITE)

level_colors = {1: YELLOW, 2: ORANGE, 3: ACCENT}
levels = df_pnl_tree.sort_values(['hierarchy_level','revenue'], ascending=[True,False])
for i, row in levels.iterrows():
    indent = (row['hierarchy_level'] - 1) * 0.15
    color  = level_colors.get(row['hierarchy_level'], GRAY)
    bar_w  = row['revenue'] / levels['revenue'].max() * 0.8
    y_pos  = list(levels.index).index(i)
    ax.barh(y_pos, bar_w, left=indent, color=color, alpha=0.85, height=0.7, edgecolor=DARK)
    label = f"{'  '*int(row['hierarchy_level']-1)}{row['node']}  ${row['revenue']/1e6:.1f}M  ({row['gross_margin_pct']:.1f}% margin)"
    ax.text(indent + 0.01, y_pos, label, va='center', fontsize=9, color=WHITE)

ax.set_yticks([])
ax.set_xticks([])
ax.set_title('Recursive CTE P&L Rollup: Region → BU → Company',
             color=WHITE, fontsize=12, pad=10)

patches = [mpatches.Patch(color=YELLOW,  label='Level 1: Company'),
           mpatches.Patch(color=ORANGE,  label='Level 2: Business Unit'),
           mpatches.Patch(color=ACCENT,  label='Level 3: Region')]
ax.legend(handles=patches, facecolor=CARD, labelcolor=WHITE, loc='lower right')

plt.tight_layout()
plt.savefig('/content/visuals/viz_04_pnl_hierarchy.png', dpi=150, bbox_inches='tight', facecolor=DARK)
plt.show(); print(' VIZ 4 saved')