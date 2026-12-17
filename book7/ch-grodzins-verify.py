from itertools import product
from pathlib import Path
import json,hashlib
root=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def check(cond):
 if not cond:raise ValueError('chapter check failed')
def census(plan):
 stay=[35]*20
 retiring=[60]*20
 for k in plan:
  before=sum(stay+retiring)
  departing=sum(x+1 for x in retiring[:4])
  retiring=[x+1 for x in retiring[4:]]
  stay=[x+1 for x in stay]+[30]*k+[50]*(4-k)
  check(len(stay+retiring)==40 and sum(stay+retiring)==before+40-departing+30*k+50*(4-k))
 return sum(stay),sum(x<32 for x in stay)
count=0
for s in product(range(5),repeat=5):
 a,u=census(s)
 check(a+20*sum(s)==1840 and u==sum(s[-2:]))
 count+=1
check(count==3125 and census([4,0,0,0,0])==(1760,0) and census([0,0,0,0,4])==(1760,4))
check(1001-53==948 and 48*100==12*400 and 35-13==22)
page=(root/'ch-grodzins.html').read_bytes()
data=json.loads((root/'ch-grodzins.records.json').read_text())
check(sha(page)==data['html_sha256'])
check(sha((root/'Grodzins.lean').read_bytes())==data['lean_sha256'])
seen=set()
for r in data['records']:
 check(r['id'] not in seen and set(r['depends'])<=seen)
 check(page.count(('id="'+r['anchor']+'"').encode())==1)
 seen.add(r['id'])
print(count,'schedules checked,',len(seen),'record anchors checked. No historical or Lean validation.')
