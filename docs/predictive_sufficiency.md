# Predictive sufficiency and representation enrichment

## Definition

Let X be a declared admissible state set, Φ^t its evolution map on [0,T],
P:X→R^m a retained representation, and Q:X→Y a target observable. Define
predictive sufficiency at tolerance ε by

```
PS(P; Q, T, ε):
  for all X1,X2 in X,
  P(X1)=P(X2) implies
  sup_{0≤t≤T} ||Q(Φ^t(X1))-Q(Φ^t(X2))||Y ≤ ε.
```

The state class X, norm on Y, horizon T, and ε are part of the claim. A
finite collection of counterexamples can refute a universal claim over a
class if each state is admissible and the matching and prediction calculations
are valid. A finite collection of passing pairs cannot prove the universal
claim.

## Finite-sample diagnostic

For supplied states Xi, representation vectors pi=P(Xi), and sampled
predictions qi(tj)=Q(Φ^tj(Xi)), the repository computes the maximum pairwise
separation among exactly matching representation rows. A positive matching
tolerance defines a neighborhood-pair diagnostic, not exact fiber equality.

The empirical diameter is undefined (reported as null) when no matched pair
exists. This prevents a vacuous zero from being mistaken for evidence of
predictive sufficiency.

## Enrichment monotonicity

Let P+(X)=(P(X),H(X)). If P+(X1)=P+(X2), then P(X1)=P(X2). Therefore the
matched-pair set for P+ is a subset of the matched-pair set for P, and its
exact-fiber observable diameter cannot increase. This is a set-inclusion
fact; it does not establish that a selected H makes the diameter small enough
to meet ε.

## Representation transitions

A bound of the form

```
E_(k+1) ≤ G_k E_k + ε_k
```

requires a declared transition map, a bound G_k on propagation of incoming
representation error, and a local transition/approximation defect ε_k. These
constants must be justified for the specific transition and norm. They are
not implied by enrichment monotonicity.

## Scope

The current code is a finite-data diagnostic. It does not integrate the
Navier–Stokes equations, recover the historical E15 experiment, or prove
predictive sufficiency for an infinite-dimensional PDE state class.
