# Research prototype release checklist

Status: not approved for deployment.

## Recorded evidence
- Full FAA word TF-IDF: 68,837 candidate pairs; see full_repeat_results.md.
- Historical part linkage: 21,416 candidate rows; 384 supplier matches; see full_stock_integration.md.
- BTS independent QA: see aeroslot_qa_report_2026-12-18.md.
- Joint retrospective screen: 55 candidate rows, 5,160 candidate–interval associations; see joint_screen_results.md.
- Output consistency: see final_output_recheck.md.

## Outstanding release gates
- [ ] Run repository checkpoint and linkage code against real inputs and compare with local outputs.
- [ ] Execute MiniLM and hybrid pair rescoring on real pilot reports; report limitations and model revision.
- [ ] Test actual upload, download and state persistence across all UI tabs in a browser.
- [ ] Resolve dependency compatibility in a clean Python 3.11 environment.
- [ ] Review branch divergence and all changes before merging.
- [ ] Update README, user guide and final report to reflect tested functionality.
- [ ] Deploy only after release gates are reviewed; verify health and smoke test live instance.

No expert labels or verified operational maintenance tasks, stock availability, compatibility or resource capacity. No claim of predictive accuracy, approved maintenance windows or operational optimization. Keep optimization blocked. No synthetic inputs without explicit approval. Raw datasets and local outputs remain outside Git. Public deployment must not expose uploaded data or credentials.
