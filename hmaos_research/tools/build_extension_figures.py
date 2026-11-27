"""Scientific figures sourced only from the verified numerical snapshot."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]


def build():
    snapshot = json.loads((ROOT / 'docs/VERIFIED_RESULTS.json').read_text())
    destination = ROOT / 'results/figures'
    destination.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False,
                         'svg.hashsalt': 'hmaos-october-2026'})
    groups = snapshot['reports']['evidence_replay']['by_site_year']
    labels, coverage = [], []
    for key, group in groups.items():
        site, crop, year = key.split(':')
        labels.append(f"{'Colorado' if site == 'colorado_lirf' else 'Texas'} {crop}, {year}")
        coverage.append(100 * group['hmaos']['advice_coverage'])
    fig, ax = plt.subplots(figsize=(7.2, 3.7), constrained_layout=True)
    ax.barh(labels, coverage, color='#326a87')
    for index, value in enumerate(coverage):
        ax.text(value + 0.4, index, f'{value:.1f}%', va='center', fontsize=9)
    ax.set_xlim(0, max(coverage) + 6)
    ax.set_xlabel('Advice coverage under the declared contract (%)')
    ax.invert_yaxis()
    ax.set_title('Naturally intermittent public observations; HMAOS = equally gated rule', fontsize=10)
    for extension in ('png', 'svg'):
        output = destination / f'evidence_coverage.{extension}'
        fig.savefig(output, dpi=210, metadata={'Date': None} if extension == 'svg' else None)
        if extension == 'svg':
            output.write_text('\n'.join(line.rstrip() for line in output.read_text().splitlines()) + '\n')
    plt.close(fig)
    crop = snapshot['reports']['crop_response']
    rows = list(crop['by_treatment'].values())
    observed = [r['observed_grain_mean_kg_ha'] / 1000 for r in rows]
    predictions = [r['model_grain_kg_ha'] / 1000 for r in rows]
    fig, ax = plt.subplots(figsize=(6.2, 4.0), constrained_layout=True)
    ax.scatter(observed, predictions, label='Water-to-grain model', color='#326a87', s=36)
    ax.scatter(observed, [crop['training_mean_grain_kg_ha'] / 1000] * len(rows),
               label='2012 mean baseline', marker='x', color='#a7553f', s=38)
    low = min(observed + predictions) - 0.5
    high = max(observed + predictions + [crop['training_mean_grain_kg_ha'] / 1000]) + 0.5
    ax.plot([low, high], [low, high], linestyle='--', linewidth=1, color='gray')
    ax.set_xlim(low, high)
    ax.set_ylim(low, high)
    ax.set_xlabel('Measured treatment-mean grain (t/ha, 15.5% moisture)')
    ax.set_ylabel('Predicted grain (t/ha)')
    ax.set_title('Held-out 2013 maize; parameters fitted in 2012', fontsize=11)
    ax.legend(frameon=False, fontsize=9)
    for extension in ('png', 'svg'):
        output = destination / f'crop_response_holdout.{extension}'
        fig.savefig(output, dpi=210, metadata={'Date': None} if extension == 'svg' else None)
        if extension == 'svg':
            output.write_text('\n'.join(line.rstrip() for line in output.read_text().splitlines()) + '\n')
    plt.close(fig)
    print('Wrote two snapshot-derived scientific figures (PNG and SVG)')

if __name__ == '__main__':
    build()
