from itertools import product
def T(x):return x//2 if x%2==0 else (3*x+1)//2
def off(w):
 d=b=0
 for c in reversed(w):
  d=2*d+(3**b if c else 0);b+=c
 return d
def itin(x,k):
 w=[]
 for _ in range(k):w.append(x%2);x=T(x)
 return tuple(w),x
total=0;positives=[];negatives=set()
for k in range(1,13):
 count=0
 for w in product((0,1),repeat=k):
  D=off(w);c=2**k-3**sum(w)
  if D%c==0:
   x=D//c
   assert itin(x,k)==(w,x),(w,x)
   if x>0:count+=1;positives.append((k,w,x))
   if x<0:negatives.add(x)
  total+=1
 print(k,count)
assert all(x in (1,2) for _,_,x in positives)
print('words checked',total,'positive periodic words',len(positives),'negative cycle members',sorted(negatives))
