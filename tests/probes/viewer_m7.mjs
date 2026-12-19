import fs from "node:fs";
import vm from "node:vm";

// M7「provider 档案、四道闸与切换」面板的独立校验。
// 用法：node tests/probes/viewer_m7.mjs            正常校验
//       node tests/probes/viewer_m7.mjs --mutate   变异校验（应失败，证明断言咬得住）

const mutate = process.argv.includes("--mutate");
let html = fs.readFileSync("platform/web/event-viewer.html", "utf8");
if (mutate) {
  const anchor = "passed: p.passed === true,";
  if (html.indexOf(anchor) < 0) { console.log("MUTATE SETUP FAIL: 找不到变异锚点"); process.exit(2); }
  html = html.replace(anchor, "passed: true,");
}

const m = html.match(/<script>([\s\S]*?)<\/script>/);
if (!m) { console.log("FAIL: 没取到内联脚本"); process.exit(1); }
const sandbox = { module: { exports: {} }, console };
vm.createContext(sandbox);
vm.runInContext(m[1], sandbox);
const api = sandbox.module.exports;

const problems = [];
function check(cond, msg) { if (!cond) { problems.push(msg); } }

function ev(seq, type, payload, extra) {
  const base = { seq: seq, ts: "2026-12-11T20:00:00.000+08:00", type: type,
    run_id: null, stage_id: null, attempt_id: null, agent_id: null,
    actor: { type: "platform", id: "cafe" }, payload: payload || {}, schema: 1 };
  return Object.assign(base, extra || {});
}

// ---------- 1. 三个 M7 事件的中文说明 ----------
const labels = {
  "provider.gate.checked": "provider 四道闸已查",
  "provider.exhausted": "provider 额度耗尽",
  "provider.switched": "provider 已切换"
};
for (const [type, want] of Object.entries(labels)) {
  const got = api.typeLabel(type);
  check(got === want, "中文说明不对：" + type + " 实际 " + JSON.stringify(got));
}
check(api.typeLabel("no.such.type") === "", "未知类型应返回空串");
check(Object.keys(labels).length === 3, "M7 事件应是 3 个");

// ---------- 2. 错误分类 ----------
check(api.isErrorEvent(ev(1, "provider.exhausted", {})) === true, "额度耗尽应算错误事件");
check(api.isErrorEvent(ev(2, "provider.gate.checked", {})) === false, "四道闸判定不该算错误事件");
check(api.isErrorEvent(ev(3, "provider.switched", {})) === false, "切换不该算错误事件");

// ---------- 3. 视图重建 ----------
const synth = [
  ev(1, "provider.gate.checked", { harness: "kimi", provider: "moonshot",
      gates: { tool_calls: { ok: true }, streaming: { ok: true },
               context_params: { ok: true }, min_e2e: { ok: false } },
      missing: ["min_e2e"], passed: false,
      evidence_path: "tests/probes/logs/m7/kimi-moonshot-probe.json" }),
  ev(2, "provider.gate.checked", { harness: "kimi", provider: "moonshot",
      missing: [], passed: true }),
  ev(3, "provider.exhausted", { harness: "kimi", provider: "moonshot", reason: "usage_limit" },
     { run_id: "run_01", stage_id: "stg_02", attempt_id: "att_02" }),
  // 权威形状：嵌套 from/to + confirmed
  ev(4, "provider.switched", { role: "planner",
      from: { harness: "kimi", provider: "moonshot" },
      to: { harness: "dsh", provider: "deepseek" },
      reason: "额度耗尽", confirmed: true,
      command_id: "cmd_07", impact: "已产出产物不受影响" }),
  // 兼容形状：扁平键 + human_confirmed
  ev(5, "provider.switched", { role: "reviewer", from_provider: "moonshot",
      to_provider: "deepseek", human_confirmed: false }),
  // 带 model 的嵌套身份；confirmed 是字符串 "true" 不算人工确认
  ev(6, "provider.switched", { role: "fixer",
      from: { harness: "kimi", provider: "moonshot", model: "m1" },
      to: { harness: "kimi", provider: "moonshot", model: "m2" },
      confirmed: "true" }),
  ev(7, "provider.something.else", { whatever: 1 })
].map(function (x) { return JSON.stringify(x); }).join("\n");

const parsed = api.parseEvents(synth);
check(parsed.errors.length === 0, "合成事件不应有解析错误");
const v = api.buildRunView(parsed.events);

check(v.provider && typeof v.provider === "object", "视图里应有 provider 块");
check(v.provider.gateChecks.length === 2, "四道闸判定应记 2 次，实际 " + v.provider.gateChecks.length);

const g0 = v.provider.gateChecks[0];
check(!!g0, "第一条判定要存在");
if (g0) {
  check(g0.harness === "kimi" && g0.provider === "moonshot", "判定的 harness/provider 不对");
  check(g0.passed === false, "缺一闸时 passed 必须是 false，实际 " + g0.passed);
  check(g0.missing.length === 1 && g0.missing[0] === "min_e2e", "缺项列表不对：" + JSON.stringify(g0.missing));
  check(g0.evidencePath === "tests/probes/logs/m7/kimi-moonshot-probe.json", "证据路径不对");
  check(g0.model === "", "没给 model 时应是空串");
}
const g1 = v.provider.gateChecks[1];
if (g1) {
  check(g1.passed === true, "四项全过时 passed 应为 true");
  check(g1.missing.length === 0, "全过时缺项应为空");
}

check(v.provider.exhausted.length === 1, "额度耗尽应记 1 次");
const x0 = v.provider.exhausted[0];
if (x0) {
  check(x0.runId === "run_01" && x0.stageId === "stg_02" && x0.attemptId === "att_02",
        "耗尽事件的三层 id 不对：" + JSON.stringify(x0));
  check(x0.harness === "kimi" && x0.provider === "moonshot", "耗尽事件的 provider 身份不对");
  check(x0.reason === "usage_limit", "耗尽原因不对");
}

check(v.provider.switched.length === 3, "切换应记 3 次，实际 " + v.provider.switched.length);
const s0 = v.provider.switched[0];
if (s0) {
  check(s0.role === "planner", "切换的角色不对");
  check(s0.fromProvider === "kimi/moonshot", "嵌套 from 没认对：" + s0.fromProvider);
  check(s0.toProvider === "dsh/deepseek", "嵌套 to 没认对：" + s0.toProvider);
  check(s0.humanConfirmed === true, "confirmed=true 应算人工确认");
  check(s0.commandId === "cmd_07", "切换关联的命令 id 不对");
  check(s0.impact === "已产出产物不受影响", "切换影响说明不对");
}
const s1 = v.provider.switched[1];
if (s1) {
  check(s1.fromProvider === "moonshot" && s1.toProvider === "deepseek",
        "扁平兼容键没认：" + JSON.stringify(s1));
  check(s1.humanConfirmed === false, "human_confirmed=false 时必须是 false");
}
const s2 = v.provider.switched[2];
if (s2) {
  check(s2.fromProvider === "kimi/moonshot/m1", "带 model 的 from 不对：" + s2.fromProvider);
  check(s2.toProvider === "kimi/moonshot/m2", "带 model 的 to 不对：" + s2.toProvider);
  check(s2.humanConfirmed === false, "confirmed 是字符串 \"true\" 时不能算人工确认");
}

// ---------- 4. 未知 provider.* 事件不崩、不乱记 ----------
const onlyUnknown = api.buildRunView(api.parseEvents([
  JSON.stringify(ev(1, "provider.something.else", { a: 1 }))
].join("\n")).events);
check(onlyUnknown.provider.gateChecks.length === 0 &&
      onlyUnknown.provider.exhausted.length === 0 &&
      onlyUnknown.provider.switched.length === 0,
      "未知 provider.* 事件不该被记进三个列表");

// ---------- 5. 空数据不崩 ----------
const empty = api.buildRunView([]);
check(empty.provider && empty.provider.gateChecks.length === 0, "空事件也要有 provider 块");

// ---------- 6. 旧行为没被弄坏 ----------
const a = api.analyze(parsed.events);
check(a.count === 7 && a.monotonic === true, "analyze 行为被弄坏了");
check(api.typeLabel("command.proposed") === "命令已提议", "M5 的中文说明被弄坏了");
check(api.typeLabel("agent.guidance.queued") === "指导已排队", "M6 的中文说明被弄坏了");
check(api.typeLabel("readonly.violation") === "只读阶段有改动", "M4 的中文说明被弄坏了");

if (problems.length) {
  console.log(mutate ? "MUTATE FAIL（预期失败）" : "M7 VIEWER FAIL");
  for (const p of problems) { console.log(" - " + p); }
  process.exit(1);
}
console.log(mutate
  ? "MUTATE PASS（变异后仍通过——断言没咬住！）"
  : "M7 VIEWER OK: 3 个中文说明、错误分类、四道闸/耗尽/切换重建（嵌套与扁平两种形状）、未知事件、旧行为未变");
