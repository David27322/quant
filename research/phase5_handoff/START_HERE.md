# A continuation handoff for the AI agent (in phase 5):
## Contents
1. `development_backtest_evidence_v1.zip`: unchanged original eight ORB/late-momentum engines, frozen spec, results, ledgers, original guides and audited development data.
2. `opening_gap_final_round_evidence_v1.zip`: unchanged four gap configurations, frozen preregistration, engines, registry, results and ledgers.
3. `calendar_flow_final_round.zip`: unchanged four calendar configurations, frozen preregistration, calendar implementation, registry, results and ledgers.
4. `decision_audit_restored.zip`: transparently restored counterexample/replay, regenerated full changed-record comparison, classification CSV and provenance. The original latest audit working folder was missing; this is not its original full package. Read its limitation statement.
5. Calibration/environment files and SHA256 manifest.

## Research accounting and decisions
Carry **at least 20 historical strategy trials**: at least four earlier ORB/FHM trials with unavailable returns, plus 8 original candidates + 4 gap + 4 calendar = 16 available configurations. No resets across chats/rounds. Exact history-adjusted DSR remains unresolved. Review/audit effort is additional research effort, not authorization for new strategy trials. No new strategy trial was run to assemble this handoff.

None of the 16 available candidates qualified under its saved rules. Rejection classification: 10 negative estimated base fixed-risk net economics; two positive base but negative 2x; four positive base and 2x but insufficient qualification. Negative estimates are not automatically proof of negative population expectancy. Do not lower gates to create a winner. Prior diagnostic-versus-formal-gate reporting corrections are in the audit note.

## Data and quarantine
Audited BID data: 534,450 minutes / 1,375 cash sessions, 2021-01-04 through 2026-06-25. Common scored development window: 1,354 sessions beginning 2021-02-03 after warmup. Read AUDIT_HANDOFF.md; 17 large changes retained and flagged, holidays/early-close extraneous bars removed. America/New_York; scheduled cash closes, including early closes. Calendar round uses independent full calendar so truncated June 25 is not misidentified as month-end.

All previously reviewed history through 2026-06-26 is development. Later price data must remain sealed until one final candidate and acceptance rules are frozen. **Exclude 2026-10-22 and every spread/execution calibration date. Other dates are unknown.** Do not claim the entire post-June-26 period is pristine. No holdout was opened for packaging/replay.

## Frozen execution economics
Base: 1.80-point spread plus 1.00 adverse point at entry AND exit, zero commission. Reference round-trip friction 3.80 points; stresses 7.60/11.40, overlay 4.10. Model executable sides, especially short ASK stops. These are provisional policies, not measured expected signed slippage or tail bounds. Costs already enter fills; NEVER deduct again from fill-to-fill P&L. Keep costs and candidate rules unchanged unless a separately authorized prospective design replaces them without rewriting history.

## Audit headline and limits
A demonstrated legacy floating-point ASK-boundary counterexample was reproduced. Targeted replay of 38,472 saved candidate/scenario orders reproduced 12 exit-timing changes, no R changes above 1e-9, and no supported qualification reversal. This is not 38,472 independent trials and not a complete repaired-engine backtest.

**Fixing arithmetic cannot recover true ASK history, resolve minute-bar chronology, validate live execution or demonstrate an edge.** No credible survivor or live risk size has been established. Preserve failed rounds and uncertainty; defer prop-firm optimization.
