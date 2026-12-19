import fs from "node:fs";
import vm from "node:vm";

// M6「平台助手与派发指导」面板的独立校验。
// 用法：node tests/probes/viewer_m6.mjs            正常校验
//       node tests/probes/viewer_m6.mjs --mutate   变异校验（应失败，证明断言咬得住）

const mutate = process.argv.includes("--mutate");
let html = fs.readFileSync("platform/web/event-viewer.html", "utf8");
if (mutate) {
  const anchor = "gitem.state = gkind;";
  if (html.indexOf(anchor) < 0) { console.log("MUTATE SETUP FAIL: 找不到变异锚点"); process.exit(2); }
  html = html.replace(anchor, 'gitem.state = "queued";');
}

const m = html.match(/<script>([\s\S]*?)<\/script>/);
if (!m) { console.log("FAIL: 没取到内联脚本"); process.exit(1); }
const sandbox = { module: { exports: {} }, console };
vm.createContext(sandbox);
vm.runInContext(m[1], sandbox);
const api = sandbox.module.exports;

const problems = [];
function check(cond, msg) { if (!cond) { problems.push(msg); } }

// ---------- 1. 八个 M6 事件的中文说明 ----------
const labels = {
  "assistant.session.started": "助手会话开始",
  "assistant.session.ended": "助手会话结束",
  "assistant.tool.called": "助手调了只读工具",
  "assistant.tool.denied": "助手工具被拒",
  "assistant.command.proposed": "助手提议了命令",
  "agent.guidance.queued": "指导已排队",
  "agent.guidance.injected": "指导已注入下一阶段",
  "agent.guidance.rejected": "指导被作废"
};
for (const [type, want] of Object.entries(labels)) {
  const got = api.typeLabel(type);
  check(got === want, "中文说明不对：" + type + " 实际 " + JSON.stringify(got));
}
check(api.typeLabel("no.such.type") === "", "未知类型应返回空串");
check(Object.keys(labels).length === 8, "M6 事件应是 8 个");

// ---------- 2. 错误分类 ----------
function ev(seq, type, payload, extra) {
  const base = { seq: seq, ts: "2026-12-11T20:00:00.000+08:00", type: type,
    run_id: null, stage_id: null, attempt_id: null, agent_id: null,
    actor: { type: "platform", id: "cafe" }, payload: payload || {}, schema: 1 };
  return Object.assign(base, extra || {});
}
check(api.isErrorEvent(ev(1, "assistant.tool.denied", {})) === true, "助手工具被拒应算错误事件");
check(api.isErrorEvent(ev(2, "agent.guidance.rejected", {})) === true, "指导被作废应算错误事件");
check(api.isErrorEvent(ev(3, "assistant.tool.called", {})) === false, "助手调工具不该算错误事件");
check(api.isErrorEvent(ev(4, "agent.guidance.queued", {})) === false, "指导排队不该算错误事件");
check(api.isErrorEvent(ev(5, "agent.guidance.injected", {})) === false, "指导注入不该算错误事件");
check(api.isErrorEvent(ev(6, "assistant.session.started", {})) === false, "会话开始不该算错误事件");

// ---------- 3. 助手会话与工具 ----------
const synth = [
  ev(1, "assistant.session.started", { session_id: "ast_01", name: "platform-helper" },
     { actor: { type: "assistant", id: "assistant:platform-helper" } }),
  ev(2, "assistant.tool.called", { session_id: "ast_01", tool: "get_stage" }),
  ev(3, "assistant.tool.called", { session_id: "ast_01", tool: "list_agents" }),
  ev(4, "assistant.tool.denied", { session_id: "ast_01", title: "shell", reason: "助手没有 shell" }),
  ev(5, "assistant.command.proposed", { session_id: "ast_01", command_id: "cmd_02",
      type: "agent.send_guidance", risk: "L2", next_step: "awaiting_human_approval" }),
  ev(6, "agent.guidance.queued", { guidance_id: "gud_01", run_id: "run_01",
      created_by: "assistant:platform-helper", text_length: 42 }),
  ev(7, "agent.guidance.injected", { guidance_id: "gud_01", run_id: "run_01",
      stage_id: "stg_02", injected_stage_id: "stg_02" }),
  ev(8, "agent.guidance.queued", { guidance_id: "gud_02", run_id: "run_01", text_length: 7 }),
  ev(9, "agent.guidance.rejected", { run_id: "run_01", guidance_ids: ["gud_02"], reason: "run_ended" }),
  ev(10, "assistant.session.ended", { session_id: "ast_01" })
].map(function (x) { return JSON.stringify(x); }).join("\n");

const parsed = api.parseEvents(synth);
check(parsed.errors.length === 0, "合成事件不应有解析错误");
const v = api.buildRunView(parsed.events);

check(v.assistant && typeof v.assistant === "object", "视图里应有 assistant 块");
const sess = v.assistant.sessions["ast_01"];
check(!!sess, "应重建出助手会话 ast_01");
if (sess) {
  check(sess.state === "ended", "会话终态应为 ended，实际 " + sess.state);
  check(sess.name === "platform-helper", "会话名应为 platform-helper");
  check(sess.startedSeq === 1 && sess.endedSeq === 10, "会话起止 seq 不对");
}
check(v.assistant.toolCalls === 2, "只读工具调用应记 2 次，实际 " + v.assistant.toolCalls);
check(v.assistant.denied === 1, "被拒应记 1 次，实际 " + v.assistant.denied);
check(v.assistant.deniedItems.length === 1, "被拒明细应有 1 条");
if (v.assistant.deniedItems.length) {
  check(v.assistant.deniedItems[0].title === "shell", "被拒标题不对");
  check(v.assistant.deniedItems[0].reason === "助手没有 shell", "被拒原因不对");
}
check(v.assistant.proposed.length === 1, "提议命令应记 1 条");
if (v.assistant.proposed.length) {
  const pr = v.assistant.proposed[0];
  check(pr.commandId === "cmd_02", "提议的命令 id 不对");
  check(pr.type === "agent.send_guidance", "提议的命令类型不对");
  check(pr.risk === "L2", "提议的风险档不对");
  check(pr.nextStep === "awaiting_human_approval", "提议的下一步不对");
}

// ---------- 4. 指导重建 ----------
check(v.guidance && typeof v.guidance === "object", "视图里应有 guidance 块");
check(v.guidance.counts.queued === 2, "排队计数应为 2，实际 " + v.guidance.counts.queued);
check(v.guidance.counts.injected === 1, "注入计数应为 1，实际 " + v.guidance.counts.injected);
check(v.guidance.counts.rejected === 1, "作废计数应为 1，实际 " + v.guidance.counts.rejected);
const g1 = v.guidance.items["gud_01"];
const g2 = v.guidance.items["gud_02"];
check(!!g1 && !!g2, "两条指导都要重建出来");
if (g1) {
  check(g1.state === "injected", "gud_01 状态应为 injected，实际 " + g1.state);
  check(g1.runId === "run_01", "gud_01 的 run 不对");
  check(g1.injectedStageId === "stg_02", "gud_01 的注入阶段不对");
  check(g1.textLength === 42, "gud_01 的文本长度不对");
  check(g1.createdBy === "assistant:platform-helper", "gud_01 的创建者不对");
}
if (g2) {
  check(g2.state === "rejected", "gud_02 状态应为 rejected，实际 " + g2.state);
  check(g2.reason === "run_ended", "gud_02 的作废原因不对");
}

// ---------- 5. 事件里没有指导原文也能重建 ----------
const noText = api.buildRunView(api.parseEvents([
  JSON.stringify(ev(1, "agent.guidance.queued", { guidance_id: "gud_09", run_id: "run_9" }))
].join("\n")).events);
check(noText.guidance.items["gud_09"] && noText.guidance.items["gud_09"].state === "queued",
  "缺 text 字段时也应能重建");
check(noText.guidance.items["gud_09"].textLength === null, "没有 text_length 时应为 null");

// ---------- 6. 旧行为没被弄坏 ----------
const a = api.analyze(parsed.events);
check(a.count === 10 && a.monotonic === true, "analyze 行为被弄坏了");
check(api.typeLabel("command.proposed") === "命令已提议", "M5 的中文说明被弄坏了");
check(api.typeLabel("readonly.violation") === "只读阶段有改动", "M4 的中文说明被弄坏了");

if (problems.length) {
  console.log(mutate ? "MUTATE FAIL（预期失败）" : "M6 VIEWER FAIL");
  for (const p of problems) { console.log(" - " + p); }
  process.exit(1);
}
console.log(mutate
  ? "MUTATE PASS（变异后仍通过——断言没咬住！）"
  : "M6 VIEWER OK: 8 个中文说明、错误分类、助手会话与工具重建、指导三态与计数、旧行为未变");
