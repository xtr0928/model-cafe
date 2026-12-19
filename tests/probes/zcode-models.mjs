import { spawn } from "node:child_process";
import { randomUUID } from "node:crypto";

const cwd = process.env.PROBE_CWD || process.cwd();
const MODE = { mode: "build", planEnabled: false };
const child = spawn("zcode", ["app-server", "--stdio"], { stdio: ["pipe", "pipe", "pipe"], cwd });
let buf = "", err = "";
const pending = new Map();
let exited = null;
function send(o) { try { child.stdin.write(JSON.stringify(o) + "\n"); } catch {} }
function waitFor(id, ms) {
  return new Promise((res) => {
    const t = setTimeout(() => { pending.delete(String(id)); res({ __timeout: true }); }, ms);
    pending.set(String(id), (m) => { clearTimeout(t); res(m); });
  });
}
child.stdout.setEncoding("utf8");
child.stdout.on("data", (d) => {
  buf += d;
  let i;
  while ((i = buf.indexOf("\n")) >= 0) {
    const line = buf.slice(0, i).trim();
    buf = buf.slice(i + 1);
    if (!line) continue;
    let msg = null;
    try { msg = JSON.parse(line); } catch { continue; }
    if (msg.id !== undefined && msg.method === undefined) {
      const w = pending.get(String(msg.id));
      if (w) { pending.delete(String(msg.id)); w(msg); }
    } else if (msg.id !== undefined && msg.method !== undefined) {
      if (msg.method === "session/requestRuntimePreferences") {
        send({ id: msg.id, result: { additionalDirectories: [], nativeSearchEnhancementsEnabled: false, toolSearchMode: "off", memoryEnabled: false, askUserQuestionAutoResolutionEnabled: false } });
      } else {
        send({ id: msg.id, error: { code: -32601, message: "not handled" } });
      }
    }
  }
});
child.stderr.setEncoding("utf8");
child.stderr.on("data", (d) => { err += d; });
child.on("exit", (c, s) => { exited = { c, s }; for (const [, w] of pending) w(null); pending.clear(); });

let sid = null;
for (const cid of ["model-cafe", "antumi"]) {
  send({ id: "create", method: "v4/command", params: { commandId: randomUUID(), clientId: cid, sessionId: null, type: "createSession", payload: { workspaceId: cwd, config: MODE, mcpServers: [] }, issuedAt: Date.now() } });
  const ack = await waitFor("create", 40000);
  const s = ack?.result?.result?.sessionId;
  if (s) { sid = s; break; }
  if (!ack || ack.__timeout) break;
}

let model = null, settingsKeys = null;
if (sid) {
  send({ id: "resume", method: "session/resume", params: { sessionId: sid, workspace: { workspaceKey: cwd, workspacePath: cwd }, mcpServers: [] } });
  const r = await waitFor("resume", 25000);
  const st = r?.result?.settings;
  if (st) {
    settingsKeys = Object.keys(st);
    const m = st.model;
    if (m) {
      model = {
        current: m.current ?? null,
        available: Array.isArray(m.available) ? m.available.map((x) => ({
          ref: x.ref ?? null,
          label: x.label ?? null,
          providerLabel: x.providerLabel ?? null,
          contextWindow: x.contextWindow ?? null,
        })) : (m.available ? Object.keys(m.available) : null),
      };
    }
  }
}
console.log(JSON.stringify({ sid: !!sid, settingsKeys, model, exited, errTail: err.slice(-400) }, null, 2));
try { child.kill("SIGKILL"); } catch {}
process.exit(0);
