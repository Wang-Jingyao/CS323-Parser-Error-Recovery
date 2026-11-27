import csv, pathlib, subprocess, json
P=pathlib.Path(__file__).resolve().parents[1]
import os
os.chdir(P)
headers='case_id,category,strategy,parser_returned,aborted,consumed_eof,lexer_error_count,parser_error_count,post_error_construct_found,parse_tree_file,exception_type,notes'.split(',')
def execute(id,cat,path,out):
 pathlib.Path(out,'examples').mkdir(parents=True,exist_ok=True)
 rows=[]
 for strategy in ['default','bail']:
  cmd=['java','-cp','build/classes:libs/antlr-4.13.2-complete.jar','RecoveryExperiment',id,cat,strategy,str(path),out]
  try:
   p=subprocess.run(cmd,text=True,capture_output=True,timeout=30)
   with open('results/execution.log','a') as f:f.write(json.dumps(cmd)+'\n'+p.stdout+p.stderr)
   p.check_returncode()
   values=next(csv.reader([p.stdout.strip()]))
   if len(values)!=len(headers):raise ValueError('Malformed driver CSV')
   row=dict(zip(headers,values))
  except (subprocess.SubprocessError,OSError,ValueError,StopIteration) as e:
   row=dict.fromkeys(headers,'unknown')
   row.update(case_id=id,category=cat,strategy=strategy,parser_returned='false',aborted='unknown',parse_tree_file='',exception_type=type(e).__name__,notes=str(e))
   with open('results/execution.log','a') as f:f.write(json.dumps(cmd)+' FAILURE '+repr(e)+'\n')
  rows.append(row)
  journal=pathlib.Path(out,'run_journal.csv')
  with journal.open('a',newline='') as f:
   w=csv.DictWriter(f,fieldnames=headers)
   if f.tell()==0:w.writeheader()
   w.writerow(row)
 return rows
def save(path,rows,fields):
 with open(path,'w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def source(body):return 'int main() {\n'+body+'\nreturn 0;\n}\nint sentinel() { return 777; }\n'
base=source('int x = 1;\nx = x + 2;')
pathlib.Path('testcases/valid/smoke.spl').write_text(base)
pathlib.Path('testcases/invalid/A1.spl').write_text(source('int x = 1\nx = x + 2;'))
pathlib.Path('results/execution.log').write_text('')
for out in ['results','results/smoke','results/controls']:
 pathlib.Path(out).mkdir(exist_ok=True)
 pathlib.Path(out,'run_journal.csv').write_text('')
 pathlib.Path(out,'diagnostics.csv').write_text('case_id,strategy,source,line,column,message\n')
smoke=execute('valid','valid','testcases/valid/smoke.spl','results/smoke')+execute('A1','A','testcases/invalid/A1.spl','results/smoke')
assert all(r['parser_returned']=='true' and r['parser_error_count']=='0' and r['consumed_eof']=='true' and r['post_error_construct_found']=='true' for r in smoke[:2])
assert smoke[2]['parser_error_count']!='0' and smoke[3]['aborted']=='true'
save('results/smoke_results.csv',smoke,headers)
print('SMOKE PASS',flush=True)
# Each tuple: ID, valid body, mutated body, original fault lines, description.
cases=[
('A1','int x = 1;\nx = x + 2;','int x = 1\nx = x + 2;','2','Delete local declaration semicolon'),
('A2','int x = 1;\nx = (x + 2);','int x = 1;\nx = (x + 2;','3','Delete closing expression parenthesis'),
('A3','int a[2];\na[0] = 1;','int a[2;\na[0] = 1;','2','Delete array declaration closing bracket'),
('A4','int x = 1;\nif (x) { x = 2; }','int x = 1;\nif x) { x = 2; }','3','Delete if opening parenthesis'),
('B1','int x = 1;','int x = 1;;','2','Insert extra semicolon'),
('B2','int x = 1;\nx = 2;','int x = 1;\nx = , 2;','3','Insert comma before operand'),
('B3','int x = 1;','int int x = 1;','2','Duplicate type keyword'),
('B4','int a[2];','int a[2]];','2','Insert extra closing bracket'),
('C1','int x = 1;\nx = x * 2;','int x = 1;\nx = x * ;','3','Delete right multiplication operand'),
('C2','int x = 1;\nx = (2);','int x = 1;\nx = ();','3','Empty parenthesized expression'),
('C3','int a[2];\na[0] = 1;','int a[2];\na[] = 1;','3','Empty array index'),
('C4','int x = 1;\nx = 2;','int x = 1;\nx = * 2;','3','Invalid unary multiplication'),
('D1','int x = 1;\nx = (2);','int x = 1;\nx = (2];','3','Replace closing parenthesis with bracket'),
('D2','int a[2];\na[0] = 1;','int a[2];\na[0) = 1;','3','Replace index bracket with parenthesis'),
('D3','int x = 1;\n{ x = 2; }','int x = 1;\n{ x = 2; ]','3','Replace inner block closing brace with bracket'),
('D4','int x = 1;\n{ x = 2; }','int x = 1;\nx = 2; }','3','Remove inner block opening brace'),
('E1','int x = 1;\nx = x * 2;','int x = 1\nx = x * ;','2;3','Missing declaration semicolon and missing operand'),
('E2','int x = 1;\nx = 2;\nx = 3;','int x = 1;\nx = , 2;\nx = * 3;','3;4','Extra comma and invalid unary multiplication'),
('E3','int a[2];\na[0] = 1;','int a[2;\na[] = 1;','2;3','Missing declaration bracket and empty index'),
('E4','int x = 1;\nx = (2);\nx = x * 3;','int x = 1;\nx = (2];\nx = x * ;','3;4','Delimiter mismatch and missing operand')]
manifest=[];controls=[]
for id,valid,invalid,lines,desc in cases:
 good=pathlib.Path('testcases/valid',id+'.spl');good.write_text(source(valid))
 check=execute(id,'control',good,'results/controls');controls+=check
 assert all(r['parser_error_count']=='0' and r['lexer_error_count']=='0' and r['consumed_eof']=='true' and r['parser_returned']=='true' and r['post_error_construct_found']=='true' for r in check),id
 bad=pathlib.Path('testcases/invalid',id+'.spl');bad.write_text(source(invalid))
 manifest.append(dict(case_id=id,category=id[0],source_file=str(bad),description=desc,expected_error_lines=lines,post_error_construct='int sentinel() { return 777; }',notes='Valid control: '+str(good)+'; program/block/statement/expression rules; line-based fault annotation'))
save('manifest.csv',manifest,list(manifest[0]))
save('results/control_results.csv',controls,headers)
rows=[]
for m in manifest:rows+=execute(m['case_id'],m['category'],m['source_file'],'results')
save('results/raw_results.csv',rows,headers)
assert len(rows)==40 and len({(r['case_id'],r['strategy']) for r in rows})==40
assert all(r['exception_type'] in ('','ParseCancellationException') for r in rows), 'Runtime failures retained in raw_results.csv and run_journal.csv'
assert all(r['lexer_error_count']=='0' for r in rows)
assert all(r['parser_error_count']!='0' if r['strategy']=='default' else r['aborted']=='true' for r in rows)
print('PASS: 40 invalid runs, 40 valid-control runs, 4 smoke runs',flush=True)
