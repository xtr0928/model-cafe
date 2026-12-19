# plan-then-review

先出方案，再让另一个角色评审方案。两个阶段的产物都只认平台 MCP 工具
`submit_artifact` 的提交：Agent 自己往工作区写的文件不算产物，文字回答也不算交付。

## 目录

- `flow.json`：工作流定义（format 为 `cafe.flow`，format_version 为 `1.0.0`）
- `meta.json`：包元信息
- `prompts/`：两个角色的系统提示
- `schemas/review.v1.json`：评审产物的 JSON Schema（draft-07，显式带 `$schema`）
- `MANIFEST.sha256.json`：由 `python3 platform/flowpkg.py manifest` 生成

## 两个阶段

1. `n_plan`（角色 writer，mode 为 plan）：输入外部输入 `brief`（由 `--input brief=<文件>` 给），
   输出 `plan.md`（file 类型）。产物由 `submit_artifact` 的 `plan` 参数提交。
2. `n_review`（角色 reviewer，mode 为 readonly）：输入来自 `n_plan.plan`，输出 `review.json`
   （json 类型，带 schema `schemas/review.v1.json`）。产物由 `submit_artifact` 的 `review` 参数提交。

角色 needs 只写了 `prompt` 与 `forms`：这两项在 Kimi 的能力档案里是实测过的。
`readonly`、`edit`、`plan` 这些能力我们没有实测过，写进 needs 会被体检拦下。

## 关于 mode：M3 不强制只读

本包照 v6 的形状写了 `mode: "plan"` 与 `mode: "readonly"`，但要说明白：

**M3 不强制只读，只读强制是 M4 的事。**

M3 的工头不据此改变 harness 的运行模式，也不做只读快照比对（那是 M4 的三条强制之一）。
`mode` 在 M3 里只是包里的声明。真正拦住不受实测能力的是体检：角色 needs 里写了
未实测能力（readonly、edit、plan）时，默认被 preflight 拦下并落 `preflight.blocked`；
显式加 `--allow-unverified` 才放行，并落 `preflight.downgraded` 留痕。

## 怎么跑

    python3 platform/cli.py run \
      --flow examples/flow-packages/plan-then-review \
      --project <项目目录> \
      --binding examples/platform.toml \
      --input brief=<需求文件>

角色绑到哪个 harness、哪个模型由本机绑定 `platform.toml` 决定；导出包里不写密钥值。
