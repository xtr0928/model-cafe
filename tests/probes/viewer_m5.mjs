import fs from "node:fs";
import vm from "node:vm";

// M5「命令与审批」面板的独立校验。
// 用法：node tests/probes/viewer_m5.mjs            正常校验
//       node tests/probes/viewer_m5.mjs --mutate   变异校验（应失败，证明断言咬得住）

const mutate = process.argv.includes("--mutate");
let html = fs.readFileSync("platform/web/event-viewer.html", "utf8");
if (mutate) {
  const anchor = 'c1.state = p.to_state ? String(p.to_state) : cst;';
  if (html.indexOf(anchor) < 0) { console.log("MUTATE SETUP FAIL: 找不到变异锚点"); process.exit(2); }
  html = html.replace(anchor, "c1.state = cst;");
}

const m = html.match(/<script>([\s\S]*?)<\/script>/);
if (!m) { console.log("FAIL: 没取到内联脚本"); process.exit(1); }
const sandbox = { module: { exports: {} }, console };
vm.createContext(sandbox);
vm.runInContext(m[1], sandbox);
const api = sandbox.module.exports;

const problems = [];
function check(cond, msg) { if (!cond) { problems.push(msg); } }

// ---------- 1. 13 个 M5 事件的中文说明 ----------
const labels = {
  "command.proposed": "命令已提议",
  "command.approved": "命令已批准",
  "command.denied": "命令被拒",
  "command.executing": "命令执行中",
  "command.executed": "命令已执行",
  "command.failed": "命令执行失败",
  "command.expired": "批准已过期",
  "command.conflict": "命令冲突",
  "command.cancelled": "命令已撤销",
  "approval.granted": "人类批准",
  "approval.denied": "人类拒绝",
  "run.cancel_requested": "登记了取消请求",
  "run.cancel_not_effective": "取消未生效"
};
for (const t of Object.keys(labels)) {
  check(api.typeLabel(t) === labels[t], "中文说明不对：" + t + " → " + JSON.stringify(api.typeLabel(t)));
}
check(Object.keys(labels).length === 13, "封闭清单应是 13 个事件");

// ---------- 2. 哪些算错误事件 ----------
const errTypes = ["command.denied", "command.failed", "command.conflict", "command.expired"];
const okTypes = ["command.proposed", "command.approved", "command.executing", "command.executed",
                 "command.cancelled", "approval.granted", "approval.denied",
                 "run.cancel_requested", "run.cancel_not_effective"];
for (const t of errTypes) {
  check(api.isErrorEvent({ type: t, payload: {} }) === true, t + " 应算错误事件");
}
for (const t of okTypes) {
  check(api.isErrorEvent({ type: t, payload: {} }) === false, t + " 不该算错误事件");
}

// ---------- 3. 合成 M5 事件 ----------
function ev(seq, type, payload, extra) {
  const base = { seq: seq, ts: "2026-12-11T20:00:00.000+08:00", type: type,
    run_id: null, stage_id: null, attempt_id: null, agent_id: null,
    actor: { type: "platform", id: "cafe" }, payload: payload || {}, schema: 1 };
  return Object.assign(base, extra || {});
}
const human = { type: "human", id: "xu" };
const synth = [
  ev(1, "command.proposed", { command_id: "cmd_A", type: "run.start", risk: "L2",
    target: { kind: "workflow", id: "plan-review-fix" }, action_hash: "sha256:aaa",
    expected_revision: "sha256:bbb", dry_run: false, requester: { type: "cli", id: "xu" },
    reason: "跑一遍示例", params_keys: ["flow_pkg", "project"] }, { actor: { type: "cli", id: "xu" } }),
  ev(2, "command.denied", { command_id: "cmd_A", to_state: "proposed", reason: "approval_required" }),
  ev(3, "approval.granted", { command_id: "cmd_A", approval_id: "apv_1", action_hash: "sha256:aaa",
    expected_revision: "sha256:bbb", approver: human }, { actor: human }),
  ev(4, "command.approved", { command_id: "cmd_A", to_state: "approved" }, { actor: human }),
  ev(5, "command.executing", { command_id: "cmd_A", to_state: "executing" }),
  ev(6, "command.executed", { command_id: "cmd_A", to_state: "executed", run_id: "run_x",
    result: { run_id: "run_x", started: true } }),
  ev(7, "command.proposed", { command_id: "cmd_B", type: "run.validate", risk: "L1",
    target: { kind: "workflow", id: "plan-review-fix" }, expected_revision: "sha256:ccc",
    dry_run: true, requester: { type: "cli", id: "xu" }, reason: "先看看能不能跑" }),
  ev(8, "command.executed", { command_id: "cmd_B", to_state: "executed", result: { dry_run: true } }),
  ev(9, "command.proposed", { command_id: "cmd_C", type: "run.cancel", risk: "L2",
    target: { kind: "run", id: "run_x" }, expected_revision: "sha256:ddd", dry_run: false,
    requester: { type: "cli", id: "xu" }, reason: "不要了" }),
  ev(10, "command.conflict", { command_id: "cmd_C", to_state: "conflict", reason: "revision_conflict" }),
  ev(11, "command.proposed", { command_id: "cmd_D", type: "binding.apply_update", risk: "L2",
    target: { kind: "binding", id: "/tmp/platform.toml" }, expected_revision: "sha256:eee",
    dry_run: false, requester: { type: "cli", id: "xu" }, reason: "换模型" }),
  ev(12, "approval.denied", { command_id: "cmd_D", approval_id: "apv_2", approver: human, reason: "先别改" }, { actor: human }),
  ev(13, "command.denied", { command_id: "cmd_D", to_state: "rejected", reason: "approval_denied" }),
  ev(14, "run.cancel_requested", { reason: "不要了" }, { run_id: "run_x" }),
  ev(15, "run.cancel_not_effective", { turn_status: "completed" }, { run_id: "run_x", stage_id: "stg_x", attempt_id: "att_x" }),
  ev(16, "run.state.changed", { from: "running", to: "cancelling" }, { run_id: "run_x" })
].map(function (x) { return JSON.stringify(x); }).join("\n");

const parsed = api.parseEvents(synth);
check(parsed.errors.length === 0, "合成事件不应有解析错误");
const v = api.buildRunView(parsed.events);

const ids = Object.keys(v.commands);
check(ids.length === 4, "应重建出 4 条命令，实际 " + ids.length);

const A = v.commands["cmd_A"];
check(!!A, "cmd_A 应存在");
if (A) {
  check(A.type === "run.start" && A.risk === "L2", "cmd_A 的类型与风险不对");
  check(A.target && A.target.kind === "workflow" && A.target.id === "plan-review-fix", "cmd_A 的目标不对");
  check(A.dryRun === false, "cmd_A 不是 dry-run");
  check(A.state === "executed", "cmd_A 终态应为 executed，实际 " + A.state);
  check(A.runId === "run_x", "cmd_A 应记住 run_id");
  check(A.result && A.result.started === true, "cmd_A 应记住执行结果");
  check(A.paramsKeys && A.paramsKeys.length === 2, "cmd_A 应记住 params_keys");
  check(A.history.length === 5, "cmd_A 应有 5 条状态事件，实际 " + A.history.length);
  check(A.history[1].event === "denied", "cmd_A 第二条应是 denied 事件");
  check(A.history[1].state === "proposed", "未批准被拒后状态应保持 proposed，实际 " + A.history[1].state);
  check(A.history[1].reason === "approval_required", "未批准被拒的原因应是 approval_required");
  check(A.approvals.length === 1 && A.approvals[0].granted === true, "cmd_A 应有一次人类批准");
  check(A.approvals[0].approver && A.approvals[0].approver.type === "human", "批准人应是人类");
  check(A.approvals[0].approvalId === "apv_1", "应记住 approval_id");
}

const B = v.commands["cmd_B"];
check(!!B, "cmd_B 应存在");
if (B) {
  check(B.dryRun === true, "cmd_B 应是 dry-run");
  check(B.risk === "L1", "cmd_B 风险应为 L1");
  check(B.approvals.length === 0, "L1 命令不该有审批记录");
  check(B.state === "executed", "cmd_B 终态应为 executed");
}

const C = v.commands["cmd_C"];
check(!!C, "cmd_C 应存在");
if (C) {
  check(C.state === "conflict", "cmd_C 应为 conflict，实际 " + C.state);
  check(C.history[C.history.length - 1].reason === "revision_conflict", "冲突原因应是 revision_conflict");
  check(C.approvals.length === 0, "cmd_C 没有批准");
}

const D = v.commands["cmd_D"];
check(!!D, "cmd_D 应存在");
if (D) {
  check(D.state === "rejected", "人类拒绝后 cmd_D 应为 rejected，实际 " + D.state);
  check(D.approvals.length === 1 && D.approvals[0].granted === false, "cmd_D 应记一次被拒的批准");
}

check(v.cancelRequests.length === 1 && v.cancelRequests[0].runId === "run_x", "应记 1 次取消请求");
check(v.cancelNotEffective.length === 1, "应记 1 次取消未生效");
check(v.cancelNotEffective[0] && v.cancelNotEffective[0].turnStatus === "completed", "取消未生效应带本轮结局");
check(v.cancelNotEffective[0] && v.cancelNotEffective[0].stageId === "stg_x", "取消未生效应带 stage_id");

// ---------- 4. 旧行为没被弄坏 ----------
const a = api.analyze(parsed.events);
check(a.count === 16 && a.monotonic === true, "analyze 行为被弄坏了");
check(a.errorCount === 3, "错误事件应为 3 条（两次 denied 一次 conflict），实际 " + a.errorCount);
check(Object.keys(v.runs).length === 1 && v.runs["run_x"].state === "cancelling", "run 状态重建被弄坏了");

if (problems.length) {
  console.log(mutate ? "MUTATE FAIL（预期失败）" : "M5 VIEWER FAIL");
  for (const p of problems) { console.log(" - " + p); }
  process.exit(1);
}
console.log("M5 VIEWER OK: 13 个中文说明、错误分类、4 条命令重建、取消请求与取消未生效、" +
  (mutate ? "（变异后仍通过——断言没咬住！）" : "旧行为未变"));
