// A cycle consists of two ordinary, durable runs; after interruption the same
// parent ID reuses both receipts, including pending or unsettled work.
async function cycleChildId(parentId) {
  const hash = await crypto.subtle.digest("SHA-256", new TextEncoder().encode("climateos.watershed.followup.v1/" + parentId));
  const bytes = new Uint8Array(hash).slice(0, 16);
  bytes[6] = (bytes[6] & 15) | 128; // application-defined UUIDv8
  bytes[8] = (bytes[8] & 63) | 128;
  const hex = Array.from(bytes, b => b.toString(16).padStart(2, "0")).join("");
  return [hex.slice(0,8), hex.slice(8,12), hex.slice(12,16), hex.slice(16,20), hex.slice(20)].join("-");
}

function cycleLeadSource(receipt) {
  const valid = (receipt.discovery?.candidates || []).filter(item => {
    const doi = item?.doi;
    return typeof doi === "string" && doi.length <= 225 && /^10\.\d{4,9}\/[^\s\u0000-\u001f\u007f<>]+$/u.test(doi);
  });
  if (receipt.model?.status === "suggestion_only" && Object.hasOwn(receipt.model, "candidate_doi")) {
    return valid.find(item => item.doi === receipt.model.candidate_doi);
  }
  return valid[0];
}

function cycleEligibility(receipt) {
  if (receipt.status === "running" || receipt.status === "retry_available") return "first_in_progress";
  if (receipt.status !== "completed") return "first_incomplete";
  if (receipt.discovery?.status !== "found") return "no_candidate_sources";
  if (receipt.model?.status === "suggestion_only" && receipt.model.candidate_doi === null) return "model_found_no_relevant_source";
  if (!cycleLeadSource(receipt)) return "no_candidate_sources";
  return null;
}

async function cycleNextJob(first) {
  const doi = cycleLeadSource(first).doi;
  const generated = first.model?.status === "suggestion_only"
    ? first.model.next_question || first.model.text : null;
  const source = typeof generated === "string" && generated.trim() ? generated : first.environment?.next_question;
  const idea = String(source || "").replace(/[\u0000-\u001f\u007f-\u009f\u2028\u2029]/gu, " ").trim();
  const coverage = first.discovery.screening?.pass === "verification" ||
    first.discovery.query?.endsWith(" independent validation paired observations methods");
  const zh = first.language === "zh";
  const prefix = zh
    ? (coverage ? "核对覆盖：" : "核对证据：")
    : (coverage ? "Verify coverage: " : "Verify evidence: ");
  const suffix = zh ? ` （候选文献 DOI ${doi}）` : ` (candidate DOI ${doi})`;
  // Only text from the persisted first receipt can steer the next query.
  // The source DOI remains intact even for a long generated suggestion.
  const usable = 400 - prefix.length - suffix.length;
  const question = prefix + idea.slice(0, usable).replace(/[\ud800-\udbff]$/u, "") + suffix;
  return {
    id: await cycleChildId(first.id),
    parent_id: first.id,
    source_doi: doi,
    site: first.site.alias,
    service: first.site.service,
    change: first.proposal.change,
    question,
    language: first.language,
    mode: "public"
  };
}

function cycleMatchesJob(receipt, job) {
  const pending = ["running","retry_available"].includes(receipt.status);
  const lineageMatches = receipt.contribution?.parent_id === job.parent_id && receipt.discovery?.source_check?.doi === job.source_doi;
  return (pending || lineageMatches) && receipt.id === job.id && receipt.site?.alias === job.site && receipt.site?.service === job.service &&
    receipt.proposal?.change === job.change && receipt.proposal?.question === job.question &&
    receipt.language === job.language && receipt.mode === job.mode;
}

function cycleJSON(value, status) {
  return Response.json(value, {status, headers:{"Cache-Control":"no-store","X-Content-Type-Options":"nosniff"}});
}
function cycleOutcome(first, followup, stop, status = 200) {
  return cycleJSON({first, followup, stop_reason:stop, article_url:`/api/runs/${encodeURIComponent(first.id)}/article.md`}, status);
}
function cycleRequest(request, path, method, body) {
  const url = new URL(request.url);
  url.pathname = path;
  url.search = "";
  const headers = new Headers(request.headers);
  headers.delete("content-length");
  if (body === undefined) headers.delete("content-type");
  else headers.set("content-type", "application/json");
  return new Request(url, {method, headers, ...(body === undefined ? {} : {body:JSON.stringify(body)})});
}
async function cycleSubmit(request, env, api) {
  const url = new URL(request.url);
  url.pathname = "/api/runs";
  url.search = "";
  // The incoming body and Origin pass through the normal validation, size and
  // budget checks before any metadata search or generated follow-up is tried.
  const initial = await api(new Request(url, request), env);
  if (!initial.ok) return initial;
  const first = await initial.json();
  const stop = cycleEligibility(first);
  if (stop) return cycleOutcome(first, null, stop, initial.status);
  const job = await cycleNextJob(first);
  const response = await api(cycleRequest(request, "/api/runs", "POST", job), env);
  if (!response.ok) {
    return cycleOutcome(first, null, response.status === 409 ? "followup_id_conflict" : "followup_unavailable", response.status);
  }
  const second = await response.json();
  if (!cycleMatchesJob(second, job)) return cycleOutcome(first, null, "followup_id_conflict", 409);
  const reason = ["running","retry_available"].includes(second.status) ? "followup_in_progress"
    : second.status !== "completed" ? "followup_incomplete"
    : second.discovery?.source_check?.status !== "record_matched" ? "followup_source_unverified"
    : !second.discovery?.candidates?.length ? "followup_no_candidates"
    : "two_round_limit";
  return cycleOutcome(first, second, reason, response.status === 202 ? 202 : initial.status);
}

// Export plain prose, never an executable or automatically published article.
// The only links we emit are reconstructed from the DOI; supplied URLs, HTML,
// images, raw Markdown, and autolink punctuation cannot create markup here.
function cyclePlain(value) {
  return String(value ?? "").normalize("NFC")
    .replace(/[\u0000-\u001f\u007f-\u009f\u2028\u2029\u202a-\u202e\u2066-\u2069]/gu, " ")
    .replace(/[&<>"'\\`*_{}\[\]()#+\-!|~:@./=$%]/g, char => `&#${char.charCodeAt(0)};`);
}
function cycleCitation(source) {
  const title = cyclePlain(source.title || source.doi);
  const doi = typeof source.doi === "string" ? source.doi : "";
  if (!/^10\.\d{4,9}\/[^\s<>\u0000-\u001f\u007f]{1,220}$/u.test(doi)) return title;
  const safePath = doi.split("/").map(part => encodeURIComponent(part).replace(/[!'()*]/g, c => "%" + c.charCodeAt(0).toString(16))).join("/");
  const year = Number.isInteger(source.year) ? ` (${source.year})` : "";
  return `[${title}](<https://doi.org/${safePath}>)${year}`;
}
function cycleArticle(first, second, unavailable) {
  const zh = first.language === "zh";
  const label = (a,b) => zh ? a : b;
  const lines = [
    "---",
    `title: "${label("流域研究笔记", "Watershed research note")}"`,
    `slug: "watershed-${first.id}"`,
    `language: "${zh ? "zh" : "en"}"`,
    "draft: true",
    "---", "",
    `# ${label("流域研究笔记", "Watershed research note")} · ${cyclePlain(first.site.alias)}`, "",
    label("作者校阅草稿。转发前请确认场地、引文与披露授权。", "Private editorial draft. Check the site description, citations and disclosure permissions before sharing."), "",
    `## ${label("场地档案", "Site record")}`, "",
    `${label("公开别名", "Public-safe alias")} · ${cyclePlain(first.site.alias)}`, "",
    `${label("需要保持的服务", "Service to hold constant")} · ${cyclePlain(first.site.service)}`, "",
    `## ${label("可核查的改变", "Testable change")}`, "",
    cyclePlain(first.proposal.change), "", cyclePlain(first.proposal.question), "",
    `${label("比较基准", "Comparison basis")} · ${cyclePlain(first.proposal.comparison)}`, "",
    `## ${label("可复核的贡献", "Contributions and evidence")}`, ""
  ];
  for (const [index, r] of [first, second].filter(Boolean).entries()) {
    lines.push(`### ${index === 0 ? label("本次提交", "Submitted question") : label("自动复核线索", "Automatic follow-up")}`, "",
      `${label("回执", "Receipt")} · ${cyclePlain(r.id)} · ${cyclePlain(r.status)} · ${cyclePlain(r.created_at)}`, "",
      `SHA-256 · ${cyclePlain(r.contribution?.input_sha256)}`, "");
    if (index === 0 && r.contribution?.parent_id) lines.push(`${label("上一步回执", "Parent receipt")} · ${cyclePlain(r.contribution.parent_id)}`, "");
    if (index === 1) lines.push(
      first.model?.status === "suggestion_only" && (first.model.next_question || first.model.text)
        ? label("本轮采用首次回执中的模型建议，结合候选 DOI 后在公开索引内检索。", "This round used the model suggestion in the first receipt with its candidate DOI to frame a public-index query.")
        : label("本轮根据首次回执的待核问题和候选 DOI，自动选择了复核检索。", "This round used the first receipt’s evidence question and candidate DOI to select a verification search."), "",`${label("上一步回执", "Parent receipt")} · ${cyclePlain(first.id)}`, "", cyclePlain(r.proposal.question), "");
    const d = r.discovery || {};
    lines.push(`${label("检索来源", "Discovery source")} · ${cyclePlain(d.source || "Crossref")} · ${cyclePlain(d.status)} · ${cyclePlain(d.retrieved_at)}`, "");
    if (d.source_check) {
      const check = d.source_check;
      lines.push(`${label("候选文献逐条核对", "Individual candidate check")} · ${cycleCitation({doi:check.doi})} · ${cyclePlain(check.status)} · ${cyclePlain(check.retrieved_at)}`, "");
      if (check.reference_dois?.length) lines.push(`${label("记录所列参考文献", "References listed in the record")} · ${check.reference_dois.map(doi => cycleCitation({doi})).join(" · ")}`, "");
    }
    if (d.query) lines.push(`${label("检索词", "Query")} · ${cyclePlain(d.query)}`, "");
    if (d.result_sha256) lines.push(`${label("书目结果摘要", "Metadata digest")} · ${cyclePlain(d.result_sha256)}`, "");
    for (const source of d.candidates || []) lines.push(`- ${cycleCitation(source)}`);
    lines.push("");
    if (r.model?.status === "suggestion_only") lines.push(`${label("模型提出的待核建议", "Unverified model suggestion")} · ${cyclePlain(r.model.text)}`, "");
  }
  if (!second) lines.push(unavailable
    ? label("导出时无法核对后续回执。", "The follow-up receipt could not be verified during export.")
    : label("此导出没有已核对的后续回执。", "No verified follow-up receipt accompanies this export."), "");
  lines.push(`## ${label("场地与环境的关系", "Link to the receiving environment")}`, "",
    label("书目记录提供候选线索。此研究尚无足够现场证据确认环境影响。", "Bibliographic records are discovery leads. The available site evidence does not establish an environmental outcome."), "",
    `${label("待补证据", "Missing evidence")} · ${cyclePlain(first.environment?.missing)}`, "",
    `${label("接下来问", "Next question")} · ${cyclePlain((second || first).environment?.next_question)}`, "");
  return lines.join("\n");
}

export async function cycleApi(request, env, api) {
  const {pathname} = new URL(request.url);
  if (pathname === "/api/cycles" && request.method === "POST") return cycleSubmit(request, env, api);
  const match = /^\/api\/runs\/([A-Za-z0-9][A-Za-z0-9_-]{0,79})\/article\.md$/.exec(pathname);
  if (request.method !== "GET" || !match) return api(request, env);
  const initial = await api(cycleRequest(request, "/api/runs/"+match[1], "GET"), env);
  if (!initial.ok) return initial;
  const first = await initial.json();
  let second = null;
  let unavailable = false;
  if (!cycleEligibility(first)) {
    const job = await cycleNextJob(first);
    const response = await api(cycleRequest(request, "/api/runs/"+job.id, "GET"), env);
    if (response.ok) {
      const candidate = await response.json();
      if (cycleMatchesJob(candidate, job)) second = candidate;
      else unavailable = true;
    } else unavailable = response.status !== 404;
  }
  return new Response(cycleArticle(first, second, unavailable), {headers:{
    "Content-Type":"text/markdown; charset=utf-8","Cache-Control":"no-store","X-Content-Type-Options":"nosniff",
    "Content-Disposition":`attachment; filename="watershed-${match[1]}.md"`,"Content-Security-Policy":"default-src 'none'; sandbox"
  }});
}
