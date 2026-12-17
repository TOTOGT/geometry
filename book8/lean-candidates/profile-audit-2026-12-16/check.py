from math import sqrt,isclose,log10
x=1/3
raw=10**(1.5*log10(x))
scale=2.62/10**(1.5*log10(x))
assert isclose(raw,1/(3*sqrt(3))) and isclose(raw*scale,2.62)
print(raw,scale,raw*scale)
