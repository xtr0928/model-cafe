# plan-review-fix

出方案 → 评审 → 修复 → 验证的四个阶段闭环包，展示 M4 的 mustFix 闭环与只读两档。

## 目录

- `flow.json`：工作流定义（format 为 `cafe.flow`，format_version 为 `1.0.0`）
- `meta.json`：包元信息
- `prompts/`：四个角色的系统提示
- `schemas/`：三个产物的 JSON Schema（draft-07，显式带 `$schema`）
- `MANIFEST.sha256.json`：由 `python3 platform/flowpkg.py manifest` 生成

## 四个阶段

1. `n_plan`（角色 writer，mode 为 plan）：输入外部输入 `brief`（由 `--input brief=<文件>` 给），
   输出 `plan.md`（file 类型）。
2. `n_review`（角色 reviewer，mode 为 readonly，`must_fix` 为真）：输入来自 `n_plan.plan`，
   输出 `review.json`（json 类型，schema `schemas/review.v1.json`），产物里有 `mustFix` 列表，
   每条含 location、problem、requirement，id 可缺（平台会补 `MF-<stage 末 6 位>-<n>`）。
3. `n_fix`（角色 fixer，mode 为 edit，`responds_to: ["n_review.review"]`）：输入来自 `n_review.review`，
   输出 `fix-report.json`（json 类型，schema `schemas/fix-report.v1.json`），
   `responses` 里逐条回应评审的 mustFix，id 原样照抄。
4. `n_verify`（角色 verifier，mode 为 readonly，`verifies: ["n_review.review", "n_fix.report"]`，
   带 `gate`）：输入来自评审与修复报告，输出 `verify-report.json`
   （json 类型，schema `schemas/verify-report.v1.json`），`verdicts` 里逐条判定 closed / open。

产物都只认平台 MCP 工具 `submit_artifact` 的提交：Agent 自己往工作区写的文件不算产物，
文字回答也不算交付。

## 关于 needs：只写实测过的能力

四个角色的 needs 只写了 `prompt` 与 `forms`：这两项在 Kimi 的能力档案里是实测过的。
`readonly`、`edit`、`plan` 这些能力还没有真实实测结论，写进 needs 会被体检拦下。

只读强制（audit-readonly）是 M4 的事，由工头在运行时做：只读阶段先试模式锁，
锁不上就靠权限拒写加阶段前后快照比对。只读等级是「尽力阻止、事后检测」，**不是安全边界**。

## 怎么跑

    python3 platform/cli.py run \
      --flow examples/flow-packages/plan-review-fix \
      --project <项目目录> \
      --binding examples/platform.toml \
      --input brief=<需求文件>

角色绑到哪个 harness、哪个模型由本机绑定 `platform.toml` 决定；导出包里不写密钥值。
