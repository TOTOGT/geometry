import Mathlib
-- Identity bridge: two independently written definitions of the same sequences.
-- PhatDemo.* is this project's own prelude (core Lean, written for the benchmark). Nat.fib and Nat.factorial are Mathlib's.
namespace PhatDemo
def fib : Nat → Nat
  | 0 => 0
  | 1 => 1
  | (n + 2) => fib n + fib (n + 1)
def fact : Nat → Nat
  | 0 => 1
  | (n + 1) => (n + 1) * fact n
end PhatDemo

theorem phat_bridge_fib : ∀ n : Nat, PhatDemo.fib n = Nat.fib n
  | 0 => by simp [PhatDemo.fib]
  | 1 => by simp [PhatDemo.fib]
  | (n + 2) => by rw [PhatDemo.fib, Nat.fib_add_two, phat_bridge_fib n, phat_bridge_fib (n + 1)]
#print axioms phat_bridge_fib

theorem phat_bridge_fact : ∀ n : Nat, PhatDemo.fact n = Nat.factorial n
  | 0 => by simp [PhatDemo.fact]
  | (n + 1) => by rw [PhatDemo.fact, Nat.factorial_succ, phat_bridge_fact n]
#print axioms phat_bridge_fact
