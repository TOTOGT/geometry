import Std
namespace LAW3M
theorem radial (r u : Rat) :
    r*(1-r*r)+2*(r-1)*u = (r-1)*(2*u-r*(r+1)) := by
  grind
theorem moment (k r u : Rat) :
    r*(r-2*k*(r-1)*u) = r*r-2*k*r*(r-1)*u := by
  grind
theorem residual (k r u : Rat) :
    r*r-2*(r-1)*(r-1)*u-(r*r-2*k*r*(r-1)*u) = 2*(r-1)*u*(k*r-(r-1)) := by
  grind
theorem unitLoss (r u : Rat) :
    r*r-2*(r-1)*(r-1)*u-r*r = -2*(r-1)*(r-1)*u := by
  grind
theorem bodySign (r u : Rat) :
    r*r-2*(r-1)*(r-1)*u-(r*r-2*r*(r-1)*u) = 2*(r-1)*u := by
  grind
theorem unitsL (a m r w : Rat) :
    m*(a*r)*(a*r)*w = m*a*a*(r*r*w) := by
  grind
theorem unitsTorque (a f g m r w : Rat) :
    m*(2*(a*r)*(a*f)*w+(a*r)*(a*r)*g) = m*a*a*(2*r*f*w+r*r*g) := by
  grind
theorem action (b j : Rat) :
    b = j+(b-j) := by
  grind
theorem unitTorque (r u : Rat) :
    2*r*(r*(1-r*r)+2*(r-1)*u) = 2*r*r*(1-r*r)+4*r*(r-1)*u := by
  grind
theorem bodyTorque (b f r u : Rat) :
    2*f*(r-2*(r-1)*u)-2*u*f+2*r*(r-1)*u*b = (2*r-2*(2*r-1)*u)*f+2*r*(r-1)*u*b := by
  grind
theorem compare :
    (2*(3/2)-2*(2*(3/2)-1))*(-7/8)+2*(3/2)*(1/2)*(7/4) = (7/2 : Rat) := by
  decide
theorem cancelStep (f g r : Rat) :
    2*r*f-2*r*g = 2*r*(f-g) := by
  grind
theorem matching (b f j : Rat) :
    (j+f)-(b+f) = j-b := by
  grind
theorem singular :
    2*1-2*(2*1-1)*1 = (0 : Rat) := by
  decide
theorem budget (f g : Rat) :
    (f-g)+g = f := by
  grind
theorem outflow :
    (-16)+(-5) = (-21 : Rat) := by
  decide
end LAW3M
#print axioms LAW3M.radial
#print axioms LAW3M.moment
#print axioms LAW3M.residual
#print axioms LAW3M.unitLoss
#print axioms LAW3M.bodySign
#print axioms LAW3M.unitsL
#print axioms LAW3M.unitsTorque
#print axioms LAW3M.action
#print axioms LAW3M.unitTorque
#print axioms LAW3M.bodyTorque
#print axioms LAW3M.compare
#print axioms LAW3M.cancelStep
#print axioms LAW3M.matching
#print axioms LAW3M.singular
#print axioms LAW3M.budget
#print axioms LAW3M.outflow
