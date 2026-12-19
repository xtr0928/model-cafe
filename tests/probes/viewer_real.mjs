import fs from "node:fs";
import vm from "node:vm";

const html = fs.readFileSync("platform/web/event-viewer.html", "utf8");
const m = html.match(/<script>([\s\S]*?)<\/script>/);
const sandbox = { module: { exports: {} }, console };
vm.createContext(sandbox);
vm.runInContext(m[1], sandbox);
const api = sandbox.module.exports;

const text = fs.readFileSync(process.argv[2], 'utf8');
const parsed = api.parseEvents(text);
const a = api.analyze(parsed.events);
const summary = {
  count: a.count,
  minSeq: a.minSeq,
  maxSeq: a.maxSeq,
  monotonic: a.monotonic,
  gaps: a.gaps.length,
  duplicates: a.duplicates.length,
  errorCount: a.errorCount,
  typeCount: Object.keys(a.types).length,
  parseErrors: parsed.errors.length,
  firstTs: a.firstTs,
  lastTs: a.lastTs,
};
console.log(JSON.stringify(summary, null, 2));
console.log('types:', Object.keys(a.types).sort().join(', '));
console.log('actors:', Object.keys(a.actors).sort().join(', '));

const problems = [];
if (parsed.errors.length) { problems.push('解析失败 ' + parsed.errors.length + ' 行'); }
if (!a.monotonic) { problems.push('seq 非严格递增'); }
if (a.gaps.length) { problems.push('seq 有缺口'); }
if (a.duplicates.length) { problems.push('seq 有重复'); }
if (a.count === 0) { problems.push('没有事件'); }
if (problems.length) {
  console.log("REAL FAIL: " + problems.join("; "));
  process.exit(1);
}
console.log("REAL OK: 查看器能吃下真实 events.jsonl，seq 连续无缺口无重复");
