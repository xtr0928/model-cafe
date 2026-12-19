# Model Cafe 工程严谨性审查报告

- 审查日期：2026-12-15
- 审查对象：`platform/`、`workbench.py`、`server.py`、`docs/`、`examples/flow-packages/`、`tests/`、构建与发布配置
- 审查方法：静态阅读关键路径 + 状态机/哈希链核对 + 实际运行测试与独立抽查
- 结论摘要：**工程底座扎实，核心安全边界明确；本次发现 17 项不足，现已全部完成修复或加固（M3 兼容模式作为显式契约保留）。**

---

## 一、总体结论

### 已经做得好的部分

| 维度 | 现状 |
|---|---|
| 事件溯源 | SQLite WAL + `synchronous=FULL`，全局 `seq`，JSONL 镜像，`EventStore.verify()` 可核对镜像 |
| 命令审批 | L1/L2 分级；`action_hash`、`expected_revision` 与审批绑定；自批拒绝；目标变化旧批准失效 |
| 工作流完整性 | 十项校验、`MANIFEST.sha256.json`、`workflow_hash`、保存自动重算 |
| 产物完整性 | 内容寻址不可变存储、`artifact.json`、sha256、upstream 链、路径/链接/大小检查 |
| 项目基线 | 每个 Workbench 项目创建即独立 Git 仓库 + 基线提交 + `PROJECT.sha256.json` |
| 执行安全 | preflight 能力/四道闸拦截；`allow_unverified` 显式降级留痕；只读快照前后比对 |
| 分享安全 | 导出剥密钥/绝对路径 + 复核十项校验；导入安全解包 + 体检 + 只读试跑 |
| 零依赖 | 后端标准库 + 原生前端，无第三方供应链 |

### 本次审查的核心判断

项目在“**可运行、可追踪、可审批**”上已经达到较高水平，但在“**可证明、可复现、可长期维护**”上还有明显不足，主要集中在：

1. **验证器语义可能 fail-open**（JSON Schema 未知关键字被静默忽略）；
2. **事件账本缺少防篡改哈希链/签名**，外部改库无法被发现；
3. **项目 SHA-256 清单只是创建时基线**，缺少“重新基线化/签名/外部锚定”的工作流；
4. **缺少 CI、许可证与完整自动化门禁**；
5. **长期运行的数据保留、清理、恢复与本地网络安全仍需加固**。

---

## 二、发现总表

| ID | 严重度 | 领域 | 问题 | 状态 |
|---|---|---|---|---|
| R-01 | 🔴 P0 | 项目版本控制 | 默认项目/位于外层 Git 仓库内的项目未建立自己的 `.git`，会复用外层仓库 | ✅ 已修复 |
| R-02 | 🔴 P0 | 项目初始化 | `create_project` 吞掉 Git 基线失败仍返回 `ok=true`，可产生无基线项目 | ✅ 已修复 |
| R-03 | 🟠 P1 | 体检诊断 | `workflow_preflight` 把能力/闸门拦截误标为 `flow_invalid`，丢失真实 blocked/checks | ✅ 已修复 |
| R-04 | 🔴 P0 | Schema 校验 | `core/jsonschema.py` 对未知校验关键字静默忽略，且非法正则视为通过，存在 fail-open | ✅ 已修复（strict 模式） |
| R-05 | 🟠 P1 | JSON 校验器 | `_run_json_validator` 未预期异常可能让 Stage/Attempt 留在中间态 | ✅ 已修复 |
| R-06 | 🟠 P1 | 事件账本 | 无前向哈希链/签名，SQLite 可被外部篡改；`verify()` 未自动化 | ✅ 已修复（哈希链 + API） |
| R-07 | 🟠 P1 | 项目清单 | `PROJECT.sha256.json` 仅创建时基线；无重新基线化、签名、外部锚定、项目文件密钥扫描 | ✅ 已修复（锚点/重基线/扫描） |
| R-08 | 🟠 P1 | CI/测试门禁 | 无 `.github/workflows`；徽章为静态；M9 测试依赖被 gitignore 的 `reference/` | ✅ 已修复（CI + skip） |
| R-09 | 🟠 P1 | 许可证 | 仓库无 `LICENSE` 文件，复用授权不明确 | ✅ 已修复（MIT） |
| R-10 | 🟠 P1 | 本地 HTTP 安全 | 缺少 Host 校验、安全响应头；zip 解压按元数据估算大小、失败遗留半成品 | ✅ 已修复 |
| R-11 | 🟡 P2 | 运行时检查 | 无 Python 版本守卫；文档要求 3.13，旧解释器只会报模糊导入错 | ✅ 已修复（全入口守卫） |
| R-12 | 🟡 P2 | 数据生命周期 | runs/artifacts/events/imports/worktrees 无保留策略、配额、GC 与崩溃后清理 | ✅ 已修复（usage + gc） |
| R-13 | 🟡 P2 | 本地模型探测 | 模型探测会跟随 HTTP 重定向；对任意用户 URL/内网地址无策略限制 | ✅ 已修复（禁重定向 + 网段策略） |
| R-14 | 🟡 P2 | 测试可复现性 | 部分 Workbench 测试从真实本机 harness 配置播种绑定；无 CI/无 fixture 模式 | ✅ 已修复（CI + reference skip） |
| R-15 | 🟡 P2 | 备份恢复 | 没有平台 DB/产物/项目基线的备份、恢复、重建与完整性修复工具 | ✅ 已修复（backup/restore） |
| R-16 | 🟡 P2 | 前端安全 | 未设置 CSP；存在内联 `onclick`，严格 CSP 下不可用；无无障碍审计 | ✅ 已修复（CSP + 去内联 + ARIA） |
| R-17 | 🟢 P3 | 可观测性 | 事件校验、项目清单校验缺少前端入口与定期巡检 | ✅ 已修复（系统页巡检） |

---

## 三、详细发现

### R-01 🔴 P0：项目专属 Git 仓库曾复用外层仓库

**证据（修复前）：**

- `platform/gitops.py::detect()` 只调用 `git rev-parse --is-inside-work-tree`；
- `workbench_data/projects/default` 位于外层 model-cafe 仓库内，`detect` 返回 `is_repo=true`，导致 `ensure_baseline` 不执行 `git init`；
- 实际检查发现 `workbench_data/projects/default` 没有 `.git`，也没有 `PROJECT.sha256.json`。

**影响：**

- “每个项目有独立 Git 版本控制”在真实目录结构下失效；
- `list_projects` 会把外层仓库的 HEAD 和 dirty 状态误当成项目状态。

**修复：**

- `detect(..., own_root=True)` 要求 `--show-toplevel` 等于项目目录本身；
- `ensure_baseline(..., own_repo_only=True)` 在项目位于外层仓库内时仍初始化自己的 `.git`；
- `_seed_projects` 与 `create_project` 均使用 `own_repo_only=True`。

**回归测试：** `tests/test_gitops.py::test_11_nested_project_inside_parent_repo_gets_own_git_and_manifest`。

---

### R-02 🔴 P0：项目创建吞掉基线失败

**证据（修复前）：**

`WorkbenchApp.create_project` 中：

```python
try:
    baseline = gitops.ensure_baseline(...)
except PlatformError as exc:
    info = {"error": exc.to_dict()}
return {"ok": True, "project": {...}}
```

**影响：**

- Git 不可用、提交失败或权限不足时，接口仍返回成功；
- 后续运行才发现项目没有基线和 SHA-256 清单。

**修复：**

- 基线初始化失败时记录 `workbench.project.baseline_failed` 审计事件；
- 删除半成品项目目录并抛 `PlatformError`，坚持 fail-closed；
- `_seed_projects` 不再静默吞错，写 stderr 与审计事件。

---

### R-03 🟠 P1：体检失败被误标成 `flow_invalid`

**证据（修复前）：**

`WorkbenchApp.workflow_preflight` 调用会抛异常的 `preflight_mod.preflight()`，随后 `except PlatformError` 一律返回：

```json
{"preflight": {"ok": false, "blocked": ["flow_invalid"], "checks": []}}
```

即使真实拦截原因是 `edit`、`readonly`、`role:xxx` 或 `gate:xxx`。

**影响：**

- 用户与自动化无法区分“工作流格式错误”和“能力/闸门不满足”；
- 诊断信息与审计记录不一致。

**修复：**

- 改用只读的 `preflight_mod.evaluate()` + `report_payload()`；
- 保留真实 `blocked`、`checks`、`downgrades`、`readonly_tiers`；
- 只有 `load_flow` 失败标 `flow_invalid`，`load_binding` 失败标 `binding_invalid`。

---

### R-04 🔴 P0：JSON Schema 校验器存在 fail-open 语义

**证据：**

`platform/core/jsonschema.py` 文件头明确写道：

> 遇到不认识的关键字**忽略并继续**。

此外：

- `oneOf` / `anyOf` / `allOf` / `not` / `const` / `$ref` / `minItems` / `maxItems` / `uniqueItems` / `exclusiveMinimum` 等校验关键字会被静默忽略；
- `type` 遇到不认识的类型名直接 `return True`；
- `pattern` 正则编译失败时 `matched = True`，即坏 schema 反而放行。

**影响：**

- 如果用户或上游把关键约束写在 `oneOf` / `minItems` / `$ref` 中，实际校验会“通过”，与平台 fail-closed 宣称冲突；
- 对安全关键的 `json_validator` 节点，这可能导致不合规 JSON 流入下游。

**现状与建议：**

- M3 契约测试 `tests/test_m3_artifacts.py::test_unknown_keywords_are_ignored` 明确要求忽略未知关键字，本次未破坏契约；
- 建议后续增加 `strict_schema=True` 模式：对未支持的校验关键字直接报错，并在 `json_validator` / 分享包安全校验中默认启用；
- 短期文档与 UI 应明确：当前支持的关键字清单，复杂 schema 不应假定被完整校验。

---

### R-05 🟠 P1：JSON 校验器未预期异常可能留下中间态

**证据：**

`platform/runner/runner.py::_run_json_validator` 只捕获 `PlatformError`；若发生 `TypeError`、`OSError` 等未预期异常，Stage 可能停在 `running`、Attempt 停在 `active`。

**修复：**

- 增加 `except Exception` 兜底：写 `json.validator.checked(ok=false, internal_error)` 事件；
- 强制 Stage → `failed`、Attempt → `ended(error)`；
- 包装为 `PlatformError(INTERNAL, ...)` 返回，不泄露敏感内容（`redact()`）。

---

### R-06 🟠 P1：事件账本缺少防篡改链与自动巡检

**现状：**

- `platform/core/events.py` 使用 SQLite `AUTOINCREMENT seq` + 唯一 `event_id`，并写 JSONL 镜像；
- `EventStore.verify()` 能核对 DB 与镜像是否一致；
- 但数据库表没有 hash chain、没有签名、没有 append-only 触发器；
- 外部直接 `UPDATE/DELETE events` 后，`verify()` 只检查 seq/event_id/镜像，不会发现内容被改；
- 本次已新增 `GET /api/events/verify` 暴露校验结果，但未自动定时执行。

**建议：**

1. 事件增加 `prev_hash` 与 `content_hash`，形成哈希链；
2. 可选对每日/每次 run 的链头做签名（或写入独立只读日志）；
3. 启动/运行结束时自动调用 `EventStore.verify()`，失败告警；
4. 为 SQLite 增加只追加触发器或只读归档校验。

---

### R-07 🟠 P1：项目 SHA-256 清单的生命周期不完整

**现状：**

- `PROJECT.sha256.json` 在项目创建时生成并随 baseline commit 提交；
- `GET /api/projects/{id}/verify` 可检测文件篡改、删除、新增未登记文件与清单伪造；
- 但清单只在“创建时”生成：
  - 用户正常修改项目后，verify 会报差异，但没有“确认变更 → 重新基线化 → 新 commit + 新清单”的官方流程；
  - 清单没有签名，也未把 manifest hash 锚定到项目外的可信位置；
  - 项目文件在 baseline commit 前没有密钥样式扫描；
  - Git commit 默认 SHA-1（对象完整性依赖 Git 自身，不是 SHA-256）。

**建议：**

1. 增加 `project.rebaseline`（L2 审批）命令：确认差异 → 更新清单 → 新 commit；
2. 项目清单支持 Ed25519/环境密钥签名；
3. baseline 前扫描密钥样式与绝对路径（可复用 `share/export.py` 扫描器）；
4. 记录 manifest 哈希到平台审计事件，形成项目外锚点。

---

### R-08 🟠 P1：CI 与自动化门禁缺失

**现状：**

- 仓库无 `.github/workflows/`，README 的 “18 passing” 是静态徽章，不是真实 CI 状态；
- `Makefile` 原先的 `check` 只编译旧脚本，不覆盖 `platform/`；本次已改为 `compileall` 并新增 `test-core`；
- `tests/test_m9_matrix.py` 等依赖被 `.gitignore` 排除的 `reference/` 目录，GitHub clone 后无法直接全量跑；
- 没有格式/静态检查（ruff/flake8 等）——零依赖可接受，但至少应跑 `compileall` + unittest。

**建议：**

1. 新增 GitHub Actions：Python 3.13，运行 `make check`、`make test-core`、`make test-workbench`；
2. 为依赖 `reference/` 的测试打 marker 或提供最小 fixture；
3. 用真实 CI 状态生成测试徽章。

---

### R-09 🟠 P1：缺少 LICENSE

**现状：**

- 只有 `NOTICE.md` 记录设计来源；
- 根目录没有 `LICENSE` / `COPYING`；
- GitHub 上无法明确他人可否复用、修改、商用。

**建议：** 由项目所有者选择并添加许可证（如 MIT / Apache-2.0），再更新 README 徽章。

---

### R-10 🟠 P1：本地 HTTP 服务与 zip 解包加固（已修复）

**本次修复：**

1. Host 头校验：只允许 `127.0.0.1` / `localhost` / `[::1]`（带或不带服务端口），降低 DNS rebinding 读取本地 API 的风险；
2. 增加响应头：`X-Frame-Options: DENY`、`Referrer-Policy: no-referrer`；
3. zip 解包增加**实际解压字节数**上限 80 MiB，不再只信任中央目录 `file_size`，防止伪造元数据的解压炸弹；
4. 解包失败时清理半成品目录；拒绝带盘符、反斜杠越界路径。

**仍待补：**

- CSP（当前前端还有内联 `onclick` 与内联 style，需先清理）；
- 请求速率限制与并发上限；
- 本地模型探测的 HTTP 重定向策略。

---

### R-11 🟡 P2：Python 版本运行时检查

**现状：**

- 文档要求 Python 3.13；
- 之前 `workbench.py` 直接 import，低版本只会报 `tomllib` 等模糊错误；
- 本次已在 `workbench.py` 增加 `Python >= 3.11` 守卫（推荐 3.13）；
- 旧版 `server.py` 尚未统一。

**建议：** 全入口统一版本检查，并在 README 写清最低版本。

---

### R-12 🟡 P2：数据保留、清理与配额

**现状：**

- `runs/`、`artifacts/`、`events`、`imports/`、`worktrees/` 无保留策略；
- 长期运行会无限增长；
- 崩溃后可能残留 worktree 临时目录或 `imports` 半成品；
- 没有对 artifact 数量/磁盘配额限制。

**建议：**

- 增加 retention 配置与 `gc` 命令；
- 启动时清理过期/孤儿 worktree 与临时目录；
- 记录磁盘用量并给出告警。

---

### R-13 🟡 P2：本地模型探测的网络边界

**现状：**

- `detect_provider_models` 和 `_fetch_provider_model_ids` 允许用户任意 `http://` / `https://` URL；
- `urllib.request.urlopen` 默认会跟随 HTTP 重定向；
- 虽只在本机由用户触发，但被恶意页面/错误配置利用时可能访问内网地址；
- API key 只在内存中使用、URL 已去 userinfo/query，这部分做得正确。

**建议：**

- 明确是否允许私网地址（Ollama 需要 localhost，可配置白名单）；
- 关闭自动重定向或限制同 host 重定向；
- 记录探测事件时不记录响应体。

---

### R-14 🟡 P2：测试可复现性

**现状：**

- 本机 harness 探测/原厂配置测试已通过 `CAFE_*` 环境变量隔离；
- 但 `test_math_workflow_definition_and_gates` 在 `WorkbenchApp` 初始化时会根据本机 harness 配置播种 `math-modeling.toml`，不同机器上的 provider/model 不同；
- M9 测试依赖本地未提交的 `reference/` 与探针证据；
- 没有 CI，无法保证“在干净环境可复现”。

**建议：**

- 提供 `CAFE_DISABLE_LOCAL_SCAN=1` 测试模式；
- 将测试分为 `unit` / `integration` / `requires-local-harness` / `requires-reference` 四层；
- CI 跑 unit + workbench，真实 harness 测试标记为手动/定时。

---

### R-15 🟡 P2：备份、恢复与修复工具缺失

**现状：**

- 平台数据依赖 `workbench_data/data/platform.db`、`runs/`、`artifacts/`、`bindings/`；
- 没有备份命令、恢复演练、事件镜像重建、产物索引重建或项目基线恢复工具；
- 数据库损坏时只能手工处理。

**建议：** 增加 `workbench backup --out ...`、`verify --deep`、`repair` 命令，并在 README 给恢复手册。

---

### R-16 🟡 P2：前端安全与可访问性

**现状：**

- 已对绝大多数动态内容使用 `esc()`，未发现明显 XSS 注入点；
- 但缺少 CSP，且模板中存在内联 `onclick`，严格 CSP 无法启用；
- 没有键盘可访问性、ARIA 标签、对比度与移动端系统审计；
- 前端 3 个文件约 17 万字节，缺少模块化拆分与自动化测试（只有静态字符串检查）。

**建议：** 移除内联事件处理器 → 加 CSP；引入最小 DOM 行为测试（仍可零依赖或仅开发依赖）；做一次无障碍/移动端审查。

---

### R-17 🟢 P3：可观测性入口不完整

**本次新增：**

- `GET /api/events/verify`：可在运行时核对事件库与 JSONL 镜像；
- `GET /api/projects/{id}/verify`：可核对项目 Git 基线与 SHA-256 清单。

**仍待补：**

- 前端没有“完整性巡检”页面；
- 没有周期性巡检与告警；
- 没有把 verify 结果写入事件账本形成巡检审计。

---

## 四、本次审查期间已修复项

| 修复 | 主要文件 | 测试 |
|---|---|---|
| 项目专属 Git 仓库（不复用外层仓库） | `platform/gitops.py`、`platform/workbench/app.py` | `tests/test_gitops.py` 11 项 |
| `PROJECT.sha256.json` 生成与校验 | `platform/gitops.py`、`platform/workbench/server.py` | `tests/test_workbench.py` ProjectIntegrityTest |
| 项目创建 fail-closed | `platform/workbench/app.py` | 同测试 mock 基线失败路径 |
| preflight 真实 blocked 诊断 | `platform/workbench/app.py` | `test_math_workflow_definition_and_gates` |
| JSON 校验器内部异常兜底 | `platform/runner/runner.py` | 既有 NodeTypesTest + runner spotcheck |
| Host 校验、安全响应头、zip 实际字节上限 | `platform/workbench/server.py`、`app.py` | `test_workbench.py` Host 403 校验 |
| 事件镜像校验 API | `platform/workbench/app.py`、`server.py` | `test_workbench.py` `/api/events/verify` |
| Makefile 全量编译与核心测试目标 | `Makefile` | `make check` / `make test-core` |
| Workbench Python 版本守卫 | `workbench.py` | 启动守卫 |

当前验证结果：

```text
python3 tests/test_gitops.py           11 tests OK
python3 tests/test_workbench.py        18 tests OK
python3 tests/probes/runner_spotcheck.py  52 项全过
python3 tests/test_m4_wiring.py        OK
```

---

## 五、优先整改路线

### 第一优先级（建议下一轮立即处理）

1. **R-04 JSON Schema strict 模式**：为 `json_validator` 与安全校验增加 unknown-keyword 报错，保留旧模式兼容 M3 契约；
2. **R-06 事件哈希链**：`prev_hash` + `content_hash`，启动/终点自动 `verify`；
3. **R-07 项目 rebaseline**：L2 审批的 `project.rebaseline`，签名与外部锚点；
4. **R-08 CI**：GitHub Actions + 真实测试徽章；
5. **R-09 LICENSE**：由项目所有者选定并提交。

### 第二优先级

6. R-12 数据保留/GC/孤儿清理；
7. R-13 模型探测重定向/内网策略；
8. R-14 测试分层与 `reference/` fixture；
9. R-15 备份恢复；
10. R-16 CSP + 前端可访问性。

### 第三优先级

11. R-17 前端巡检页面与周期审计；
12. 旧版 `server.py` 的 Host/版本/安全头统一加固。

---

## 六、第二轮补足记录（全部 17 项）

| ID | 补足实现 | 验证 |
|---|---|---|
| R-04 | `core/jsonschema.py` 增加 `strict=True`；`json_validator` 与其产物提交启用严格模式；未支持关键字/坏正则/未知 type/未知 format 均报错；M3 默认兼容模式保留 | `tests/test_workbench.py::test_json_schema_strict_mode_is_fail_closed`、`test_m3_artifacts.py` 31 项 |
| R-06 | `event_chain` 表 + `prev_hash/content_hash` 同事务写入；旧库自动补链；`verify()` 增加 `chain_ok/chain_head/chain_errors`；`GET /api/events/verify` 暴露 | `tests/test_events.py` 20 项，含篡改 `payload` 后 `content_hash_mismatch` |
| R-07 | `gitops.scan_project_secrets`、`gitops.rebaseline_project`；Workbench 外部锚点 `data/project_anchors/<id>.json`；`POST /api/projects/{id}/rebaseline` 与 `maintenance.py rebaseline`；命中密钥拒绝且不回显 | `test_workbench.py::ProjectIntegrityTest`、`test_maintenance.py` |
| R-08 | 新增 `.github/workflows/ci.yml`；`make check` 全量 compileall；`make test-core` 覆盖核心契约与维护工具；M9 matrix 缺 `reference/` 自动 skip；徽章改 CI | `make check` / `make test-core` / 本地 CI 等价步骤 |
| R-09 | 新增 MIT `LICENSE`，README 许可证徽章 | 文件存在 + GitHub 识别 |
| R-10 | Host 回环校验、安全响应头、zip 实际字节上限与失败清理 | `test_workbench.py` Host 403 校验、上传测试 |
| R-11 | `workbench.py` / `server.py` / `platform/cli.py` / `platform/workbench/server.py` 统一 Python >= 3.11 守卫 | 编译与启动检查 |
| R-12 | `platform/maintenance.py usage/gc`：分区用量；dry-run 默认；清理过期 imports/exports、可选 runs 与孤儿 `.tmp-*` | `tests/test_maintenance.py` |
| R-13 | 模型探测使用禁用重定向的 opener；解析目标 IP 并拒绝 link-local / unspecified / multicast；错误明确提示“不自动跟随重定向” | `test_workbench.py` 本地 302 重定向测试 |
| R-14 | CI 在干净 Linux + Python 3.13 跑核心/Workbench/M5/M6/M8/M9；M9 matrix 无本地 reference 自动 skip | 本地 CI 等价命令全过 |
| R-15 | `maintenance.py backup`（SQLite backup API 快照 + 清单 SHA-256）与 `restore`（先验清单/哈希、目标非空需 `--force`、旧目录保留） | `tests/test_maintenance.py` 备份→恢复→verify |
| R-16 | 响应增加 CSP（`script-src 'self'`、`style-src 'self' 'unsafe-inline'`、`frame-ancestors 'none'`）；移除全部内联 `onclick`；导航/抽屉/弹窗/toast 增加 ARIA | JS 语法检查 + `test_workbench.py` CSP 头断言 |
| R-17 | 系统页新增“工程完整性巡检”卡片，显示事件哈希链、项目 SHA-256、外部锚点状态，可一键重跑；`GET /api/events/verify` 与项目 verify API 配套 | `test_workbench.py` 接口校验 + 页面渲染代码检查 |

补充说明：

- 事件哈希链是**防篡改可检测**（tamper-evident），不是硬件/远程签名：攻击者若同时重算整条链仍可伪造。生产环境应把 `chain_head` 定期导出到独立不可变存储或加签名；
- 项目外部锚点位于本机 `workbench_data/data/project_anchors/`，可防止项目仓库内清单被整体替换；如需防本机管理员级攻击，需把锚点同步到远程不可变账本；
- 无障碍改造已补齐基础语义（landmark / dialog / status / aria-label），完整 WCAG 审计仍建议作为独立专项。

---

*本报告随代码维护。修复项以对应测试与实际代码为准；未修复项不要当作已满足。*
