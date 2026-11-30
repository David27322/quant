from pathlib import Path
import json,hashlib,zipfile,csv,shutil
from datetime import datetime,timezone
import pandas as pd
P=Path('/data/handoff'); A=P/'decision_audit_restored'
archives=['development_backtest_evidence_v1.zip','opening_gap_final_round_evidence_v1.zip','calendar_flow_final_round.zip']
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
rows=[]
for path,fam,bc,sc,p5,p20 in [('/data/analysis/summary.csv','original8','base_expectancy_R','two_x_expectancy_R','null_p5','null_p20'),('/data/final_round/summary.csv','gap4','base_R_per_trade','two_x_R_per_trade','primary_joint12_p5','primary_joint12_p20'),('/data/analysis/month_end_round/summary.csv','calendar4','expectancy_R','expectancy_R_2x','p_joint16_L5','p_joint16_L20')]:
 for r in pd.read_csv(path).to_dict('records'):
  b,s=float(r[bc]),float(r[sc]);assert r[p5]>.05 and r[p20]>.05
  rows.append(dict(candidate=r['candidate'],family=fam,base_mean_R_per_trade=b,stress_2x_mean_R_per_trade=s,primary_p_L5=r[p5],primary_p_L20=r[p20],classification='negative estimated base economics' if b<0 else 'positive base, negative 2x stress' if s<0 else 'positive base and 2x, insufficient qualification',qualification_reversal=False))
assert len(rows)==16
pd.DataFrame(rows).to_csv(A/'rejection_classification.csv',index=False)
(A/'AUDIT_README.md').write_text('''# Decision audit — transparently restored handoff

The original latest decision-audit working directory was absent from this sandbox snapshot. This is NOT its original ZIP, nor a bitwise recovery of its full working files. Essential counterexample/replay code was restored from the recorded session; its outputs were regenerated against unchanged archived engines and saved orders. The full original audit script and every original intermediate audit artifact have not been recovered. Do not represent them as attached originals.

## Newly reverified for this handoff
- `replay.py` includes a minimal deterministic counterexample: exact decimal 100.07 + 1.8 = 101.87 touches a short ASK stop; legacy binary addition misses that touch. The fixture is not profitability evidence.
- Replayed 9,618 saved original-eight orders per scenario, 38,472 candidate/scenario records total. These are not independent strategy trials.
- Base: eight changed exit-time records. Overlay: four. 2x/3x: none. All 12 are stop-to-stop, unchanged economic fills. No absolute R difference exceeds 1e-9; maximum is approximately 2.33e-13 R. No qualification reversal is supported.
- `boundary_event_changes_all_scenarios.csv` is the full changed-record comparison; JSON includes per-scenario diagnostics. Production engines/ledgers were not patched.
- `rejection_classification.csv` recomputes classifications from archived summaries: 10 negative estimated base net expectancy; two positive base but negative 2x; four positive base and 2x but insufficient qualification. This is not a claim that all negative estimates prove negative population expectancy. All 16 fail their own round's primary joint max-stat null test at 5%.

## Recorded prior-audit findings, not independently rerun here
- Original-eight overall primary PBO 0.063492 passed. ORB-only PBO 0.420635 was diagnostic, not an original formal rejection gate; prior reporting blurred this distinction.
- Exact history-adjusted DSR remains unavailable because at least four older trial return streams are missing. Missing evidence is not a pass, and not proof of negative economics.
- Stacked-gate synthetic power was not a production-matched power estimate. Do not redesign historical acceptance thresholds from those diagnostics.
- PBO's median-rank tie convention can penalize cloned series; saved actual gap/calendar CSCV results did not have those median ties. This was not evidence of a qualification reversal.
- Previously documented corrections: scheduled-time target handling (no daily-R changes); gap Decimal stop rounding (36 base trade/configuration records changed by 0.01 point, all gap base means remained negative); calendar PBO key lookup; sparse-event synthetic power mean inversion. See original packages for underlying versions and logs. Synthetic-power corrections did not change strategy P&L.
- Original continuous prices/lots versus later price-grid rounding reflect frozen implementation differences, not demonstrated broker-executable sizing. Frozen pessimistic stop-first OHLC ordering is an assumption, not an arithmetic repair.

## Critical limitations
Fixing arithmetic cannot recover true historical ASK quotes, resolve minute-bar event chronology, validate live execution, or demonstrate an edge. Constant-spread ASK is modeled, not observed. Costs remain embedded in fills unchanged; never deduct again. This replay only substitutes exact transformed barrier arithmetic on already-saved orders: it is not a full resimulation of every hypothetical repair or path-dependent portfolio, and does not certify every engine operation.

## Replay
Requires Python, numpy, pandas. Restore original archive paths under /data (preserve versions separately first), confirm hashes in engine_input_manifest.json, then run `python3 replay.py`. Original modules hard-code /data. No network, new strategies, parameter search, holdout access, or production repair is authorized by this handoff. Restored code and JSON output are evidence of this targeted replay only.
''')
inputs=['/data/analysis/development.py','/data/final_round/run.py','/data/raw/audit/usa100_cash_audit_candidate.csv','/data/raw/spec/frozen_spec.json','/data/raw/cost/execution_cost_v1.json']+[f'/data/analysis/trades_{s}_all_sessions.csv' for s in ['base','2x','3x','overlay']]
(A/'engine_input_manifest.json').write_text(json.dumps({'reconstruction_timestamp_UTC':datetime.now(timezone.utc).isoformat(),'files':{p:sha(p) for p in inputs}},indent=2))
env={
 'historical_data':{'provider':'Dukascopy','symbol':'USATECHIDXUSD','download_code':'usatechidxusd','quote_basis':'BID opening-labelled minute bars','session_zone':'America/New_York','rows':534450,'sessions':1375,'last_session':'2026-06-25','sha256':sha('/data/raw/audit/usa100_cash_audit_candidate.csv')},
 'measurement_environment':{'intended_firm_user_reported':'FundedNext','planned_program_not_confirmed_measurement_account':'Stellar Lite 2-step 5k','earlier_environment_user_reported':'14-day trial account, MetaTrader 5 / MetaEditor 5 installed','current_broker_legal_entity':'UNKNOWN','exact_server_label':'UNKNOWN','current_account_type_and_demo_trial_live_status':'UNKNOWN','exact_symbol_in_measurement_terminal':'UNKNOWN; US100/NDX100 labels do not verify exact symbol or suffix','server_UTC_offset_and_DST_history':'UNVERIFIED','live_contract_specs_volume_grid_min_lot_tick_point_value_margin':'NOT INDEPENDENTLY VERIFIED'},
 'calibration_dates':{'confirmed_exposed_dates':['2026-10-22'],'other_sampling_dates':'UNAVAILABLE; all three spread/journal sampling dates and timezones required, do not infer consecutive dates','source':'Frozen execution_cost_v1.json; three-day summary, one of three journals supplied historically; full raw synchronized logs unavailable here'},
 'older_returns':{'status':'UNAVAILABLE','minimum_trials_to_carry':4,'do_not_reconstruct':True},
 'frozen_costs':{'base_spread_points':1.8,'base_adverse_points_each_fill':1.0,'commission_USD':0,'roundtrip_reference_points':[3.8,7.6,11.4],'overlay_reference_points':4.1,'provisional_not_calibrated_tail_bounds':True,'already_embedded_in_fills':True},
 'needed_from_user':['All calibration dates with timezone, including prior sampling/execution dates','Non-secret exact broker/server label and account environment (trial/demo/live, program)','Exact terminal symbol including suffix and symbol-specification screenshot/export','Available synchronized bid/ask/order/fill timestamps and logs; remove personal identifiers','Older trial return streams only if genuinely recovered; otherwise keep unavailable']}
(P/'calibration_and_environment.json').write_text(json.dumps(env,indent=2))
(P/'CALIBRATION_AND_ENVIRONMENT.md').write_text('''# Measurement information — known versus unknown

Confirmed exposed date: **2026-10-22**. Other sampling dates remain unavailable. A three-day summary is not a recoverable list of three dates. Obtain all dates/timezones before finalizing holdout exclusions.

The user previously reported FundedNext, MT5 and a 14-day trial account, and planned Stellar Lite 5k. This does **not** confirm the current measurement account. Exact broker/server, present trial/demo/live environment, exact terminal symbol (including suffix), server timezone/DST and live contract specifications are **not verified**. Generic US100/NDX100 labels must not be substituted for an exact symbol.

Historical source is separately known: Dukascopy USATECHIDXUSD (`usatechidxusd`), BID minute bars, cash-session analysis in America/New_York. It is not proof of quote equivalence to the broker's CFD.

Please add the missing non-secret environment details, specification screenshot/export and complete calibration-date list in the new chat. Do not send passwords or account credentials. Older four trial return streams remain unavailable; retain their trial count.
''')
(P/'START_HERE.md').write_text('''# Prop-trading research handoff — start here

## Scope for the next chat
This is a continuity handoff, NOT permission to restart strategy selection, change parameters/acceptance thresholds, spend a new strategy budget, trade live, or open holdout. Read original context.md, Guardrails.md, selection-guide.md and backtest-guide.md, then each round's frozen specification, cost v1, saved registry, results and audit. Internet ideas and older reference ZIPs do not supersede frozen final specs. Flag conflicts rather than merging versions. Ask before doing additional work.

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

## Before any measurement
See CALIBRATION_AND_ENVIRONMENT.md/json. Exact current server/account environment/symbol and all calibration dates remain unverified. Earlier reported FundedNext trial setup does not resolve them. Older trial returns remain unavailable unless genuinely recovered. Ask only for non-secret environment details and redacted logs.

## File restoration
Upload this bundle to the new chat; do not assume this sandbox or chat history will carry over. Verify SHA256SUMS.txt, extract each research ZIP into its own folder first and compare overlapping files before restoring /data paths. Archived engines use hard-coded /data paths. Preserve all versions and never overwrite a frozen archive with repaired code. The restored audit manifest identifies exact replay inputs. No new backtest or repair is needed merely to read this handoff.
''')
# Verify engine and ledger inputs are exactly present in the archived evidence.
coverage={}; seen={};overlaps=[]
for name in archives:
 f=Path('/data')/name
 with zipfile.ZipFile(f) as z:
  assert z.testzip() is None
  names=z.namelist(); coverage[name]={'sha256':sha(f),'files':len(names),'spec_files':[n for n in names if n.endswith('frozen_spec.json') or n.endswith('PREREGISTRATION.md')],'ledger_files':[n for n in names if '/trades_' in n and n.endswith('.csv')]}
  for n in names:
   if n.endswith('/'):continue
   h=hashlib.sha256(z.read(n)).hexdigest()
   if n in seen and seen[n][1]!=h: overlaps.append({'path':n,'earlier_archive':seen[n][0],'later_archive':name,'same_content':False})
   seen[n]=(name,h)
 for source in inputs:
  rel=source.removeprefix('/data/')
  with zipfile.ZipFile(f) as z:
   if rel in z.namelist():assert hashlib.sha256(z.read(rel)).hexdigest()==sha(source),(name,rel)
(P/'ARCHIVE_COVERAGE.json').write_text(json.dumps({'archives':coverage,'different_content_overlaps':overlaps,'note':'Preserve differing overlapping versions separately; do not blindly overwrite.'},indent=2))
# Audit zip contains its own integrity manifest.
(A/'SHA256SUMS.txt').write_text(''.join(f'{sha(f)}  {f.name}\n' for f in sorted(A.iterdir()) if f.is_file() and f.name!='SHA256SUMS.txt'))
with zipfile.ZipFile(P/'decision_audit_restored.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in sorted(A.iterdir()):z.write(f,f'decision_audit_restored/{f.name}')
files=[Path('/data')/x for x in archives]+[P/x for x in ['decision_audit_restored.zip','START_HERE.md','CALIBRATION_AND_ENVIRONMENT.md','calibration_and_environment.json','ARCHIVE_COVERAGE.json','build_handoff.py']]
(P/'SHA256SUMS.txt').write_text(''.join(f'{sha(f)}  {f.name}\n' for f in files))
files.append(P/'SHA256SUMS.txt')
with zipfile.ZipFile('/data/prop_trading_complete_handoff.zip','w',zipfile.ZIP_STORED) as z:
 for f in files:z.write(f,f.name)
with zipfile.ZipFile('/data/prop_trading_complete_handoff.zip') as z: assert z.testzip() is None
print(json.dumps({'bundle_MB':Path('/data/prop_trading_complete_handoff.zip').stat().st_size/1e6,'configuration_count':len(rows),'classes':pd.DataFrame(rows).classification.value_counts().to_dict(),'conflicting_overlap_paths':len(overlaps),'all_zip_CRC_checks':'passed'},indent=2))
