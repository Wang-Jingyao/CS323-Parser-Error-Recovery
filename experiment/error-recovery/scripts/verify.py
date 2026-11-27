"""Read-only consistency checks for the saved experiment and report tables."""
from pathlib import Path
import collections
import csv

ROOT = Path(__file__).resolve().parents[1]

def read(relative):
    with (ROOT / relative).open(encoding='utf-8', newline='') as handle:
        return list(csv.DictReader(handle))

def main():
    rows = read('results/raw_results.csv')
    manifest = read('manifest.csv')
    diagnostics = read('results/diagnostics.csv')
    assert len(manifest) == 20
    assert collections.Counter(m['category'] for m in manifest) == dict.fromkeys('ABCDE', 4)
    expected = {(m['case_id'], strategy) for m in manifest for strategy in ('default', 'bail')}
    assert len(rows) == 40 and {(r['case_id'], r['strategy']) for r in rows} == expected
    categories = {m['case_id']: m['category'] for m in manifest}
    for m in manifest:
        assert (ROOT / m['source_file']).is_file()
        assert (ROOT / 'testcases/valid' / (m['case_id'] + '.spl')).is_file()
    for r in rows:
        assert r['category'] == categories[r['case_id']]
        assert (ROOT / r['parse_tree_file']).is_file()
        for source in ('lexer', 'parser'):
            count = sum(d['case_id'] == r['case_id'] and d['strategy'] == r['strategy'] and d['source'] == source for d in diagnostics)
            assert int(r[source + '_error_count']) == count
    summary = read('results/summary.csv')
    assert len(summary) == 10
    for s in summary:
        group = [r for r in rows if r['category'] == s['category'] and r['strategy'] == s['strategy']]
        assert int(s['runs']) == len(group)
        for field, key in [('returned', 'parser_returned'), ('aborted', 'aborted'), ('eof', 'consumed_eof'), ('preserved', 'post_error_construct_found')]:
            assert int(s[field]) == sum(r[key] == 'true' for r in group)
        assert int(s['parser_diagnostics']) == sum(int(r['parser_error_count']) for r in group)
    assert len(read('results/control_results.csv')) == 40
    assert len(read('results/smoke_results.csv')) == 4
    print('PASS: 20 cases, 40 unique main runs, diagnostics, summary, trees, 40 controls, 4 smoke runs. No files written.')

if __name__ == '__main__':
    main()
