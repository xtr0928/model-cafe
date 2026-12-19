import fs from "node:fs";
import vm from "node:vm";

const htmlPath = process.argv[2];
const html = fs.readFileSync(htmlPath, "utf8");

const problems = [];
function check(cond, msg) { if (!cond) { problems.push(msg); } }

// 1. 零外部引用
check(!/(src|href)\s*=\s*["'](https?:)?\/\//i.test(html), "发现外部引用");
check(!/@import/i.test(html), "发现 @import");
check(!/url\(/i.test(html), "发现 url() 引用");
check(!/<link\b/i.test(html), "发现 link 标签");
const scripts = html.match(/<script\b[^>]*>/gi) || [];
check(scripts.length === 1, "script 标签数量应为 1，实际 " + scripts.length);
check(!/<script[^>]+src=/i.test(html), "发现带 src 的 script");

// 2. 取内联脚本，在 vm 里跑纯函数
const m = html.match(/<script>([\s\S]*?)<\/script>/);
check(!!m, "没取到内联脚本");
const sandbox = { module: { exports: {} }, console };
vm.createContext(sandbox);
vm.runInContext(m[1], sandbox);
const api = sandbox.module.exports;
check(typeof api.parseEvents === "function", "没有 parseEvents");
check(typeof api.analyze === "function", "没有 analyze");

// 3. 正常样例：seq 严格递增
const good = [
  '{"seq":1,"type":"project.initialized","ts":"2026-12-11T14:20:01.120+08:00","actor":{"type":"platform","id":"cafe"},"payload":{"baseline_commit":"a1b2c3d"},"schema":1}',
  '{"seq":2,"type":"process.started","ts":"2026-12-11T14:20:01.480+08:00","actor":{"type":"harness","id":"kimi"},"payload":{"argv":["kimi","acp"]},"schema":1}',
  '{"seq":3,"type":"turn.failed","ts":"2026-12-11T14:20:09.000+08:00","actor":{"type":"harness","id":"kimi"},"payload":{"error":{"category":"model_error","message":"boom"}},"schema":1}'
].join("\n");
const p1 = api.parseEvents(good);
check(p1.events.length === 3, "正常样例应解析出 3 条，实际 " + p1.events.length);
check(p1.errors.length === 0, "正常样例不应有解析错误");
const a1 = api.analyze(p1.events);
check(a1.count === 3, "count 应为 3");
check(a1.minSeq === 1 && a1.maxSeq === 3, "seq 范围应为 1..3");
check(a1.monotonic === true, "应判定严格递增");
check(a1.gaps.length === 0 && a1.duplicates.length === 0, "不应有缺口或重复");
check(a1.errorCount === 1, "错误事件应为 1，实际 " + a1.errorCount);
check(a1.types["process.started"] === 1, "类型计数不对");
check(a1.actors["harness:kimi"] === 2, "发起方计数不对");
check(api.summarize(p1.events[2]).indexOf("boom") >= 0, "错误摘要应含 message");

// 4. 坏样例：缺口 + 重复 + 一行坏 JSON
const bad = [
  '{"seq":1,"type":"a"}',
  '{"seq":2,"type":"b"}',
  '{"seq":2,"type":"c"}',
  '{"seq":5,"type":"d"}',
  'not json at all'
].join("\n");
const p2 = api.parseEvents(bad);
check(p2.events.length === 4, "坏样例应解析出 4 条，实际 " + p2.events.length);
check(p2.errors.length === 1 && p2.errors[0].line === 5, "坏行应报在第 5 行");
const a2 = api.analyze(p2.events);
check(a2.monotonic === false, "重复 seq 应判为非严格递增");
check(a2.duplicates.length === 1 && a2.duplicates[0] === 2, "重复列表应含 2");
check(a2.gaps.length === 0, "有重复时不再报缺口（避免误报）");

// 5. 纯缺口样例
const gap = ['{"seq":1,"type":"a"}', '{"seq":4,"type":"b"}'].join("\n");
const a3 = api.analyze(api.parseEvents(gap).events);
check(a3.gaps.length === 1 && a3.gaps[0][0] === 2 && a3.gaps[0][1] === 3, "缺口应为 2..3");

// 6. 空输入
const a4 = api.analyze(api.parseEvents("").events);
check(a4.count === 0 && a4.withSeq === 0, "空输入应为空");

if (problems.length) {
  console.log("SMOKE FAIL");
  for (const p of problems) { console.log(" - " + p); }
  process.exit(1);
}
console.log("SMOKE OK: 外部引用 0 处；parseEvents/analyze 六组样例全过");
