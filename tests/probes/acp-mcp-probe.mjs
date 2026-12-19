import { spawn } from "node:child_process";
import { readFileSync } from "node:fs";

// 用法: node acp-mcp-probe.mjs <cmd> [args...]
// 环境: PROBE_CWD, MCP_SERVER, MCP_LOG_DIR, TURNS(JSON 数组), INIT_TIMEOUT, SESSION_TIMEOUT, PROMPT_TIMEOUT
const argv = process.argv.slice(2);
const cmd = argv[0];
const args = argv.slice(1);
const cwd = process.env.PROBE_CWD || process.cwd();
const initTimeout = Number(process.env.INIT_TIMEOUT || 30000);
const sessionTimeout = Number(process.env.SESSION_TIMEOUT || 30000);
const promptTimeout = Number(process.env.PROMPT_TIMEOUT || 120000);
const mcpServer = process.env.MCP_SERVER || "";
const mcpLogDir = process.env.MCP_LOG_DIR || "";
const turns = JSON.parse(process.env.TURNS || "[]");

const child = spawn(cmd, args, { stdio: ["pipe", "pipe", "pipe"], cwd });
let buf = "";
let err = "";
const waiters = new Map();
const updates = [];
const serverRequests = [];
const toolCalls = [];
let agentText = "";
let exited = null;
let nextId = 1;

function send(obj) {
  try { child.stdin.write(JSON.stringify(obj) + "\n"); } catch (e) { err += "\n[write error] " + e.message; }
}
function waitFor(id, ms) {
  return new Promise((resolve) => {
    const t = setTimeout(() => { waiters.delete(id); resolve({ __timeout: true }); }, ms);
    waiters.set(id, (m) => { clearTimeout(t); resolve(m); });
  });
}

function onUpdate(params) {
  const u = params?.update || {};
  const kind = u.sessionUpdate;
  if (kind === "tool_call") {
    toolCalls.push({ turn: currentTurn, id: u.toolCallId, name: u.name ?? null, kind: u.kind ?? null, status: u.status ?? "pending", rawInput: u.rawInput ?? null });
  } else if (kind === "tool_call_update") {
    const hit = toolCalls.find((t) => t.id === u.toolCallId);
    if (hit) {
      if (u.status) hit.status = u.status;
      if (u.rawOutput !== undefined) hit.rawOutput = u.rawOutput;
    } else {
      toolCalls.push({ turn: currentTurn, id: u.toolCallId, name: u.name ?? null, status: u.status ?? null, rawOutput: u.rawOutput ?? null });
    }
  } else if (kind === "agent_message_chunk") {
    const c = u.content;
    if (c && typeof c.text === "string") agentText += c.text;
  }
  updates.push({ turn: currentTurn, kind, brief: JSON.stringify(u).slice(0, 240) });
}

function onServerRequest(msg) {
  const m = msg.method;
  const p = msg.params || {};
  serverRequests.push({ method: m, params: JSON.stringify(p).slice(0, 300) });
  if (m === "session/request_permission") {
    const opts = Array.isArray(p.options) ? p.options : [];
    const allow = opts.find((o) => String(o.kind || "").startsWith("allow")) || null;
    if (allow) send({ jsonrpc: "2.0", id: msg.id, result: { outcome: { outcome: "selected", optionId: allow.optionId } } });
    else send({ jsonrpc: "2.0", id: msg.id, result: { outcome: { outcome: "cancelled" } } });
  } else if (m === "fs/read_text_file") {
    try {
      const content = readFileSync(p.path, "utf8");
      send({ jsonrpc: "2.0", id: msg.id, result: { content } });
    } catch (e) {
      send({ jsonrpc: "2.0", id: msg.id, error: { code: -32000, message: "read failed: " + e.message } });
    }
  } else if (m === "fs/write_text_file") {
    send({ jsonrpc: "2.0", id: msg.id, error: { code: -32000, message: "probe denies writes" } });
  } else {
    send({ jsonrpc: "2.0", id: msg.id, error: { code: -32601, message: "probe does not handle " + m } });
  }
}

let currentTurn = 0;
child.stdout.setEncoding("utf8");
child.stdout.on("data", (d) => {
  buf += d;
  let idx;
  while ((idx = buf.indexOf("\n")) >= 0) {
    const line = buf.slice(0, idx).trim();
    buf = buf.slice(idx + 1);
    if (!line) continue;
    let msg = null;
    try { msg = JSON.parse(line); } catch { continue; }
    if (msg.id !== undefined && msg.method === undefined) {
      const w = waiters.get(String(msg.id));
      if (w) { waiters.delete(String(msg.id)); w(msg); }
    } else if (msg.id !== undefined && msg.method !== undefined) {
      onServerRequest(msg);
    } else if (msg.method === "session/update") {
      onUpdate(msg.params);
    }
  }
});
child.stderr.setEncoding("utf8");
child.stderr.on("data", (d) => { err += d; });
child.on("exit", (code, sig) => {
  exited = { code, sig };
  for (const [, w] of waiters) w(null);
  waiters.clear();
});

const mcpServers = mcpServer
  ? [{ name: "cafe-submit", command: "python3", args: [mcpServer], env: mcpLogDir ? [{ name: "CAFE_MCP_LOG_DIR", value: mcpLogDir }] : [] }]
  : [];

const out = { cmd, args, cwd, mcpServers, initialize: null, sessionNew: null, turns: [], serverRequests, toolCalls, agentTextTail: "" };

const initId = nextId++;
send({ jsonrpc: "2.0", id: initId, method: "initialize", params: {
  protocolVersion: 1,
  clientCapabilities: { fs: { readTextFile: true, writeTextFile: false }, terminal: false },
  clientInfo: { name: "cafe-mcp-probe", version: "0.0.1" },
} });
out.initialize = await waitFor(String(initId), initTimeout);

let sessionId = null;
if (out.initialize && !out.initialize.__timeout && !out.initialize.error) {
  const sid = nextId++;
  send({ jsonrpc: "2.0", id: sid, method: "session/new", params: { cwd, mcpServers } });
  out.sessionNew = await waitFor(String(sid), sessionTimeout);
  sessionId = out.sessionNew?.result?.sessionId ?? null;
}

if (sessionId) {
  for (let i = 0; i < turns.length; i++) {
    currentTurn = i + 1;
    const pid = nextId++;
    send({ jsonrpc: "2.0", id: pid, method: "session/prompt", params: {
      sessionId,
      prompt: [{ type: "text", text: turns[i] }],
    } });
    const res = await waitFor(String(pid), promptTimeout);
    out.turns.push({
      turn: currentTurn,
      timeout: !!res.__timeout,
      stopReason: res?.result?.stopReason ?? null,
      error: res?.error?.message ?? null,
    });
  }
}

out.agentTextTail = agentText.slice(-1200);
out.updateKinds = updates.reduce((m, u) => { m[u.kind] = (m[u.kind] || 0) + 1; return m; }, {});
out.exited = exited;
out.stderrTail = err.slice(-1500);
try { child.kill("SIGKILL"); } catch {}
console.log(JSON.stringify(out, null, 2));
process.exit(0);
