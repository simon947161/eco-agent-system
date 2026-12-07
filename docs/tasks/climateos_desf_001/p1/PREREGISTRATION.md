# DESF–001 P1 preregistration / 计算前冻结方案
2026-12-08 Australia/Sydney · pure synthetic numerical verification · SCIENCE_PENDING

Authority: [P1 RELEASE](https://github.com/simon947161/eco-agent-system/issues/210#issuecomment-7494890181) and [actual ACK](https://github.com/simon947161/eco-agent-system/issues/210#issuecomment-7494940440). P0 is fixed at [PR211](https://github.com/simon947161/eco-agent-system/tree/c1e762091e46227af7a1857abaa22239dbde5e7c/docs/tasks/climateos_desf_001). An independent branch targets main; upstream runtime is read at PR155 `a2863dbf3543f7e74f6b6a6a4725cb99f6fefe30`. No old branch is edited. This package's code/protocol/source map is committed before the first experiment; the run records that commit and all hashes.

## Reuse and isolation

Use original Grid, TimeSupport, Field, State, ModelPort, CoupledPorts and Graph. Import code only from a separately supplied public runtime checkout and verify each imported source blob against the fixed Git tree. No code is copied into a second runtime. A small P1 runner orchestrates the original ports and graph plan; it is not a fork of Runtime. Default initial_state/context functions are prohibited because they read historical real-data context. All local fields are explicitly constructed from this protocol, tagged SYNTHETIC / SIMULATED_STATE; no historical initializer, context loader, collector or network is invoked. Namespace source files may have checkout CRLF; compare LF-normalized Python source to Git blobs and record SHA-256 of the imported source.

## Domain and equations

One-dimensional x strip [0,400] m, extruded over y=[0,1000] m. n=4,8,16 finite-volume cells, uniform dx=400/n; values are cell averages. Cell-centre contour support is only [dx/2,400-dx/2]; boundary half-cells are not extrapolated. Surface depth is an idealised mixed slab; no 3D soil or ecological solver. Run length 100 s; steps=n²/4 (4,16,64), dt=100/steps (25,6.25,1.5625 s). Same physical domain/horizon at all resolutions. All constants are assumed, uncalibrated.

Reuse the original two-way port equations. Surface water:
W' = W + (P-E)dt - Qdt; Q=max(0,W+(P-E)dt-Cw)/dt.
Surface heat:
Ts' = Ts + dt*(Rn-H-Lv*E+Cs*kappa*Laplacian(Ts))/Cs.
Reflecting ghost cells use adjacent boundary-cell value (zero normal heat flux). No lateral water transport is implemented. The atmosphere uses two explicit half-steps for Ta and q:
Ta += [H/Ca-(Ta-Ta_ref)/tau]*dt/2;
q += [E/M-(q-q_ref)/tau]*dt/2.
M=p_ref*h/(Rd*Ta_ref), Ca=M*Cp, Cp=1004 J/kg/K, Rd=287.05, Lv=2.45e6 J/kg.
Shared E is min(rho*c*U*max(qsat(Ts,p)-q,0)*clip(W/Cw,0,1), W_old/dt+P).
H=rho*Cp*c*U*(Ts-Ta), rho=p/(Rd*Ta). qsat uses the original bounded saturation equation. The original fixed-point loop uses relaxation .5, tolerance 1e-8, max 60 iterations and recomputes proposals from old inventories; no iteration multiplies external rain.

Joint water inventory is W+M*q, enthalpy is Cs*Ts+Ca*Ta+Lv*M*q. Independently reconstruct deltas from stored states, boundary relaxation/ventilation from the two-half-step recurrence, runoff, radiation and lateral flux. Record signed cell and area-mean cumulative residuals as well as maxima. Pair exchange ledger signs. Check both native closure and independent closure; global lateral sum must close. H and Lv*E are internal transfers, not additional joint external energy.

## Fixed cases and analytic references

All use Ta_ref=298 K, q_ref=.009 kg/kg, p=100000 Pa, h=100 m, tau=14400 s, Cw=150 kg/m², c=.002. Unless overridden: Ts=298 K, W=50 kg/m², wind=P=Rn=kappa=0, Cs=2e6 J/m²/K. Surface radiation is constructed cell-wise; no real observations.

| ID | Exact configuration / comparison |
|---|---|
| S01 | No forcing/exchange; unchanged water/temperatures. A legitimate null result. |
| S02 | P=.002 kg/m²/s, Rn=100 W/m²; W=50+Pt, Ts=298+Rn*t/Cs. Point balance is exact; persistence is worse. |
| S03 | W0=149.5, P=.01; W=min(150,149.5+.01t); cumulative runoff=max(0,149.5+.01t-150). No flood inference. |
| S04 | kappa=1, Cs=10000; Ts0=298+4*sinc(pi/(2n))*cos(pi*xcentre/400). Exact cell-average Ts(t)=298+(Ts0-298)*exp(-kappa*(pi/400)^2*t). Check monotone L∞ convergence ratio >=3.2 between successive meshes; thresholds in protocol.json. Compare no-diffusion point/balance baseline. Smaller synthetic Cs avoids amplifying cancellation in dimensional heat ledgers; it cancels from this diffusion equation. |
| S05 | W0=40+.1*xcentre, P=.01. Diagnostic R=(W-60)/20. Root x(t)=200-.1t; vn=-.1 m/s. A bounded common water error ±.2 kg/m² gives exact root interval x(t)±2 m; it is not a probability interval. |
| S06 | Cs=10000, Ts0=298+cell_average(((x-200)/100)^2)+.1, Rn=-60. At t=100, a=-.5 in R=((x-200)/100)^2+a. Positive interval splits 1→2; analytic roots 200±100*sqrt(.5). Cell-average term includes dx²/(12*10000). Interpolated-root error <=dx/2, no blanket 2D topology claim. |
| S07 | Reverse: a0=-.5, Rn=+60, same Cs; positive intervals merge 2→1. |
| S08 | Cs=10000, Ts0=298.2, Rn=-40; full positive interval becomes empty, passing a flat-on-level event at 50 s. |
| S09 | Ts=298, zero forcing; R=Ts-298 identically zero; speed NOT_IDENTIFIABLE and plateau interval reported. |
| S10 | Ts0=300+sinc(pi/(2n))*cos(pi*xcentre/400), wind=3, P=2e-5, Rn=100, kappa=0. Run actual two-way exchange and check independent inventories. Spatial diffusion is isolated in S04. No analytic nonlinear trajectory is claimed. |
| S11 | Contract subcases at each n: wrong rain unit, wrong support/time, wrong port dt, synthetic-as-observed; expected NON_CONVERGENCE with max_iterations=1 under S10 forcing; injected exception after air proposal; injected exception after whole coupled commit and forcing sync. Verify original state/revision/metadata/hash, time supports and both port clocks restored; telemetry call counters are not physical state. No failed-rollback retry. |
| S12 | Reuse remap n→n/2 on W: independent sigma=1 becomes sqrt(.5), perfectly correlated stays 1, unknown stays UNKNOWN. Reject missing/NaN contour input and unordered coordinates; graph cannot promote statistical context, accept unsupported units/clocks/support, or execute an incomplete physical ledger. No extra physical integrations. |

S11 negative tests deliberately provoke declared rejections. A correctly rejected input is PASS; an unexpected conservation failure or failed rollback is a hard STOP. The S11 subcases and S12 controls are included in these 12 scenario definitions, not undisclosed extra model scenarios. There are exactly 36 worker cases and no automatic rerun. Physical steps, port calls and control checks are reported separately.

## Contour rule and comparison

R is a diagnostic, not a flux or universal ecological score. S05 uses water diagnostic; S06–S09 use temperature anomaly. Piecewise-linear interpolation between ordered finite cell-centre values; threshold=0, sign tolerance=1e-10. Report exact-on-level nodes, line-segment plateaus and strict sign-change roots with duplicate removal. Count connected components of the strict positive excursion set, not the number of isolated roots. An empty contour can coexist with an all-positive field; report positive components separately. Missing/nonfinite samples or unordered positions are rejected, not filled/interpolated across. Roots outside centre support are unknown.

Gradient is a secant over the segment containing a root. vn=-(dR/dt)/(dR/dx) only for differentiable nonzero-gradient segments; flat fields and plateau events return NOT_IDENTIFIABLE. The linear S05 reference is exact; quadratic split/merge and diffusion quantify discretization effects. A small root error in a manufactured example does not establish ecological skill.

Uncertainty: S05 uses a declared deterministic input-error bound; S12 distinguishes independent, fully correlated and unknown covariance. No Monte Carlo ensemble, calibration, field validation or forecast scoring. Constant and simple point balance baselines are evaluated only where meaningful (S01–S05); no constructed “improvement” is claimed for exact no-transport cases.

## Tolerances, resource limits and stop

Exact tolerances and caps are frozen in [protocol.json](protocol.json). Native and independent per-step water residual <1e-8 kg/m², energy <1e-5 J/m²; cumulative area-mean residual <1e-7 kg/m² and <1e-3 J/m². Analytic W/T <1e-9 in native units. No rounding residuals to zero before testing. Absolute water/energy tolerances are numerical checks, not measurement uncertainty.

Authorized ceilings: ≤16 cells, 12×3 cases, total local CPU ≤600 s, ≤60 s/case, working set ≤1 GiB, new output ≤25 MiB, A$0. Supervisor uses stricter headroom: total CPU stop 550 s; per-worker Windows job user-CPU 50 s and wall watchdog 50 s; parent hard working set 256 MiB and worker 512 MiB; worker committed memory 512 MiB. Combined parent+worker measured peaks must remain below 1 GiB. [Windows hard working-set API](https://learn.microsoft.com/en-us/windows/win32/api/memoryapi/nf-memoryapi-setprocessworkingsetsizeex) and [job limits](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_extended_limit_information) provide process-local enforcement. Failure to establish limits blocks experiments.

Single sequential worker; monitor CPU user+kernel, peak working set and output. Stop output at 20 MiB to preserve headroom below 25 MiB including delivery code/docs. Record actual per-case resources, total including supervisor, exit status and stderr. Any guard, unexpected exception, analytic/closure/rollback failure stops the suite and retains failure evidence. Post-suite cross-resolution failure also fails verification. No silent tolerance change or retry. No merge, deploy, P2, paid APIs, GPU, cloud, real-data admission or host/collector reconfiguration.
