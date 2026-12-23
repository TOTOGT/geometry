import Mathlib

/-!
# Halving and the Collatz branch B over a commutative ring (blind draft, never compiled)

Pure ring algebra, no moduli.  If `2 * h = 1` in a commutative ring `R` then `x ↦ h * x` is a bijection
(halving).  A ring hom sends any halving element to any halving element (`halve_hom`), so it commutes with the
branches `A x = h x` and `B x = h (3 x + 1)`.  Used by `CollatzTower` with `R = ZMod (3^m)`.
-/

namespace RamanujanJordan.HalvingTower

def halveEquiv {R : Type*} [CommRing R] (h : R) (hh : 2 * h = 1) : R ≃ R where
  toFun x := h * x
  invFun x := 2 * x
  left_inv x := by
    show 2 * (h * x) = x
    rw [← mul_assoc, hh, one_mul]
  right_inv x := by
    show h * (2 * x) = x
    rw [← mul_assoc, mul_comm h 2, hh, one_mul]

theorem halveEquiv_apply {R : Type*} [CommRing R] (h : R) (hh : 2 * h = 1) (x : R) :
    halveEquiv h hh x = h * x := rfl

/-- The second Collatz branch `x ↦ (3x+1)/2`, with halving by `h`. -/
def bMap {R : Type*} [CommRing R] (h : R) (x : R) : R := h * (3 * x + 1)

theorem halve_hom {R S : Type*} [CommRing R] [CommRing S] (f : R →+* S) (h : R) (k : S)
    (hh : 2 * h = 1) (hk : 2 * k = 1) : f h = k := by
  have hf2 : f (2 : R) = (2 : S) := by
    rw [show (2 : R) = 1 + 1 by ring, map_add, map_one]
    ring
  have e : (2 : S) * f h = 1 := by
    rw [← hf2, ← map_mul, hh, map_one]
  calc f h = f h * (2 * k) := by rw [hk, mul_one]
    _ = (2 * f h) * k := by ring
    _ = k := by rw [e, one_mul]

theorem hom_halve {R S : Type*} [CommRing R] [CommRing S] (f : R →+* S) (h : R) (k : S)
    (hfk : f h = k) (x : R) : f (h * x) = k * f x := by
  rw [map_mul, hfk]

theorem hom_bMap {R S : Type*} [CommRing R] [CommRing S] (f : R →+* S) (h : R) (k : S)
    (hfk : f h = k) (x : R) : f (bMap h x) = bMap k (f x) := by
  have hf3 : f (3 : R) = (3 : S) := by
    rw [show (3 : R) = 1 + 1 + 1 by ring, map_add, map_add, map_one]
    ring
  unfold bMap
  rw [map_mul, hfk, map_add, map_mul, map_one, hf3]

end RamanujanJordan.HalvingTower
