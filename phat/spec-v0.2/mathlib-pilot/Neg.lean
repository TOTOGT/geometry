import Mathlib
example : Nat.fib 12 = 145 := by norm_num [Nat.fib_add_two]
