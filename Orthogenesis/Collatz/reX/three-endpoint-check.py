def T(x):return x//2 if x%2==0 else (3*x+1)//2
total=0
for n in range(13):
 for x in range(-2048,2049):
  y=x
  for _ in range(n):y=T(y)
  assert (y%3==0)==(x%(3*2**n)==0)
  total+=1
print(f"{total} signed integer/length combinations passed")
