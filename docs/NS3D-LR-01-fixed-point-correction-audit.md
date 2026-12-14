# NS3D-LR-01 — Lei–Ren fixed-point correction audit

**Status:** preliminary source-based audit; not an independent proof verification  
**Target:** Lei–Ren, *A Simplified Proof of Finite-time Blowup of Navier–Stokes with Smooth Forcing*, arXiv:2611.41379v1, especially Sections 7–9  
**Comparison target:** OpenAI, *Finite Time Blowup for Navier–Stokes* (8 September 2026), especially Section 9 and Proposition 9.6  
**Branch:** \`research/ns3d-lr-01-fixed-point-audit\`  
**Claim boundary:** this artifact checks the stated quantitative architecture and records proof obligations. It does not validate every estimate in either manuscript, prove the blow-up theorem, or connect the finite-dimensional NS experiments to continuum regularity.

## 1. Executive finding

Lei–Ren's principal correction mechanism is not merely a shorter presentation of OpenAI's correction cycle. It changes the organization of the correction problem.

- OpenAI repeatedly updates the physical velocity and pressure, recomputes the complete residual, and applies an ordered correction cycle. Each cycle improves two residual orders by \(1/10\). The resulting increments are summed with shrinking cutoffs.
- Lei–Ren first encode the correction in source-coefficient variables. They construct a finite Fourier-truncated fixed point on each finite band/window, compare solutions on overlapping windows, and decode the central coefficients into one physical correction.

The critical quantitative engine is **Lei–Ren Theorem 8.1**, not a theorem in Section 7. Theorem 8.1 is a conditional finite-band lemma. Its application depends on the Section 7 source-map estimates, Lemma 8.3's localized row estimates, and Propositions 8.4–8.5 for coupled windows and common-cover comparison.

The cutoff arithmetic is correct:

\[
\varepsilon^{1/20}L^{33}
=\varepsilon^{1/20}
 \left(\varepsilon^{-1/1320}\right)^{33}
=\varepsilon^{1/20-33/1320}
=\varepsilon^{1/40}.
\]

This leaves a positive smallness exponent. Since \(\varepsilon_k=2^{-\delta k}\), it decays exponentially in \(k\), and therefore dominates any fixed polynomial factor in \(k\), provided the trial radius and all constants have the polynomial dependence asserted in the theorem's hypotheses.

**Preliminary verdict:** the scalar exponent mechanism is internally consistent. The hard verification target is not that arithmetic; it is the complete transfer of the Section 7 estimates into the hypotheses of Theorem 8.1 and then through the window-overlap and physical-decoding steps without losing uniformity, support, admissibility, or derivative control.

## 2. Exact source map and quantitative inputs

### 2.1 Source-coordinate equation

After initialization, Lei–Ren write the correction map as

\[
H_k(g)=f_k+E_kg+B_k(g,g),
\]

where:

- \(g\) is the trial source in coefficient coordinates;
- \(f_k\) is the initialized source;
- \(E_k\) is the linear correction residual;
- \(B_k\) is a symmetric bilinear map representing quadratic interactions.

The physical reconstruction is not this source equation itself. The source is decoded into velocity and pressure increments using the maps constructed earlier in the paper. The exact force-defect identity is given in (7.50); the reconstruction is summarized in (7.49).

### 2.2 The estimates that feed Theorem 8.1

The source-map estimates are established in Section 7. In the notation of the manuscript:

\[
\|E_kv\|_{H^m}
\le P_m(k)\varepsilon^{1/2-4\delta_0}
       \|v\|_{H^{m+33}},
\tag{7.47}
\]

and

\[
\|B_k(v,w)\|_{H^m}
\le P_m(k)\varepsilon^{1/5-4\delta_0}
\left(
\|v\|_{H^{m+33}}\|w\|_{H^{s_{\rm trial}}}
+
\|w\|_{H^{m+33}}\|v\|_{H^{s_{\rm trial}}}
\right).
\tag{7.48}
\]

Here \(0<\delta_0<1/200\), and \(P_m(k)\) denotes a polynomial whose coefficients and degree may depend on the fixed derivative order and construction data.

Both exponents are stronger than \(1/20\):

\[
\frac12-4\delta_0 > \frac12-\frac1{50}
=\frac{12}{25}>\frac1{20},
\]

\[
\frac15-4\delta_0 > \frac15-\frac1{50}
=\frac9{50}>\frac1{20}.
\]

Thus weakening both estimates to the common gain \(\varepsilon^{1/20}\) is legitimate at the level of exponents.

**Dependency:** the \(m+33\) loss is not an unexplained constant introduced only in Theorem 8.1. Section 7.4.4–7.4.5 accounts for the derivative costs in the linear and quadratic reconstructions. The stated accounting has two related bounds: the linear reconstruction uses \(1+3+3+4+2+1=14\) derivatives for decoding and the five correction rows, then a common ten-derivative shift, giving at most 24; the quadratic estimate separately records \(11+2+1+1+10=25\). Both are below the chosen allowance \(q=33\). The additional margin is part of the common Sobolev bookkeeping.

### 2.3 Localized estimates are separately required

Theorem 8.1 assumes localized versions of the linear and quadratic estimates, equations (8.2), with nested cutoffs \(\zeta,\widetilde\zeta\). Global estimates alone do not imply the collar iteration.

Lemma 8.3 is the bridge from the physical/source estimates to the localized row estimates. It relies on:

- the radial primitive and moment-support structure;
- the fixed outer slow boxes and auxiliary rectangles;
- the \(O(k^{-6})\) collar gaps;
- the \(O(k^{-7})\) displacement under the short extension;
- the same-label locality property of Lemma 7.7;
- the fixed finite stencil of neighboring scale bands.

The localization argument must be checked as a whole. In particular, it is not enough to verify the global Sobolev estimate and assume that multiplication by arbitrary cutoffs preserves it with the same support properties.

## 3. Theorem 8.1: finite solve on one band

### 3.1 Hypotheses

For each fixed \(m\ge s\), Theorem 8.1 assumes:

1. \(H_k(v)=f_k+E_kv+B_k(v,v)\), with \(E_k\) linear and \(B_k\) symmetric bilinear.
2. \(f_k\) is supported in \(K_k\) and has polynomial Sobolev norms at every fixed order.
3. The global estimates (8.1) hold with gain \(\varepsilon^{1/20}\) and derivative loss 33.
4. The localized estimates (8.2) hold for nested cutoffs.
5. Arbitrarily many nested collars fit between the source support and the exterior cutoff, with reciprocal gaps and fixed derivative norms bounded polynomially in \(k\).
6. The cutoff derivatives of every fixed order are polynomially bounded in \(k\).

These hypotheses are material. The theorem does not establish them from scratch; the application must derive them from Section 7 and Lemma 8.3.

### 3.2 Fourier truncation and contraction

Set

\[
L=\varepsilon^{-1/1320}.
\]

Let \(S_L\) be the smooth Fourier cutoff. On its range, Bernstein and the cutoff multiplication estimate give

\[
\|\chi g\|_{H^{m+33}}
\le P_m(k)L^{33}\|g\|_{H^m}.
\]

For the map

\[
\Phi(g)=S_LH_k(\chi g),
\]

polarization and (8.1) imply on the \(H^s\) trial ball

\[
\|\Phi(g)-\Phi(h)\|_{H^s}
\le
P_s(k)\varepsilon^{1/20}L^{33}(1+R_k)
\|g-h\|_{H^s}.
\]

With the selected cutoff,

\[
\varepsilon^{1/20}L^{33}=\varepsilon^{1/40}.
\]

The radius is chosen as

\[
R_k=
1+4\left(\sup_L\|S_L\|_{H^s\to H^s}\right)\|f_k\|_{H^s}.
\]

Consequently \(\|\Phi(0)\|_{H^s}\le (R_k-1)/4\). If the multiplier norm and \(\|f_k\|_{H^s}\) are polynomially bounded, then \(R_k\) is polynomially bounded. Therefore

\[
P_s(k)\varepsilon^{1/40}(1+R_k)\longrightarrow0
\quad (k\to\infty),
\]

because \(\varepsilon=2^{-\delta k}\) and \(\delta>0\) is fixed. For sufficiently large \(k\), the map preserves the ball and has Lipschitz constant at most \(1/2\). Banach's fixed-point theorem gives the unique band solution.

At higher fixed orders, the same equation gives an absorption estimate of the form

\[
\|g\|_{H^m}
\le
\|S_Lf_k\|_{H^m}
+
P_m(k)\varepsilon^{1/40}(1+R_k)\|g\|_{H^m}.
\]

For sufficiently large \(k\), the second coefficient is less than one, yielding polynomial bounds at each fixed order.

### 3.3 What this proves—and what it does not

Theorem 8.1 proves a finite-dimensional (Fourier-truncated) fixed point under its stated analytic hypotheses, together with high-order bounds and a cutoff residual estimate.

It does **not**, by itself:

- prove the hypotheses (8.1)–(8.2);
- solve the full untruncated equation exactly;
- establish consistency between distinct scale windows;
- establish that the decoded velocity and pressure have the required physical support;
- establish the final flatness of the physical force.

Those tasks are handled by separate results and must remain separate audit gates.

## 4. The collar/cutoff residual

The fixed point solves

\[
g=S_LH_k(\chi g),
\]

not \(g=H_k(g)\) without truncation or localization. The difference is controlled in Theorem 8.1.

The proof uses:

1. Smooth-kernel off-diagonal decay on separated supports:
   \[
   \|\zeta S_L((1-\widetilde\zeta)h)\|_{H^m}
   \le P_{m,n}(k)L^{-n}\|h\|_{H^s}.
   \]
2. A localized Bernstein estimate:
   \[
   \|\zeta g\|_{H^{m+33}}
   \le P_m(k)L^{33}\|\widetilde\zeta g\|_{H^m}
   +P_{m,n}(k)L^{-n}\|g\|_{H^s}.
   \]
3. Repeated use of the localized source estimates over \(3J+1\) nested cutoffs.

After \(J\) collar substitutions, the residual is bounded, up to polynomial factors, by

\[
\varepsilon^{J/40}+\varepsilon^{n/1320}.
\]

Since \(J\) and \(n\) may be increased for any fixed target power, the cutoff error is \(O(\varepsilon^A)\) for every fixed \(A\).

**Audit point:** the fields are fixed before \(J,n\) are selected. The argument is not allowed to choose a different fixed point for each requested derivative order or decay order. The manuscript explicitly makes this order-of-choices point again in Section 9.

## 5. Window coupling and overlap consistency

The single-band fixed point is not yet a globally coherent source. Lei–Ren add two results.

### 5.1 Proposition 8.4 — coupled equations on a window

For a finite interval \(I_k\) of neighboring scale rows, the window equations are

\[
g_j^{[k]}=S_{L_j}H_j(Xg^{[k]}),\qquad j\in I_k,
\]

with zero extension outside the window.

The proposition assumes:

- a common coefficient chart and Fourier cutoff for common rows;
- a bounded stencil \(N_j\);
- the row estimate (8.11);
- the derivative estimate (8.12);
- continuous differentiability on the trial balls;
- all admissibility and invertibility conditions throughout those balls;
- polynomial-radius trial balls and polynomial source norms.

The proof applies the contraction to a product \(\ell^2(H^s)\) ball. Bounded row/column degree and the fixed stencil preserve the smallness gain. The central components satisfy the exponentially small-in-\(j\log j\) consistency estimate (8.15).

### 5.2 Proposition 8.5 — common-cover comparison

Proposition 8.5 handles the case where neighboring windows use different covers and smooth Fourier cutoffs.

Its critical assumptions are that:

- untruncated rows commute with lower-cover pullback and zero insertion;
- physical cutoffs commute with those operations;
- the derivative estimate holds on a convex polynomial-radius ball containing both pulled-back trial balls;
- the center gaps are bounded;
- the Fourier tails are controlled after pullback.

The proof first compares the untruncated rows, then treats the difference of Fourier projections as an additive error. Iterating the local contraction inequality across the overlap yields

\[
\left\|
g_j^{[k]}(E^{c_k-c}Y_c)
-
g_j^{[\ell]}(E^{c_\ell-c}Y_c)
\right\|_{H_m}
\le C_{m,A}\mathcal E_k^A
\]

for every fixed \(m,A\).

**Important distinction:** Proposition 8.4 proves coupled solvability and central consistency when common rows share charts and cutoffs. Proposition 8.5 is the additional result that permits different covers and Fourier cutoffs. They are not interchangeable.

### 5.3 Physical assembly

Section 8.4 selects the central component from the window centered at each band:

\[
g_j=g_j^{[j]}.
\]

These components define a single physical source \(G\), which is decoded into velocity and pressure corrections. Proposition 8.5 supplies the overlap control needed to replace active central components by the solution on a common comparison window. This is the step that makes the locally defined coefficient solutions into a coherent physical correction.

The assembly also preserves the exact inner core and exterior because the increments are supported in the annulus. The two moment identities are preserved before physical evaluation of the auxiliary coordinates.

## 6. Residual-to-force budget

The local force estimate in Section 9 combines four error families:

\[
r_m(k)\le P_{m,J,n,J'}(k)
\left(
\varepsilon_k^{J/40}
+\varepsilon_k^{n/1320}
+\varepsilon_k^{\delta_0J'}
+e^{-c k\log(2+k)}
\right).
\tag{9.1}
\]

| Term | Origin | Control mechanism |
|---|---|---|
| \(\varepsilon_k^{J/40}\) | Collar iteration | Theorem 8.1 |
| \(\varepsilon_k^{n/1320}\) | Fourier truncation / cover comparison | Theorem 8.1 and Proposition 8.5 |
| \(\varepsilon_k^{\delta_0J'}\) | Translated-primitive tails | Section 7 tail estimates, including (7.40) |
| \(e^{-c k\log(2+k)}\) | Window-boundary propagation | Proposition 8.4 / 8.5 |

There are also discarded clock and edge cutoff terms with a physical Gaussian estimate, described separately in Section 8.4. These are not one of the four terms in (9.1).

For fixed derivative order and desired decay order, the proof chooses \(J,n,J'\) large enough to dominate the polynomial factors and physical derivative losses. The fields are already fixed at that point. Restoring the physical weights gives arbitrary-order flatness at \((t,x)=(1,0)\). Section 9 then performs localization and extension to obtain the smooth compactly supported force and the blow-up corollary.

**Audit point:** verify the derivative bookkeeping in the physical decoding independently. The manuscript's final parameter-order discussion (near the end of Section 9) explicitly counts additional derivatives for the row comparison, Bernstein, untruncated row estimates, translated tails, pressure norms, and Sobolev embedding. This is an important cross-check and should not be replaced by a generic statement that “all derivatives are controlled.”

## 7. Comparison with OpenAI Proposition 9.6

OpenAI's Proposition 9.6 starts from a physical state \((u^{[j]},p^{[j]})\) and constructs \((u^{[j+1]},p^{[j+1]})\) with

\[
B_{j+1}=B_j+\frac1{10},
\qquad
C_{j+1}^*=C_j^*+\frac1{10}.
\]

The ordered cycle:

1. solves the inhomogeneous wave-amplitude equations for supported nonzero angular modes;
2. changes primary amplitudes to adjust the averaged stress;
3. corrects the mean equations;
4. solves a five-equation system to repair compactly supported defects while preserving the two moment constraints.

Each correction produces new linear and quadratic residual terms, which are included in the next full residual. The final sequence is summed with shrinking cutoffs.

Lei–Ren instead freeze the initialized state and organize the nonzero-mode, stress, auxiliary, moment, and pressure corrections into one source-coordinate map. The correction is found by finite fixed points on scale windows; the central coefficients are assembled into one physical correction.

This changes the bookkeeping architecture, not the underlying need to control:

- nonzero angular modes;
- averaged stress;
- mean and moment defects;
- pressure;
- support and incompressibility;
- nonlinear cross-interactions;
- residual flatness.

A valid comparison should therefore compare the *outputs and invariants* of the two mechanisms, not simply count the number of correction steps.

## 8. Proof-audit checklist and kill criteria

The following checks are the next independent work units. A check is not complete merely because the cited proposition is located; the required estimate must be reconstructed from its preceding lemmas.

### A. Source-map estimates

- [ ] Re-derive the linear estimate (7.47) from the component rows and source units in (7.41).
- [ ] Re-derive the quadratic estimate (7.48), including the tame product placement and the \(m+33\) derivative loss.
- [ ] Confirm \(\delta_0<1/200\) gives both exponents strictly larger than \(1/20\).
- [ ] Trace the claimed derivative count 25 and identify every operator contributing to it.
- [ ] Verify pressure reconstruction and the exact force-defect identity (7.50), including the once-only restoration of \(\mathbf T_*\).

**Kill criterion:** any missing term in the exact residual identity, any derivative loss exceeding 33, or any gain no longer at least \(\varepsilon^{1/20}\) invalidates the stated Theorem 8.1 application without a revised cutoff calculation.

### B. Localization

- [ ] Reconstruct Lemma 8.3's radial collar support argument.
- [ ] Reconstruct its slow/transverse label collar argument using Lemma 7.7.
- [ ] Verify the \(O(k^{-7})\) extension displacement fits inside the \(O(k^{-6})\) buffers.
- [ ] Verify moment coordinates are not accidentally cut off in Remark 8.2.
- [ ] Check that the number of nested collars required for any fixed target order is finite and the polynomial constants remain admissible.

**Kill criterion:** a nonlocal inverse or reconstruction term that propagates an exterior source into a selected collar without the required input support invalidates the localized estimate (8.2).

### C. Single-band contraction

- [ ] Verify the smooth Fourier multiplier bounds uniformly in \(L\).
- [ ] Verify Bernstein costs exactly 33 derivatives, with cutoff multiplication included in \(P_m(k)\).
- [ ] Verify the trial radius \(R_k\) is polynomial in \(k\).
- [ ] Verify \(P_s(k)\varepsilon^{1/40}(1+R_k)\le1/2\) beyond a finite scale.
- [ ] Verify higher-order absorption at every fixed \(m\).
- [ ] Verify the separated-support kernel estimate and the \(3J+1\) collar iteration.

**Kill criterion:** if the trial radius grows faster than the available exponential gain, or if the cutoff/localization estimates require constants not polynomially bounded in \(k\), the contraction/flat-tail conclusion does not follow.

### D. Window and cover consistency

- [ ] Verify the stencil radius and row/column degree are independent of the window index.
- [ ] Verify Proposition 8.4's derivative estimate on the entire trial ball, not only at the fixed point.
- [ ] Verify overlap depth is at least \(c_r\log k\) before reaching the window boundary.
- [ ] Verify the projection error in Proposition 8.5 is \(P_n(k)L_k^{-n}\) after cover pullback.
- [ ] Verify zero extension and pullback commute with every untruncated row and physical cutoff used.
- [ ] Verify the common convex ball contains both pulled-back trial balls and retains all admissibility/invertibility conditions.

**Kill criterion:** failure of chart/pullback commutation, unbounded stencil, or loss of admissibility on the comparison ball prevents the central-component comparison from being applied.

### E. Physical decoding and force flatness

- [ ] Verify the assembled source gives one locally finite physical correction.
- [ ] Verify chart representations define identical physical fields on overlaps.
- [ ] Verify the increments preserve divergence-free structure, support, and moment constraints.
- [ ] Independently reconstruct all four terms in (9.1).
- [ ] Check the order of choices: fix the fields first, then choose \(J,n,J'\), then the physical neighborhood.
- [ ] Trace the derivative count near the end of Section 9 through decoding, row comparison, tails, pressure, and Sobolev embedding.
- [ ] Verify localization of the vector potential and extension of the force preserve the required smoothness and support.

**Kill criterion:** if the constants or derivative requirements depend on \(J,n,J'\) in a way that prevents choosing them after the fields are fixed, arbitrary-order flatness is not established by the stated argument.

## 9. Exact claims and non-claims

### Established by this source-based audit

- The exponent identity \(1/20-33/1320=1/40\) is correct.
- The source-map estimates in Section 7 are stated with stronger gains than the common \(1/20\) used in Theorem 8.1.
- Theorem 8.1 is conditional on global and localized source-map bounds and polynomial cutoff geometry.
- Propositions 8.4 and 8.5 have distinct roles: same-cover window coupling versus different-cover comparison.
- Section 9 explicitly decomposes the local residual into collar, Fourier, translated-tail, and window-boundary contributions.

### Not established by this audit

- Independent verification of every estimate in Sections 3–9.
- Independent proof of the strict admissible-stress construction.
- Independent verification of all five moment identities and their uniform invertibility.
- A machine-checked proof of Theorem 8.1 or the full Lei–Ren construction.
- A formal equivalence between the Lei–Ren and OpenAI constructions.
- Any new conclusion about unforced three-dimensional Navier–Stokes regularity.
- Any implication from our finite-dimensional Galerkin experiments to the continuum blow-up theorem.

## 10. Source map

1. Lei, Z. and Ren, X., *A Simplified Proof of Finite-time Blowup of Navier-Stokes with Smooth Forcing*, arXiv:2611.41379v1 (30 Nov 2026).  
   - Theorem 8.1: finite solve on a band, PDF pp. 107–108.
   - Lemma 8.3: localized row estimates, PDF pp. 109–110.
   - Proposition 8.4: coupled equations on a window, PDF p. 110.
   - Proposition 8.5: comparison on a common cover, PDF pp. 111–112.
   - Section 8.4: one physical correction, PDF pp. 112–113.
   - Section 9: residual and force estimate, PDF pp. 113 onward.
   - [arXiv abstract and version record](https://arxiv.org/abs/2611.41379)
   - [PDF](https://arxiv.org/pdf/2611.41379)

2. OpenAI, *Finite Time Blowup for Navier–Stokes* (8 Sep 2026).
   - Proposition 9.6: one residual-improvement cycle, manuscript pp. 108–110.
   - Proposition 9.9: local summation and flatness.
   - Section 10: compact forcing and whole-space breakdown.
   - [Official PDF](https://cdn.openai.com/pdf/32d9f210-8b73-45e0-91bc-82a30aef8a9a/navier-stokes.pdf)

## 11. Next action

The next audit pass should reconstruct **(7.47) and (7.48) line by line from the Section 7 component estimates**, then verify Lemma 8.3's localization. Do not start Lean formalization yet. First establish a stable, independently checked analytic dependency graph and record any missing constants or support hypotheses.

