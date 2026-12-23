#!/usr/bin/env python3
"""Integer-only checks of full-key overhead bounds and low-fold criterion."""
def c_for(M):
    c=1
    while 3**c<2*M:c+=1
    return c
def folded_count(M,P):
    # enumerate least positive admissible lift for each residue.
    return sum((r if r%3 else r+M)<P for r in range(M))
known={4:9,5:13,6:22,7:39,8:71,9:136,10:264,11:521,12:1034,13:2058}
bases={4:11,5:14,6:16,7:18,8:20,9:22,10:25,11:27}
print("m c d lower upper improved_upper predicted observed")
for m in range(4,21):
    M=1<<m;d=M//4;c=c_for(M)
    assert c<=d
    if m<=15:
        assert folded_count(M,3**(c-1))<M
        assert folded_count(M,3**c)==M
        assert pow(3,d,M)==1
        assert (pow(3,d+c-1,M)-1)%M==(3**(c-1)-1)%M
    lo=d+c;hi=d+4*c-3
    improved=d+bases[c]-1 if c in bases else hi
    obs=known.get(m,"-")
    if isinstance(obs,int):assert lo<=obs<=improved
    print(m,c,d,lo,hi,improved,d+c+1,obs)
print("All listed integer checks passed. Observations are prior reports, not independently rerun here.")
