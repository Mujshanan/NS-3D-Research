# RIPS-E21-E post-run supplement: initial visibility versus temporal increase

**Status:** exploratory explanatory supplement, specified after the primary E21-E phase-enumeration run. It does not amend or replace the frozen E21-E primary endpoint or protocol.

## Motivation

The translated E21-E sensor layouts are not guaranteed to preserve E21-C's initial sensor-indistinguishability condition. Therefore the maximum-over-time endpoint can include separation already visible at t=0. This supplement explicitly separates initial visibility from subsequent increase.

## Frozen inputs

Use the same 24 E21-C pair definitions, N=48 model, baseline integration parameters and complete 189 phase layouts per pair. No new pair selection, threshold, or phase selection.

## Quantities

For each pair, density and phase, report:
- `D0`: normalized sensor RMS difference at t=0;
- `Dmax`: normalized maximum sensor RMS difference over the same 81 saved times;
- `excess=max(Dmax-D0,0)`: absolute increase above initial observed difference;
- `amplification=Dmax/max(D0,1e-30)`: descriptive ratio, potentially unstable when D0 is near zero.

Also report initial and maximum threshold crossings separately. E21-C's epsilon=0.01 remains a diagnostic threshold only.

## Interpretation

The primary E21-E endpoint remains Dmax. This supplement is descriptive and post-outcome. It must not be used to claim that a translated grid preserves an initially indistinguishable fibre. In particular, if D0 already exceeds epsilon for shifted phases, the Dmax threshold crossing is not evidence of future separation from an initially sensor-indistinguishable pair.

Phase translations are repeated observations of the same physical pairs, not independent samples. No all-pairs, continuum, universal sampling, or 3D conclusion.
