import fs from "node:fs";
import vm from "node:vm";

const html = fs.readFileSync("platform/web/event-viewer.html", "utf8");
const m = html.match(/<script>([\s\S]*?)<\/script>/);
const sandbox = { module: { exports: {} }, console };
vm.createContext(sandbox);
vm.runInContext(m[1], sandbox);
const api = sandbox.module.exports;

const problems = [];
function check(cond, msg) { if (!cond) { problems.push(msg); } }

check(typeof api.buildRunView === "function", "没有 buildRunView");
check(typeof api.typeLabel === "function", "没有 typeLabel");

// 1. 真实 M3 运行数据
const realPath = process.argv[2];
if (realPath && fs.existsSync(realPath)) {
  const parsed = api.parseEvents(fs.readFileSync(realPath, "utf8"));
  const v = api.buildRunView(parsed.events);
  const runIds = Object.keys(v.runs);
  check(runIds.length === 1, "应重建出 1 个 run，实际 " + runIds.length);
  const run = v.runs[runIds[0]];
  check(run.state === "succeeded", "run 终态应为 succeeded，实际 " + run.state);
  check(run.states.length === 5, "run 应有 5 次迁移，实际 " + run.states.length);
  const stageIds = Object.keys(v.stages);
  check(stageIds.length === 2, "应有 2 个 stage，实际 " + stageIds.length);
  for (const sid of stageIds) {
    const st = v.stages[sid];
    const seq = st.states.map(function (x) { return x.to; }).join(">");
    check(seq === "dispatching>running>gating>succeeded", "stage 迁移顺序不对：" + seq);
    check(st.attemptIds.length === 1, "stage 应有 1 个 attempt");
  }
  const attemptIds = Object.keys(v.attempts);
  check(attemptIds.length === 2, "应有 2 个 attempt，实际 " + attemptIds.length);
  for (const aid of attemptIds) {
    check(v.attempts[aid].state === "ended", "attempt 应为 ended");
    check(v.attempts[aid].endReason === "completed", "end_reason 应为 completed");
  }
  const artIds = Object.keys(v.artifacts);
  check(artIds.length === 2, "应有 2 个产物，实际 " + artIds.length);
  for (const id of artIds) {
    const a = v.artifacts[id];
    check(a.sha256 && a.sha256.length === 64, "产物应带 64 位 sha256：" + id);
    check(typeof a.bytes === "number" && a.bytes > 0, "产物应带字节数：" + id);
  }
  const withUp = artIds.filter(function (id) { return (v.artifacts[id].upstream || []).length > 0; });
  check(withUp.length === 1, "应恰好有一个产物登记了上游，实际 " + withUp.length);
  check(v.flow && v.flow.workflow_id === "plan-then-review", "flow.loaded 应带工作流 id");
  // M4 起每个阶段都会拍快照并比对；只读强制接进工头后，真实运行里必须有这些事件。
  check(v.readonly.snapshots >= 2, "真实运行应至少拍 2 次快照，实际 " + v.readonly.snapshots);
  check(v.readonly.snapshots === v.readonly.compared,
    "快照与比对必须成对：taken " + v.readonly.snapshots + " compared " + v.readonly.compared);
  check(v.readonly.modeLocks.length === 2, "两个阶段都应落模式锁结论，实际 " + v.readonly.modeLocks.length);
  check(v.readonly.violations.length === 0, "真实运行不该有只读违规，实际 " + v.readonly.violations.length);
  check(v.readonly.denied === 0, "这轮模型没发写请求，被拒数应为 0，实际 " + v.readonly.denied);
} else {
  problems.push("没找到真实数据文件：" + realPath);
}

// 2. 合成的 M4 事件
function ev(seq, type, payload, extra) {
  const base = { seq: seq, ts: "2026-12-11T17:00:00.000+08:00", type: type,
    run_id: "run_x", stage_id: null, attempt_id: null, agent_id: null,
    actor: { type: "platform", id: "cafe" }, payload: payload || {}, schema: 1 };
  return Object.assign(base, extra || {});
}
const synth = [
  ev(1, "run.state.changed", { from: "created", to: "initialized" }),
  ev(2, "run.state.changed", { from: "initialized", to: "running" }),
  ev(3, "stage.dispatched", { node_id: "n_review", role: "reviewer", mode: "readonly", harness: "kimi", model: "kimi-k2" }, { stage_id: "stg_x" }),
  ev(4, "stage.state.changed", { from: "pending", to: "dispatching" }, { stage_id: "stg_x" }),
  ev(5, "readonly.snapshot.taken", { level: "audit-readonly", digest_skipped: ["big.bin"] }, { stage_id: "stg_x" }),
  ev(6, "readonly.mode_lock", { mode: "readonly", supported: false, reason: "Kimi 不接受 session/set_mode" }, { stage_id: "stg_x" }),
  ev(7, "permission.denied", { title: "write file" }, { stage_id: "stg_x" }),
  ev(8, "readonly.snapshot.compared", { level: "audit-readonly" }, { stage_id: "stg_x" }),
  ev(9, "readonly.violation", { changed: [{ path: "src/a.py" }], added: [], removed: [] }, { stage_id: "stg_x" }),
  ev(10, "mustfix.parsed", { count: 2 }, { stage_id: "stg_x" }),
  ev(11, "mustfix.ids_generated", { generated: ["MF-stg_x-1", "MF-stg_x-2"] }, { stage_id: "stg_x" }),
  ev(12, "mustfix.gate.blocked", { open: ["MF-stg_x-2"], unanswered: [], reason: "还有未闭环的 id" }, { stage_id: "stg_x" }),
  ev(13, "failure.classified", { category: "readonly_violation", action: "fail_stage", retryable: false, terminal: "failed" }),
  ev(14, "failure.classified", { category: "weird", action: "stop", retryable: false, terminal: "failed", unknown: true }),
  ev(15, "outbox.enqueued", { op_id: "op_1", kind: "contribute" }),
  ev(16, "outbox.sent", { op_id: "op_1", attempts: 1 }),
  ev(17, "outbox.sync_unknown", { op_id: "op_1", attempts: 1, last_error: "timeout" }),
  ev(18, "run.rejected", { category: "workspace_dirty", action: "reject", terminal: "failed", reason: "工作区脏" })
].map(function (x) { return JSON.stringify(x); }).join("\n");

const p2 = api.parseEvents(synth);
check(p2.errors.length === 0, "合成事件不应有解析错误");
const v2 = api.buildRunView(p2.events);
check(v2.runs["run_x"].state === "running", "合成 run 终态应为 running");
check(v2.stages["stg_x"].nodeId === "n_review", "stage 应记住 node_id");
check(v2.stages["stg_x"].mode === "readonly", "stage 应记住 mode");
check(v2.readonly.snapshots === 1, "快照计数应为 1");
check(v2.readonly.compared === 1, "比对计数应为 1");
check(v2.readonly.denied === 1, "被拒权限计数应为 1");
check(v2.readonly.modeLocks.length === 1 && v2.readonly.modeLocks[0].supported === false, "模式锁应记为没锁上");
check(v2.readonly.violations.length === 1, "应有 1 条只读违规");
check(v2.readonly.skipped && v2.readonly.skipped.length === 1, "大文件跳过应被记住");
check(v2.mustfix.parsed === 1, "mustFix 解析计数应为 1");
check(v2.mustfix.generated.length === 2, "应记住 2 个补的编号");
check(v2.mustfix.gates.length === 1 && v2.mustfix.gates[0].ok === false, "门禁应记为拦下");
check(v2.mustfix.gates[0].open.length === 1, "应记住未闭环的 id");
check(v2.failures.length === 3, "应有 3 条失败记录，实际 " + v2.failures.length);
check(v2.failures.some(function (f) { return f.unknown === true; }), "未归类的失败要带 unknown 标记");
check(v2.outbox.counts.enqueued === 1 && v2.outbox.counts.sync_unknown === 1, "outbox 计数不对");
check(v2.outbox.ops["op_1"].state === "sync_unknown", "op 状态应为 sync_unknown");

// 3. 中文说明
check(api.typeLabel("readonly.violation") === "只读阶段有改动", "只读违规的中文说明不对");
check(api.typeLabel("outbox.sync_unknown") === "同步状态不明", "同步状态不明的中文说明不对");
check(api.typeLabel("no.such.type") === "", "未知类型应返回空串");

// 4. 旧行为没被弄坏
const a = api.analyze(p2.events);
check(a.count === 18 && a.monotonic === true, "analyze 行为被弄坏了");
check(api.isErrorEvent(p2.events[8]) === true, "只读违规应算错误事件");
check(api.isErrorEvent(p2.events[4]) === false, "拍快照不该算错误事件");

if (problems.length) {
  console.log("RUNVIEW FAIL");
  for (const p of problems) { console.log(" - " + p); }
  process.exit(1);
}
console.log("RUNVIEW OK: 真实运行数据重建正确（含只读快照成对）；合成 M4 事件断言全过；旧行为未变");
