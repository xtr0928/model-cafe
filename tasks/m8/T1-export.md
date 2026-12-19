# T1 导出分享包

## 前置

M7 收官。开工前先跑这四条并把输出贴进报告：

    python3 tests/test_flowpkg.py
    python3 tests/test_m7_profiles.py
    python3 tests/test_m7_gates.py
    python3 platform/flowpkg.py validate examples/flow-packages/plan-review-fix

## 必读

1. reference/notes/M8-架构契约与分工.md 全文（重点第 1、2、3、6 节）
2. platform/flowpkg.py 全文（validate、load_json、write_manifest、workflow_hash、MANIFEST_NAME、FLOW_NAME、Finding 的 level）
3. examples/flow-packages/plan-review-fix/ 整包（导出器的输入样例）
4. platform/cli.py 的 build_parser 与 main（只加不改）
5. platform/core/events.py 的 redact（导出内容要过一遍脱敏）

## 允许改动的文件

- platform/share/__init__.py（新建）
- platform/share/export.py（新建）
- platform/cli.py（**只加** `export 与 `import 两个子命令的**参数解析骨架**；`import 的实现由 T2 填，
  你只负责把子命令注册好并让它在 T2 落盘前打印"导入模块未就绪"、非零退出）
- tests/test_m8_export.py（新建）

**绝对不许改 platform/flowpkg.py**（M1 已验收）。导出器只调用它。

## 要做什么

### 1. platform/share/export.py

    def export_package(src_dir, out_dir, *, events=None, git=False) -> dict

- 前置检查：`flowpkg.validate(src_dir) 有 ERROR 级 finding 就抛 PlatformError(PRECONDITION_FAILED)，
  **一个文件都不许写进 out_dir**（硬约束 36）。
- 输出目录内容：
  - `flow.json：把每个 node 的 `harness 置 `null；**去掉一切本机绝对路径**（node 的 path、prompts 的
    system_file、schemas 的引用都必须是包内相对路径；出现 `/ 开头或含 `.. 的路径就抛错）。
    provider／model／prompt 作为**参考实现保留**。
  - `README.md：原包有就原样拷；没有就按 flow 生成一份最小说明（工作流 id／名称／版本、角色、节点顺序、产物）。
  - `meta.json：`{"format": "cafe.share", "format_version": "1.0.0", "source_workflow_id": …,
    "source_workflow_hash": …, "exported_at": …, "exporter": "cafe"}。
  - `prompts/、`schemas/：原样拷。
  - `.gitignore：至少挡住 `.env、`*.key、文件名含 `token／`credential／`secret 的文件。
  - `MANIFEST.sha256.json：用 `flowpkg.write_manifest(out_dir) 重算。
- 导出后**必须再跑一次** `flowpkg.validate(out_dir)，有 ERROR 就抛错并删掉刚写的输出目录。
- 扫一遍输出目录：出现密钥样式（sk-…、Bearer …、api_key=…、password=…）或 `api_key_env 以外的密钥值就抛错。
  `api_key_env 只允许留变量名。
- `git=True 时在 out_dir 里 `git init 并首次提交，tag `v<version>（version 取 flow 的 identity.version）。
  `git 不可用时抛 PlatformError 并说明，不许静默跳过。
- 给了 events 就落一条 `share.exported（payload：source、out、workflow_id、workflow_hash、file_count）。
- 返回 `{"out": str(out_dir), "workflow_id":…, "workflow_hash":…, "files": n, "git": bool}。

### 2. platform/cli.py

只加两个子命令：

    platform export <包目录> --out <目录> [--git]
    platform import <包目录> [--json] [--profiles DIR] [--binding FILE]

`import 现在只打印"导入模块未就绪（等 M8-T2）"并以非零退出；T2 落盘后由 T2 接管。
已有子命令与参数一个都不许动。

### 3. tests/test_m8_export.py

用 unittest，零依赖，夹具放 tempfile。至少覆盖：

- 导出 `examples/flow-packages/plan-review-fix → 输出目录过 `flowpkg.validate 且无 ERROR。
- 输出里每个 node 的 `harness 都是 `null。
- 输出目录里**没有任何绝对路径**：递归读所有文本文件，不含 `str(tmp) 也不含以 `/ 开头的路径值。
- 输出里扫不出密钥样式的串。
- `.gitignore 挡得住 `.env、`a.key、`my-token.txt、`credentials.json。
- 源包校验不过（故意改坏一个字段）→ 抛 PRECONDITION_FAILED，且 out_dir **不存在或为空**。
- `meta.json 的四个字段齐全，workflow_hash 等于源包的 `flowpkg.workflow_hash。
- 导出前后源包目录的 sha256 清单不变（不许改源包）。
- `git=False 时输出目录里没有 `.git。
- 重复导出到同一个 out_dir → 抛错或干净覆盖，**不许留下上一轮的残留文件**。

## 报告里要写

- 四条前置命令的输出。
- `python3 tests/test_m8_export.py 的输出。
- 真实导出一份 `plan-review-fix 到临时目录，贴 `find 出来的文件清单与 `flowpkg validate 的结论。
- 确认没有改 platform/flowpkg.py（用 `git status 或文件 mtime 证明）。
