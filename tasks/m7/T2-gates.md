# T2 四道闸：判定与探针

## 前置

T1 已验收。开工前先跑这四条并把输出贴进报告：

    python3 tests/test_m7_profiles.py
    python3 tests/test_m3_preflight.py
    python3 tests/test_events.py
    python3 tests/probes/preflight_tier_spotcheck.py

## 必读

1. reference/notes/M7-架构契约与分工.md 全文（重点第 1、4、7 节）
2. platform/providers/profiles.py（T1 的实现：GATES、missing_gates、load_provider_profile、provider_identity）
3. platform/host/acp.py 的 AcpSession（握手、prompt、帧日志、权限应答）
4. platform/host/dialects/kimi.py
5. platform/runner/runner.py 的 _run_stage_attempt（看一轮是怎么跑完、产物怎么登记 sha256 的）
6. platform/core/events.py 的 append 与 redact

## 允许改动的文件

- platform/providers/gates.py（新建）
- platform/providers/probe.py（新建）
- platform/profiles/providers/<harness>/<provider>.json（**只能由探针产出**，见下）
- tests/test_m7_gates.py（新建）
- tests/probes/logs/m7/（探针证据）

## 要做什么

### 1. platform/providers/gates.py —— 只判定，不起进程

    GATE_NAMES = ("tool_calls", "streaming", "context_params", "min_e2e")

    def judge(evidence: dict) -> dict
    def apply_to_profile(profile: dict, verdict: dict, *, verified_by: str, now: str) -> dict

- `judge(evidence)：evidence 是探针产出的证据表，形状见下。返回

      {"passed": bool, "gates": {name: {"ok": bool, "reason": str}}, "missing": [name, ...]}

  四个 gate 的判定口径（**不许用"模型回答 ok"代替**，硬约束 30 + 契约第 4 节）：

  | 闸 | 过的条件 | 缺的判定 |
  |---|---|---|
  | tool_calls | evidence["tool_calls"]["tool_call_events"] 是非空列表，且每项都有 toolCallId 与 title | 字段缺失、为空、或只是文本里说"我会调用" → 缺 |
  | streaming | evidence["streaming"]["chunks"] > 1 且 evidence["streaming"]["final_text_complete"] is True 且顺序单调（seq 递增） | 只有一整块、或顺序乱、或 final_text_complete 不是真值 → 缺 |
  | context_params | evidence["context_params"]["accepted"] is True 且 evidence["context_params"]["config_options"] 非空且 evidence["context_params"]["model_listed"] is True | 握手没拿到 configOptions、或模型不在清单里 → 缺 |
  | min_e2e | evidence["min_e2e"]["status"] == "succeeded" 且 evidence["min_e2e"]["artifact_sha256"] 是 64 位十六进制且 evidence["min_e2e"]["artifact_bytes"] > 0 | 没跑完、没产物、sha256 长度不对 → 缺 |

  **保守原则**：任何一项的证据字段缺失、类型不对、或是"未跑"（`None／`"unknown"／`"skipped"），
  一律判缺。`passed 只有四项全过才为真。`missing 按 GATE_NAMES 顺序列出缺项。
  判定不抛异常：evidence 不是 dict 时返回四项全缺。

- `apply_to_profile(profile, verdict, *, verified_by, now)：返回**新的** dict（不许原地改传入对象），
  写入 `verified（四道闸名 → bool）、`verified_at=now、`verified_by=verified_by，
  并保留原有其余字段。**不许写任何密钥值**；档案里只允许出现环境变量名。

### 2. platform/providers/probe.py —— 实跑，收集证据

    def probe(harness, provider, *, profiles_dir, data_dir, out_dir, timeout_s=600) -> dict

实跑四道闸，把证据写到 `out_dir/<harness>-<provider>-probe.json，并把结论落事件
`provider.gate.checked（payload：harness、provider、model、gates、missing、passed、evidence_path）。

- tool_calls：起会话，发一条**只读**提示词（要求它读 `data_dir 下一个准备好的小文件），
  从帧里数 `sessionUpdate == "tool_call" 的事件。
- streaming：同一轮里数 `session/update 的分片条数，核对最终文本完整、seq 单调。
- context_params：从握手结果里取 configOptions 与模型清单。
- min_e2e：跑一个只读阶段并提交一个产物，登记 sha256 与字节数。
- 四道闸可以在一轮里一起采（省额度），但**判定必须分开算**，不许互相顶替。
- 任何一道没跑成，evidence 里那一项写 `{"status": "unknown", "reason": ...}，不许编数字（硬约束 29）。
- **探针默认不写 platform/profiles/providers/**：只有显式传 `write_profile=True 且四项全过时，
  才把 `apply_to_profile 的结果写进 `profiles_dir/providers/<harness>/<provider>.json。
  缺任何一项就不写档案，只留证据与事件。

### 3. tests/test_m7_gates.py

用 unittest，零依赖，夹具全部手写证据表。至少覆盖：

- 四项证据齐全 → passed 为真、missing 为空。
- 缺工具调用（tool_call_events 为空列表）→ missing 里有 tool_calls，passed 为假。
- 缺流式（chunks == 1）→ missing 里有 streaming。
- 流式顺序乱（seq 不是递增）→ 缺。
- final_text_complete 是字符串 "true" → 仍缺。
- 缺端到端（没有 artifact_sha256）→ 缺。
- artifact_sha256 只有 63 位 → 缺。
- evidence 里有字段写 "unknown" 或 "skipped" → 缺。
- evidence 不是 dict → 四项全缺，不抛异常。
- 旧键名的 verified（tool_call/stream/context/e2e）经 T1 的 missing_gates 与 gates.judge 口径一致
  （两边对同一份证据得出同样的缺项集合）。
- `apply_to_profile 不改传入对象（传入前后深比较相等），且返回值里有 verified／verified_at／verified_by。
- `apply_to_profile 的结果里没有密钥样式的串（用正则 sk-[A-Za-z0-9_-]{8,} 扫）。

## 主会话追加的硬约束（2026-12-11，派发前补）

1. **本轮一律不许往 `platform/profiles/providers/` 写任何文件**——探针实跑时**不许**传 `write_profile=True`。
   理由：本机 `examples/platform.toml` 四个角色的 provider 都是 `moonshot`，一旦出现 `providers/kimi/moonshot.json`，
   `preflight.load_profile` 就会改走 provider 档案；档案若不完整，M3–M6 的真实运行会全部被体检拦下。
   档案落盘由主会话另行安排（写完要重跑 `test_m3_preflight`／`test_m4_preflight`／`preflight_tier_spotcheck.py`
   与一次真实运行才能收）。你只负责把 `apply_to_profile` 这个**纯函数**写对并测到。
2. 探针实跑必须用**临时 data_dir**，**不许**碰 `tests/probes/logs/m3/` 与 `tests/probes/logs/m4/` 下的任何东西。
3. **不许跑任何 *_selfcheck.py**（m2／m3／m4／m5／m6／m7 都不许）。
4. 探针实跑会真的起 Kimi 会话：一次只起一个会话，不要并发；跑不动就如实写「未跑」，不许伪造通过。
5. 零依赖（只用 Python 3.13 标准库）；不操作网页；不做 git 提交；密钥值不得出现在代码、文档、日志或报告里；
   只创建或修改「允许改动的文件」一栏列出的文件；小步落盘。

## 报告里要写

- 四条前置命令的输出。
- `python3 tests/test_m7_gates.py` 的输出。
- 探针实跑的结果：跑没跑、跑了哪几道、每道的证据字段实际值（**不许贴密钥值**）。
  本机没有第二个可用 provider 时，探针可以只跑 kimi/moonshot 一家；跑不了就如实写"未跑"，不许伪造通过。
- 有没有往 platform/profiles/providers/ 写文件；写了就贴路径与内容摘要。
