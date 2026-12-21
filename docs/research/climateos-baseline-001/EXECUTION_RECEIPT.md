# CLIMATEOS-BASELINE-001 — 执行回执

- 任务：CLIMATEOS-BASELINE-001；负责人Simon；研究协调/验收ChatGPT；设备HOME-GPU-01；客户端日期2026-12-13；费用A$0。
- ACK：PR #233 conversation comment #7663356004；GTC correction was also posted to Issue #232 comment #7663475474.
- PR #233 updated and marked Ready for Review. New fixed HEAD `54849da9952d12d58d69a92208cecb1e2bff8205`; open, unmerged. Existing ChatGPT review was static-only at previous head and COMMENTED; no status checks are reported on current commit. The GitHub connector did not expose branch protection rules. Therefore no merge attempted; this is a concrete review/check gate, not an unexplained draft state.
- P0-A independent replay: 24 metrics exact match; 96 site rows; 100 nulls; input SHA preserved. NASA/GPCP corrections and license evidence see PR #233.
- Corrected original family-wise p from .0667 to .3556; independent GPCP V2.3 comparison p=.8605; the old value was withdrawn and its cause documented.
- Map not modified, workflow not triggered, no map PR/deployment. Formal target URL, publication permissions, terms and rollback SHA remain unverified.
- Local paths and SHA/byte sizes are in `STORAGE_MANIFEST.md`. No install, procurement, real-site/Council ingestion, frozen model modification, merge or production operation.
- Baseline docs are packaged as a separate Draft PR. Its authoritative full HEAD will be in the PR body and Issue/PR comment after creation; the file does not self-embed its own SHA.

## Founder actions requiring Simon
1. **CMA SPA product id=21:** identify the exact product and provide/confirm acceptable account, licensing, API and Australia-coverage terms before any access or ingestion.
2. **Four-square map release gate (only if a future deployment is authorized):** name the formal publication URL/target; provide proof of data/publication permission and scoped write access; identify the rollback anchor. No deployment is authorized by this baseline.
3. **Research acceptance:** independently review fixed PR #233 HEAD and this baseline Draft PR #234; decide acceptance/merge only after review/check requirements are satisfied. No auto-merge requested.
4. **Next science:** decide whether to authorize a separately preregistered GTC follow-up (common-driver controls, negative controls and out-of-sample validation). No such computation is authorized in this close-out.
5. **Article publication:** after ChatGPT drafts from accepted evidence, Simon decides whether to publish. No public article is approved here.

