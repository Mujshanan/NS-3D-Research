# NS3D-T03 — predictive sufficiency

## Research question

For a specified state class, representation P, observable Q, and horizon T,
when does equality of retained representations control the separation of
future observables?

```
P(X1) = P(X2)
    implies
sup_{0 <= t <= T} ||Q Φ^t(X1) - Q Φ^t(X2)|| <= ε
```

A representation is only being assessed relative to the declared state class,
observable, norm, time horizon, and tolerance. Predictive sufficiency is not
an unqualified property of a representation.

## Historical record: E15

The historical E15 note records a 3D incompressible Fourier–Galerkin setup
with:
- 52-dimensional state representation;
- 26 Fourier modes;
- 49 translation-quotient coordinates;
- 21 observables;
- four initial states.

The last recorded status was running. No final numerical result or completed
analysis is available in the recovered record. Observation times are missing.
The original notebook, coefficient arrays, state vectors, observable
definitions, solver settings, and raw output are not recovered. E15 is
therefore **HISTORICAL_REPORTED / UNRECOVERED**, not a completed result.

Do not infer observation times or reconstruct state vectors from the dimension
counts. Do not label a new run E15.

## New repository diagnostic

`ns3d.predictive_sufficiency.predictive_diameter` evaluates a supplied finite
collection of representations and predicted observables. For exact matching,
it groups pairs with exactly equal representation rows and computes the
maximum observable separation over the supplied time samples. A positive
matching tolerance instead uses pairwise Euclidean neighborhoods; this is not
an equivalence relation and must be reported as such.

`enrichment_diagnostic` checks that an enriched representation retains all
base coordinates and verifies, on the supplied finite sample, that its
exact-match pair set is a subset of the base pair set. The corresponding
empirical diameter cannot increase. This is a finite-sample monotonicity
check, not a PDE theorem and not proof that a chosen enrichment restores
predictive sufficiency.

## Requirements before a new Galerkin experiment

A new run must specify and archive:
1. Periodic domain, viscosity, Fourier mode set, truncation/projection rule,
   and nonlinear dealiasing convention.
2. Real/complex coefficient convention and incompressibility constraints.
3. Full state-vector serialization and the exact translation quotient map.
4. All 21 observable definitions, units/scales, and normalization.
5. Four initial states and exact initial matching conditions.
6. Observation times, integration method, step size/adaptivity, and tolerances.
7. Prediction observable Q, norm, horizon, and acceptance tolerance ε.
8. Raw trajectories, solver diagnostics, source hashes, environment, and
   independent checks.

Until these are recovered or newly specified, no numerical T03-E15 claim is
made.
