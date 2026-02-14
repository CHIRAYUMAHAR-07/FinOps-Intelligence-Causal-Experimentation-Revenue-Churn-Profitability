fig, axes = plt.subplots(1, 2, figsize=(16, 6), facecolor=DARK)
fig.suptitle('  VIZ 5: Iceberg Z-Order Clustering — 8 min → 34s Query Speedup',
             fontsize=14, fontweight='bold', color=WHITE, y=1.02)

ax5a = axes[0]; ax5a.set_facecolor(CARD)
bars = ax5a.bar(['Without Z-Order\n(Full scan)','With Z-Order\n(Clustered)'],
                [480, 34], color=[RED, GREEN], width=0.45, edgecolor=DARK)
for bar, label in zip(bars, ['8 min', '34s']):
    ax5a.text(bar.get_x()+bar.get_width()/2, bar.get_height()+5,
              label, ha='center', fontsize=18, fontweight='bold', color=WHITE)
ax5a.set_ylabel('Query Time (seconds)', color=GRAY)
ax5a.set_title(f'Query Runtime Reduction\n{int(480/34)}x speedup', color=WHITE, fontsize=13, fontweight='bold')
ax5a.set_ylim(0, 560)

ax5b = axes[1]; ax5b.set_facecolor(CARD)
files_total = 100
files_read  = int(files_total / (480/34))
skipped     = files_total - files_read

ax5b.barh(['Files Read (Z-Order)', 'Files Skipped'],
          [files_read, skipped], color=[GREEN, GRAY], height=0.4)
ax5b.set_title(f'Data File Skipping\n(Z-Order on customer_id, tx_date)',
               color=WHITE, fontsize=12, fontweight='bold')
ax5b.set_xlabel('Parquet Files', color=GRAY)
for i, v in enumerate([files_read, skipped]):
    ax5b.text(v+0.5, i, f'{v} files ({v}%)', va='center', fontsize=11, color=WHITE)

plt.tight_layout()
plt.savefig('/content/visuals/viz_05_zorder_speedup.png', dpi=150, bbox_inches='tight', facecolor=DARK)
plt.show(); print('VIZ 5 saved')