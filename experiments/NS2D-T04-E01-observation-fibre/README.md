# NS2D-T04-E01 — sparse-observation fibre non-uniqueness

## Question

Can physically distinct vorticity fields produce exactly the same sparse sensor
readings at the initial time, yet develop different future states or sensor
readings under the same forced 2D Navier–Stokes Galerkin dynamics?

This is an observation-fibre experiment inspired by work on non-unique
interpretations of turbulence measurements. It is not a reproduction of a
diffusion-model posterior or of any particular paper's learned prior.

## Construction

- Model: forced 2D periodic vorticity Fourier–Galerkin system, N=48, strict
  rectangular 2/3 dealiasing, RK4 with dt=0.005.
- Observation operator: 16 fixed point sensors arranged on a 4x4 grid.
- Build a real trigonometric basis from all nonzero retained Fourier modes.
- Form the sensor evaluation matrix and compute its numerical row space by SVD.
- Project independent random coefficient vectors onto the nullspace of that
  observation matrix. The resulting perturbations vanish at every sensor.
- Add two independently generated, equal-RMS nullspace perturbations to the
  same base state. Thus the two initial fields agree at the sensors by
  construction, while differing in the unobserved state.
- Evolve both fields with identical viscosity, forcing, numerical method, and
  time horizon.

## Predeclared matrix

- Viscosities: 0.10 and 0.05.
- Horizon: 0.8.
- Seeds: 11, 23, 37.
- Perturbation amplitudes: 10% and 20% of base-state RMS.
- Total: 12 paired initial conditions.
- Metrics: normalized full-state vorticity L2 separation, normalized sensor
  separation, and relative enstrophy separation, sampled over the horizon.

## Interpretation

- Initial sensor agreement is a construction invariant checked numerically.
- A nonzero future separation demonstrates that this particular observation
  operator does not determine the tested future to the measured tolerance for
  the tested pair and horizon.
- Future sensor separation is especially important: it shows that hidden
  differences can become visible to the same measurement system later.
- If future sensor separation remains small but full-state separation grows,
  the sensors fail to observe a dynamically relevant difference over this
  horizon.
- This is a finite-dimensional counterexample-discovery experiment. It does
  not estimate the all-pairs fibre supremum, certify a posterior distribution,
  establish a continuum result, or imply anything about global regularity.

## Outputs

- results/raw/NS2D-T04-E01-observation-fibre.json
- SHA-256 sidecar
- results/raw/NS2D-T04-E01-observation-fibre.csv

Run:

    python experiments/NS2D-T04-E01-observation-fibre/run_experiment.py
    pytest tests/test_ns2d_t04_e01_observation_fibre.py
