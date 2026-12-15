#!/usr/bin/env python3
"""A220849. Prova de AnctyEnly453, PR 280411. Execute com Python >=3.10, Git, Bash, GNU timeout e elan em Linux."""
import hashlib, json, os, pathlib, re, subprocess, sys, tempfile, time
P=pathlib.Path
A='bb906384fbdcbde843bc289d7c7e5e78751826a8'
F='9097e2f90e66d2f6244209cb1c07f7120d17ec53'
M='0df444a360eaa60ab8c11dca51a86af692955474'
R='oeis-a220849.R3'
N='OMA.R_oeis_a220849_R3.main'
target='auditedA220849'
paths=['reductions/'+R+'.lean']+[f'proofs/{R}.H{i}.lean' for i in range(1,4)]
def check(ok,msg):
 if not ok: raise RuntimeError(msg)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def git(p,*args): return subprocess.check_output(['git','-C',p,*args],text=True).strip()
def run(tag,cwd,*cmd,optional=False):
 t=time.monotonic()
 with (log/(tag+'.log')).open('wb') as f:
  print(tag,flush=True)
  rc=subprocess.call(cmd,cwd=cwd,stdout=f,stderr=subprocess.STDOUT)
 with (log/'commands.jsonl').open('a') as f:
  print(json.dumps(dict(tag=tag,cwd=str(cwd),cmd=list(map(str,cmd)),rc=rc,seconds=time.monotonic()-t)),file=f)
 check(optional or rc==0,f'{tag} failed ({rc})')
 return rc
def checkout(d,url,h,sparse=False):
 if not (d/'.git').is_dir():
  d.mkdir(parents=True,exist_ok=True)
  run(d.name+'-init',d,'git','init')
  run(d.name+'-remote',d,'git','remote','add','origin',url)
  if sparse:
   run('promisor',d,'git','config','remote.origin.promisor','true')
   run('filter',d,'git','config','remote.origin.partialclonefilter','blob:none')
 if not (d/'.git/HEAD').exists() or subprocess.call(['git','-C',d,'rev-parse','--verify','HEAD'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL):
  run(d.name+'-fetch',d,'git','fetch','--depth=1',*(['--filter=blob:none'] if sparse else []),'origin',h)
  if sparse:
   run('sparse',d,'git','sparse-checkout','set','--no-cone',*['/'+x for x in inputs])
  run(d.name+'-checkout',d,'git','checkout','--detach',h)
 check(git(d,'rev-parse','HEAD')==h,'wrong revision '+str(d))
def sources():
 for file,h in inputs.items():
  check(git(oma,'rev-parse',A+':'+file)==h==git(oma,'hash-object',file),file)
def axioms(data):
 allowed={'propext','Classical.choice','Quot.sound'}
 out={}
 for name in ['OMA.solutionH1','OMA.solutionH2','OMA.solutionH3',N,target]:
  reports=re.findall(r"^'"+re.escape(name)+r"' (does not depend on any axioms|depends on axioms: \[[^\]]*\])$",data,re.M)
  check(len(reports)==1,'missing or duplicate report '+name)
  ax=[] if reports[0].startswith('does') else reports[0].split('[')[1][:-1].replace(' ','').split(',')
  check(set(ax)<=allowed,str(ax))
  out[name]=ax
 return out
def compose():
 for i,path in enumerate(paths[1:],1):
  s=(oma/path).read_text()
  check(s.count('theorem OMA.solution :')==1,'unexpected proof')
  s=re.sub(r'\bA22\b',f'AuditA22H{i}',s).replace('theorem OMA.solution :',f'theorem OMA.solutionH{i} :')
  (fc/f'AuditH{i}.lean').write_text(s)
 (fc/'AuditRoot.lean').write_text(ROOT)
def main():
 for k in list(os.environ):
  if k.startswith(('OMA_','LEAN_PATH','LEAN_SRC_PATH','LEAN_TOOLCHAIN','ELAN_TOOLCHAIN','LAKE_PACKAGES_DIR','MATHLIB_CACHE')): del os.environ[k]
 checkout(oma,'https://github.com/AnctyEnly453/open-math-agents.git',A,True)
 sources()
 check(json.loads((oma/'data/catalog.json').read_text())['meta']['upstreamCommit']==F,'catalog')
 checkout(fc,'https://github.com/google-deepmind/formal-conjectures.git',F)
 check((fc/'lean-toolchain').read_text().strip()=='leanprover/lean4:v4.33.1','toolchain')
 for file in ['lean-toolchain','lake-manifest.json','lakefile.toml']:
  p=fc/file
  orig=subprocess.check_output(['git','-C',fc,'show',F+':'+file])
  check(p.read_bytes()==orig or (file=='lakefile.toml' and p.read_bytes()==orig+APPEND.encode()),file)
  (log/file).write_bytes(orig)
 run('version',fc,'lean','--version')
 check('819816b2e0a3bf405af45ae5c7af2491d8f5bee6' in (log/'version.log').read_text(),'Lean hash')
 packages=json.loads((fc/'lake-manifest.json').read_text())['packages']
 check(any(p['name']=='mathlib' and p['rev']==M for p in packages),'mathlib')
 if '--source' not in sys.argv: run('cache',fc,'lake','exe','cache','get',optional=True)
 run('precompile',fc,'lake','build','Mathlib')
 for p in packages:
  d=fc/'.lake/packages'/p['name']
  check(git(d,'rev-parse','HEAD')==p['rev'] and not git(d,'diff','HEAD','--name-only'),p['name'])
 check((fc/'lake-manifest.json').read_bytes()==(log/'lake-manifest.json').read_bytes(),'lock drift')
 passed=[]
 for path in paths:
  sources()
  verdict=log/(P(path).name+'.json')
  rc=run(P(path).name,oma,'bash','tools/check.sh',path,verdict,optional=True)
  passed.append(rc==0 and verdict.exists() and json.loads(verdict.read_text()).get('verdict')=='accepted')
 check(all(passed),'official checks '+str(passed))
 sources()
 run('reduction',fc,'lake','build','OMAReductions.R_oeis_a220849_R3')
 for a,b in [('OMAStatements/S_oeis_a220849.lean','statements/oeis-a220849.lean'),('OMAReductions/R_oeis_a220849_R3.lean',paths[0])]:
  check(sha(fc/a)==sha(oma/b),'staged '+a)
 compose()
 for f in sorted(fc.glob('Audit*.lean')): (log/f.name).write_bytes(f.read_bytes())
 for i in range(1,4):
  run('compose'+str(i),fc,'lake','env','lean','-o',f'.lake/build/lib/lean/AuditH{i}.olean',f'AuditH{i}.lean')
 run('root',fc,'lake','env','lean','AuditRoot.lean')
 result=axioms((log/'root.log').read_text())
 (log/'axioms.json').write_text(json.dumps(result,indent=2))
 sources()
 return 'VERIFIED'
APPEND = '\n[[lean_lib]]\nname = "OMAReductions"\nglobs = ["OMAReductions.+"]\nleanOptions = { autoImplicit = true, relaxedAutoImplicit = true }\n\n[[lean_lib]]\nname = "OMAStatements"\nglobs = ["OMAStatements.+"]\nleanOptions = { autoImplicit = true, relaxedAutoImplicit = true }\n'
ROOT = 'import AuditH1\nimport AuditH2\nimport AuditH3\n#print axioms OMA.solutionH1\n#print axioms OMA.solutionH2\n#print axioms OMA.solutionH3\n#print axioms OMA.R_oeis_a220849_R3.main\n\ntheorem auditedA220849 : ∀ m n : ℕ, 1 ≤ m → 1 ≤ n →\n    (∏ d ∈ m.divisors, ∏ e ∈ m.divisors.filter (· ≤ d), e) =\n    (∏ d ∈ n.divisors, ∏ e ∈ n.divisors.filter (· ≤ d), e) → m = n :=\n  OMA.R_oeis_a220849_R3.main OMA.solutionH1 OMA.solutionH2 OMA.solutionH3\n\n#print auditedA220849\n#print axioms auditedA220849\n'
inputs = {'proofs/oeis-a220849.R3.H1.lean': '9b71597199bc8892f69fa5fd3e8eedbff872fc01', 'proofs/oeis-a220849.R3.H2.lean': 'b5d9fe4bab1d63e0121b64d65904488f69bab583', 'proofs/oeis-a220849.R3.H3.lean': 'fff8cb7fd74bc9dd48e414557fa43ba7ea042f08', 'reductions/oeis-a220849.R3.lean': '49c85d5c5baec8b556fdd3bc97ca2887c01a1696', 'statements/oeis-a220849.lean': '280cf3961ec4cf2c06b21bd696d22cdc50a17b5a', 'tools/check.sh': '864d75360e4a66aa0722620cab84810742953221', 'tools/lint.py': 'eb668c302dfb3e2f68fd1913f303c6e759f6bbd5', 'tools/oma_audit.lean': '9015b86e89b0de2725b18088f46a3bdc330b3a7b', 'tools/oma_guard.lean': 'b706f59bb5a3532a0bbff16dc0ca4003d4095aa2', 'tools/oma_stage.lean': 'e0e6064c6c70e6e184a9186571a4a4131bfc128b', 'tools/proof_checkout.py': 'a76434322d636a059bee6892d474ebcd23d03242', 'data/catalog.json': '10e6e697b302cac7a54d10e514cf5295230a034a', 'data/extra2.json': 'f1023327246b38c6ee483d1b18d4270071dc0b2d', 'data/statements.json': 'ffda2d2d071e76c82c0c0eca8dfd2f56be7fc277'}
if __name__=='__main__':
 base=P('A220849-037').resolve()
 base.mkdir(exist_ok=True)
 oma=base/'oma'
 fc=oma/'.oma/formal-conjectures'
 log=P(tempfile.mkdtemp(dir=base,prefix='run-'))
 print(log,flush=True)
 state='BLOCKED'
 try:
  (log/'certificar.py').write_bytes(P(__file__).read_bytes())
  state=main()
 finally:
  (log/'status.json').write_text(json.dumps(dict(status=state,author='AnctyEnly453',commit=A,formal_conjectures=F,mathlib=M),indent=2))
  (log/'SHA256SUMS').write_text(''.join(sha(f)+'  '+f.name+'\n' for f in sorted(log.iterdir()) if f.is_file() and f.name!='SHA256SUMS'))
  print(state,flush=True)
