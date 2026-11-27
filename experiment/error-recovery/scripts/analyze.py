import csv,pathlib,os
os.chdir(pathlib.Path(__file__).resolve().parents[1])
def read(p):return list(csv.DictReader(open(p)))
def save(p,rows):
 with open(p,'w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
rows=read('results/raw_results.csv');ds=read('results/diagnostics.csv');ms={m['case_id']:m for m in read('manifest.csv')}
loc=[]
for d in ds:
 targets=[int(x) for x in ms[d['case_id']]['expected_error_lines'].split(';')]
 distance=min(abs(int(d['line'])-x) for x in targets)
 loc.append(dict(d,nearest_fault_line_distance=distance,within_one_line=distance<=1))
save('results/localization.csv',loc)
summ=[]
for cat in 'ABCDE':
 for strategy in ['default','bail']:
  rs=[r for r in rows if r['category']==cat and r['strategy']==strategy]
  ls=[d for d in loc if ms[d['case_id']]['category']==cat and d['strategy']==strategy]
  summ.append(dict(category=cat,strategy=strategy,runs=len(rs),returned=sum(r['parser_returned']=='true' for r in rs),aborted=sum(r['aborted']=='true' for r in rs),eof=sum(r['consumed_eof']=='true' for r in rs),preserved=sum(r['post_error_construct_found']=='true' for r in rs),unknown=sum(r['post_error_construct_found']=='unknown' for r in rs),lexer_diagnostics=sum(int(r['lexer_error_count']) for r in rs),parser_diagnostics=sum(int(r['parser_error_count']) for r in rs),localized_diagnostics=sum(d['within_one_line'] for d in ls),diagnostic_denominator=len(ls)))
save('results/summary.csv',summ)
table='| Category | Strategy | Returned | EOF | Preserved | Parser diagnostics | Near fault |\n|---|---|---:|---:|---:|---:|---:|\n'
for s in summ:table+=f"| {s['category']} | {s['strategy']} | {s['returned']}/4 | {s['eof']}/4 | {s['preserved']}/4 | {s['parser_diagnostics']} | {s['localized_diagnostics']}/{s['diagnostic_denominator']} |\n"
pathlib.Path('results/comparison.md').write_text(table)
print(table)
