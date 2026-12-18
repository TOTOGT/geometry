from check import check
assert not check('clean.jsonl',['clean'])['clean']['axioms']
def reject(p,n,msg):
 try:check(p,n)
 except ValueError as e:
  if msg not in str(e):raise
 else:raise ValueError('control unexpectedly accepted')
reject('dirty.jsonl',['indirect'],'unexpected axiom')
reject('clean.jsonl',['indirect'],'root mismatch')
reject('clean.jsonl',['clean','clean'],'root mismatch')
print('4 controls passed')
