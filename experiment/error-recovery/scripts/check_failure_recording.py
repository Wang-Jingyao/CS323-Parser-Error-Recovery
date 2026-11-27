# Isolated fault injection: no synthetic rows enter experimental results.
import ast,csv,pathlib,subprocess,json,tempfile,os
from unittest.mock import patch
root=pathlib.Path(__file__).resolve().parents[1]
module=ast.parse((root/'scripts/run.py').read_text())
fn=next(n for n in module.body if isinstance(n,ast.FunctionDef) and n.name=='execute')
ns=dict(pathlib=pathlib,csv=csv,subprocess=subprocess,json=json)
ns['headers']='case_id,category,strategy,parser_returned,aborted,consumed_eof,lexer_error_count,parser_error_count,post_error_construct_found,parse_tree_file,exception_type,notes'.split(',')
exec(compile(ast.Module(body=[fn],type_ignores=[]),'execute','exec'),ns)
with tempfile.TemporaryDirectory(dir=root/'build') as tmp:
 os.chdir(tmp);pathlib.Path('results').mkdir()
 failures=[subprocess.TimeoutExpired('java',30),subprocess.CalledProcessError(2,'java'),FileNotFoundError('java')]
 for failure in failures:
  with patch.object(subprocess,'run',side_effect=failure):
   rows=ns['execute']('INJECTED','test','absent.spl','results')
  assert len(rows)==2 and all(r['exception_type']==type(failure).__name__ and r['post_error_construct_found']=='unknown' for r in rows)
 assert len(list(csv.DictReader(open('results/run_journal.csv'))))==6
os.chdir(root)
print('PASS: injected timeout, nonzero exit and missing executable each retained both strategy rows; isolated from experiment data')
