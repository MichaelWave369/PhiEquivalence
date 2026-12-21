import Mathlib.LinearAlgebra.Matrix.NonsingularInverse
import Mathlib.Algebra.Module.LinearMap.Basic

namespace PhiEquivalence

theorem equality_laws {α : Type} :
    (∀ a : α, a = a) ∧ (∀ a b : α, a = b → b = a) ∧
    (∀ a b c : α, a = b → b = c → a = c) := by
  exact ⟨fun _ => rfl, fun _ _ h => h.symm, fun _ _ _ a b => a.trans b⟩

def SameObs {α β : Type} (f : α → β) (a b : α) : Prop := f a = f b

theorem observation_equivalence {α β : Type} (f : α → β) :
    Equivalence (SameObs f) := by
  exact ⟨fun _ => rfl, fun h => h.symm, fun a b => a.trans b⟩

theorem total_composition {A B C D : Type} (f : A → B) (g : B → C) (h : C → D) :
    id ∘ f = f ∧ f ∘ id = f ∧ (h ∘ g) ∘ f = h ∘ (g ∘ f) := by
  exact ⟨rfl,rfl,rfl⟩

theorem inverse_bijective_and_unique {A B : Type} (f : A → B) (g : B → A)
    (left : ∀ x, g (f x) = x) (right : ∀ y, f (g y) = y) :
    Function.Bijective f ∧ (∀ (k : B → A), (∀ y, f (k y) = y) → k = g) := by
  have inj : Function.Injective f := by
    intro x y h
    calc
      x = g (f x) := (left x).symm
      _ = g (f y) := congrArg g h
      _ = y := left y
  refine ⟨⟨inj, fun y => ⟨g y,right y⟩⟩, ?_⟩
  intro k hk
  funext y
  exact inj ((hk y).trans (right y).symm)

theorem preserved_composes {A B C V : Type} (f : A → B) (g : B → C)
    (i : A → V) (j : B → V) (k : C → V) (p : ∀ a, j (f a) = i a)
    (q : ∀ b, k (g b) = j b) :
    ∀ a, k ((g ∘ f) a) = i a := fun a => (q (f a)).trans (p a)

theorem consistent_fiber_unique_iff_kernel_trivial {V W : Type}
    [AddCommGroup V] [Module ℚ V] [AddCommGroup W] [Module ℚ W]
    (f : V →ₗ[ℚ] W) (x₀ : V) (y : W) (consistent : f x₀ = y) :
    (∀ x, f x = y → x = x₀) ↔ (∀ k, f k = 0 → k = 0) := by
  constructor
  · intro unique k hk
    have hy : f (k + x₀) = y := by rw [map_add, hk, zero_add, consistent]
    exact add_right_cancel (by simpa only [zero_add] using unique (k + x₀) hy :
      k + x₀ = 0 + x₀)
  · intro trivial x hx
    have hz : f (x - x₀) = 0 := by rw [map_sub, hx, consistent, sub_self]
    exact sub_eq_zero.mp (trivial (x-x₀) hz)

theorem observation_refinement {A B C : Type} (f : A → B) (g : A → C)
    (x y : A) (h : SameObs (fun a => (f a, g a)) x y) :
    SameObs f x y := congrArg Prod.fst h

theorem glue_unique_on_union {A B : Type} (s t : A → Prop) [DecidablePred s]
    (u v : A → B) (overlap : ∀ x, s x → t x → u x = v x) :
    ∃ w : A → B,
      (∀ x, s x → w x = u x) ∧ (∀ x, t x → w x = v x) ∧
      (∀ z : A → B, (∀ x, s x → z x = u x) → (∀ x, t x → z x = v x) →
       ∀ x, s x ∨ t x → z x = w x) := by
  let w : A → B := fun x => if s x then u x else v x
  have left : ∀ x, s x → w x = u x := fun x hx => by simp [w,hx]
  have right : ∀ x, t x → w x = v x := by
    intro x tx
    by_cases sx : s x
    · exact (left x sx).trans (overlap x sx tx)
    · simp [w,sx]
  refine ⟨w,left,right,?_⟩
  intro z l r x hx
  cases hx with
  | inl sX => exact (l x sX).trans (left x sX).symm
  | inr tX => exact (r x tX).trans (right x tX).symm

theorem rational_similarity_trace_det {ι : Type} [Fintype ι] [DecidableEq ι]
    (P A : Matrix ι ι ℚ) (hp : IsUnit P) :
    Matrix.trace (P⁻¹ * A * P) = Matrix.trace A ∧
    Matrix.det (P⁻¹ * A * P) = Matrix.det A :=
  ⟨Matrix.trace_conj' hp A,Matrix.det_conj' hp A⟩

theorem finite_structure_from_witness {A B : Type} [Fintype A] [Fintype B]
    (R : A → A → Prop) (S : B → B → Prop) (f : A → B) (g : B → A)
    (left : ∀ x, g (f x) = x) (right : ∀ y, f (g y) = y)
    (preserves : ∀ x y, R x y ↔ S (f x) (f y)) :
    ∃ e : A ≃ B, ∀ x y, R x y ↔ S (e x) (e y) := by
  let e : A ≃ B := ⟨f,g,left,right⟩
  exact ⟨e,preserves⟩

#print axioms equality_laws
#print axioms observation_equivalence
#print axioms total_composition
#print axioms inverse_bijective_and_unique
#print axioms preserved_composes
#print axioms consistent_fiber_unique_iff_kernel_trivial
#print axioms observation_refinement
#print axioms glue_unique_on_union
#print axioms rational_similarity_trace_det
#print axioms finite_structure_from_witness

end PhiEquivalence
