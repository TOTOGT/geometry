namespace C
theorem c1 (a b s : Rat) : (2 - b*s) - 2*(1 + a*s) = -((b + 2*a + 1) * s) := by grind
theorem c2 (k s : Rat) (hk : k ≤ 0) : s * (-(k*s)) ≤ 0 := by grind
theorem c3 (r F Om Omd a k s c w wd : Rat) (hw : w = Om + a*s) (hwd : wd = Omd - a*k*s*c) :
    2*r*F*w + r*r*wd = (2*r*F*Om + r*r*Omd) + a*s*(2*r*F) + a*k*(r*r)*(s*c) := by subst hw; subst hwd; grind
theorem c4 (a k s c : Rat) : 2*(3/2)*(-7/8)*(1/3 + a*s) + (3/2)*(3/2)*(35/18 - a*k*s*c) = 7/2 - (21/8)*a*s - (9/2)*a*k*(s*c) := by grind
end C
