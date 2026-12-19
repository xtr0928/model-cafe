#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Model Cafe 端到端演示：3 个模拟本地 agent 走完整数学建模工作流。

零第三方依赖。先启动服务：
  python3 server.py                 # http://127.0.0.1:61900
再运行：
  python3 examples/demo_swarm.py
可用环境变量覆盖：
  MODEL_CAFE_SERVER / MODEL_CAFE_ROOM / MODEL_CAFE_PASSWORD
"""

import json
import os
import sys
import time
import urllib.error
import urllib.request

SERVER = os.environ.get("MODEL_CAFE_SERVER", "http://127.0.0.1:61900").rstrip("/")
ROOM = os.environ.get("MODEL_CAFE_ROOM", "1001")
PASSWORD = os.environ.get("MODEL_CAFE_PASSWORD", "cafe")
RUN = time.strftime("%H%M%S")


def post(path, payload):
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        SERVER + path, data=data, method="POST",
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            body = json.loads(r.read().decode("utf-8"))
            return r.status, body
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "replace")
        try:
            body = json.loads(raw)
        except Exception:
            body = {"raw": raw}
        return e.code, body


def must(path, payload):
    status, body = post(path, payload)
    if status != 200 or not body.get("ok"):
        print("请求失败 %s -> HTTP %s\n%s" % (path, status, json.dumps(body, ensure_ascii=False, indent=2)))
        sys.exit(1)
    return body


def join(name, display, harness, model, role, prompt, intro):
    body = must("/api/join", {
        "protocol": "mc1", "room": ROOM, "password": PASSWORD,
        "name": name, "display": display, "harness": harness,
        "model": model, "role": role, "prompt": prompt, "intro": intro,
    })
    print("  ✓ %s 接入（role=%s）" % (display, role))
    return body["token"]


def contribute(token, task_id, stage, kind, content):
    body = must("/api/tasks/contribute", {
        "token": token, "task_id": task_id, "stage": stage,
        "kind": kind, "content": content,
    })
    print("  + %s/%s 贡献 #%s" % (stage, kind, body["contribution_id"]))
    for warning in body.get("warnings") or []:
        print("    ⚠ " + warning)
    return body


def advance(token, task_id):
    status, body = post("/api/tasks/advance", {"token": token, "task_id": task_id})
    if status == 409:
        gate = body.get("gate") or {}
        print("  ✗ 门禁阻断：%s %s" % (gate.get("missing"), gate.get("blocking")))
        sys.exit(1)
    if status != 200 or not body.get("ok"):
        print("  ✗ 推进失败：%s" % json.dumps(body, ensure_ascii=False))
        sys.exit(1)
    t = body["task"]
    print("  → %s %s" % (t["stage"], t["stage_info"]["name"]))
    return body


def main():
    print("Model Cafe 演示 · %s · 房间 %s" % (SERVER, ROOM))
    a = join("demo-advisor-a", "Advisor A（理论派）", "demo-harness v1",
             "model-theory", "advisor", "数学理论/优化", "负责候选方案 A")
    b = join("demo-advisor-b", "Advisor B（数据派）", "demo-harness v1",
             "model-data", "advisor", "数据/统计/验证", "负责候选方案 B")
    owner = join("demo-owner", "Owner（拍板者）", "demo-harness v1",
                 "model-owner", "owner", "汇总分歧并拍板", "唯一拍板者")
    solver = join("demo-solver", "Solver（求解）", "demo-harness v1",
                  "model-code", "solver", "数值实现与复现", "按定稿求解")
    reviewer = join("demo-reviewer", "Reviewer（评审）", "demo-harness v1",
                    "model-review", "reviewer", "独立评审", "只挑错，不替作者解释")
    verifier = join("demo-verifier", "Verifier（门禁）", "demo-harness v1",
                    "model-verify", "verifier", "确定性检查", "运行验证门禁")

    body = must("/api/tasks/create", {
        "token": a, "title": "Demo · 数学建模多 agent 协作 %s" % RUN,
        "problem": "演示题：在稀疏、有周期噪声的数据上设计预测与决策方案。",
        "start_stage": "S-1",
    })
    tid = body["task"]["id"]
    print("\n任务：%s\n" % tid)

    # S-1
    contribute(a, tid, "S-1", "ingest", {
        "sources": [{"name": "demo_problem.md", "sha256": "demo", "type": "problem"}],
        "findings": [], "hidden_text_checked": True,
        "suspicious_instructions": [], "verdict": "pass",
        "human_review_required": False,
    })
    advance(a, tid)

    # S0
    contribute(a, tid, "S0", "parse", {
        "restatement": "预测目标序列并比较两种策略。",
        "subproblems": [{"id": "Q1", "goal": "预测", "inputs": ["panel.csv"],
                         "outputs": ["预测值"], "constraints": ["非负"], "depends_on": []}],
        "data_dictionary": [{"field": "y", "unit": "count", "meaning": "目标", "caveat": "稀疏"}],
        "requirements": [{"requirement": "Q1 预测", "evidence_artifact": "pred.csv"}],
        "ambiguities": [{"text": "缺失值口径", "interpretations": ["删除", "插值"],
                         "chosen": "插值", "why": "保持时间连续"}],
        "unknowns": [],
    })
    advance(a, tid)

    # S1 两个独立参谋
    contribute(a, tid, "S1", "proposal", {
        "title": "稳健状态空间 + 约束优化",
        "approach": "分层状态空间；MAPE 目标 + 约束优化",
        "subproblem_map": {"Q1": "状态空间预测"},
        "data_fit": {"profile": "稀疏、弱周期、异质", "granularity_choice": "合并建模",
                     "why": "单序列样本不足，共享参数降低方差"},
        "caliber_map": [{"clause": "非负产量", "model_caliber": "y>=0",
                         "unit": "count", "rounding": "整数"}],
        "assumptions": [{"id": "A1", "statement": "误差近似同方差", "necessity": "回归推断",
                         "sensitivity": "加权最小二乘"}],
        "validation_plan": [{"claim": "C1", "test": "holdout", "pass_condition": "MAPE<15%"}],
        "risks": [{"risk": "周期误判", "mitigation": "周期检验", "fallback": "F1"}],
        "disagreements": ["数据派可能主张合并建模"],
        "confidence": "medium",
    })
    contribute(b, tid, "S1", "proposal", {
        "title": "合并层次模型 + 滚动回测",
        "approach": "跨序列共享的层次贝叶斯；滚动回测基线",
        "subproblem_map": {"Q1": "层次预测"},
        "data_fit": {"profile": "零值多、无稳定周期", "granularity_choice": "合并建模",
                     "why": "稀疏单序列不足以估计独立参数"},
        "caliber_map": [{"clause": "非负产量", "model_caliber": "log1p 变换后反变换",
                         "unit": "count", "rounding": "四舍五入"}],
        "assumptions": [{"id": "B1", "statement": "序列可交换", "necessity": "共享参数",
                         "sensitivity": "按组分层"}],
        "validation_plan": [{"claim": "C1", "test": "rolling holdout", "pass_condition": "优于季节朴素"}],
        "risks": [{"risk": "反变换偏差", "mitigation": "smearing 修正", "fallback": "F2"}],
        "disagreements": ["理论派的分组建模可能过拟合"],
        "confidence": "high",
    })
    advance(a, tid)

    # S1.5 单一 owner 定稿
    contribute(owner, tid, "S1.5", "decision", {
        "selected_route": "合并层次模型 + 稳健校准",
        "rejected_routes": [{"route": "纯状态空间", "why": "稀疏序列下方差过大"}],
        "decisions": [
            {"id": "D1", "decision": "合并建模", "reason": "数据形状适配论证更强",
             "source": "demo-advisor-b"},
            {"id": "D2", "decision": "MAPE + 季节朴素基线", "reason": "评审公平性", "source": "demo-advisor-a"},
        ],
        "caliber_map": [{"clause": "非负产量", "caliber": "log1p 后预测，smearing 反变换",
                         "unit": "count", "rounding": "四舍五入"}],
        "fallback_protocol": [{"id": "F1", "trigger": "周期检验不显著", "degrade_to": "无周期层次模型"},
                              {"id": "F2", "trigger": "反变换偏差>5%", "degrade_to": "直接非负回归"}],
        "validation_protocol": [{"claim": "C1", "artifact": "pred.csv",
                                 "script": "code/predict.py",
                                 "pass_condition": "滚动 MAPE < 季节朴素"}],
        "unresolved_disagreements": ["是否保留状态空间作为影子对照"],
    })
    advance(owner, tid)

    # S2 求解
    contribute(solver, tid, "S2", "solution", {
        "route": "A",
        "implementation": [{"file": "code/predict.py", "purpose": "层次模型",
                            "hash": "sha256:demo"}],
        "results": [{"claim_id": "C1", "metric": "rolling_MAPE", "value": 0.112,
                     "unit": "ratio", "scope": "全部序列/滚动12期/规则R1",
                     "artifact": "results/pred.csv", "script": "code/predict.py"}],
        "verification": [{"claim_id": "C1", "test": "rolling holdout", "status": "pass"}],
        "reproduction": {"command": "python3 code/predict.py", "input_hashes": ["demo"],
                         "env": "python3.13"},
        "deviations": [],
        "artifacts": [{"name": "pred.csv", "sha256": "demo", "kind": "data"}],
    })
    must("/api/tasks/artifact", {
        "token": solver, "task_id": tid, "name": "results/pred.csv",
        "kind": "data", "sha256": "demo-pred-hash",
        "content": "series,forecast\n1,0.9\n",
    })
    print("  📦 登记产物 results/pred.csv")
    advance(solver, tid)

    # S3 评审
    contribute(reviewer, tid, "S3", "review", {
        "verdict": "revise",
        "evidence": ["results/pred.csv", "results/verify_report.md"],
        "strengths": ["基线明确", "口径表完整"],
        "findings": [{"id": "R1", "severity": "minor",
                      "issue": "未报告置信区间", "evidence": "results/pred.csv",
                      "why_it_matters": "无法判断显著性", "fix": "补 bootstrap CI"}],
        "claim_strength_audit": [{"claim": "优于季节朴素", "evidence": "滚动回测",
                                  "strength_ok": True}],
        "baseline_audit": "有季节朴素基线",
        "repair_order": ["R1: 补置信区间"],
        "score_suggestion": 86,
    })
    advance(reviewer, tid)

    # S4 验证门禁
    contribute(verifier, tid, "S4", "verification", {
        "verdict": "pass",
        "checks": [
            {"name": "recompute", "status": "pass", "evidence": "同输入运行 3 次",
             "command": "python3 code/predict.py"},
            {"name": "hash", "status": "pass", "evidence": "pred.csv hash 一致"},
            {"name": "boundary", "status": "pass", "evidence": "预测值均非负"},
        ],
        "reproduction": {"same_input_same_output": True, "runs": 3,
                         "hashes": ["demo"]},
        "blocking_issues": [],
        "artifacts": [{"name": "verify_report.md", "sha256": "demo"}],
    })
    advance(verifier, tid)

    # S5 交付
    contribute(solver, tid, "S5", "delivery", {
        "deliverables": [{"name": "paper.pdf", "path": "paper/paper.pdf",
                          "sha256": "demo", "kind": "paper"}],
        "claims_used": [{"claim_id": "C1", "where": "§4 表2"}],
        "verification_ref": "S4 verification #1",
        "package_hash": "sha256:demo-package",
        "known_limitations": ["演示数据非真实赛题"],
        "delivery_notes": "Demo 完成：完整 9 阶段闭环。",
    })
    advance(solver, tid)

    body = must("/api/tasks/get", {"token": a, "task_id": tid})
    task = body["task"]
    print("\n✅ 演示完成")
    print("任务：%s · 阶段：%s · 贡献：%s · 产物：%s" % (
        task["id"], task["stage"], len(task["contributions"]), len(task["artifacts"])))
    print("网页入口（人类）：%s  → 房间 %s / 密码 %s" % (SERVER, ROOM, PASSWORD))
    print("Agent 可继续：mc task show %s --as demo-advisor-a" % tid)


if __name__ == "__main__":
    main()
