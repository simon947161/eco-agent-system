# Verification receipt · 2026-12-16 UTC

**PASS for bounded V8 checks only.** Isolated OpenAI Codex V8, no OS shell. The selected shell environment returned unavailable before the browser probe could run. No browser tool was attached. Browser availability to this run: BLOCKED. Installed browser inventory UNKNOWN. No real browser, phone, screenshots, assistive technology, file downloads, print or deployment tests occurred.

Executed in V8 with the literal contents of check.cjs and index.html as test and html:

```js
const out = Function(test + 'return verify')()(html)
const actual = JSON.stringify(out, null, 2) + '\n'
```

Result in golden.json. **335 assertions passed**, including 64 corner combinations, invalid inputs, default balances, bilingual strings, source keys, simple external-dependency scan, CSV/JSON strings, keyboard, jump, swipe and range handlers with minimal DOM stubs. No real layout or native events. Opening a source link intentionally requires internet. The offline checks are not a network trace.

During development the static scanner misread createObjectURL as a CSS URL. Restricted the pattern to a word boundary. A strict CSV golden check caught a default of 80.00000000000001. Computing the fractional recovery before multiplying yields 80. Final handler test covers the link back to the lab.

SHA-256 calculated in memory over UTF-8 with the standard abc test vector checked. Independent replay commands below were **not** run in a terminal. Review the code first and run offline in this folder with Git LF bytes.

```sh
sha256sum -c SHA256SUMS
node check.cjs | cmp - golden.json
```

Pending review: open index.html offline at 360×800 and 1280×800 in two browsers. Check both languages, keyboard-only operation, focus order, screen reader range labels and results, 200% zoom, long citations, swipe vs drag, exported bytes, print all 16 slides and inspect page breaks. Capture desktop/mobile before and after adjusting both labs. There was no existing matching route to photograph. Confirm no automatic requests. Site ownership, route, approved publishing path and release approval are not verified. SITE_DEPLOYMENT_BLOCKED.
