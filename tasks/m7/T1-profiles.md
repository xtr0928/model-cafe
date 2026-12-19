# T1 provider 档案与体检接线

## 前置

M6 收官。开工前先跑这五条并把输出贴进报告：

    python3 tests/test_m3_preflight.py
    python3 tests/test_m4_preflight.py
    python3 tests/test_events.py
    python3 tests/test_m3_flow.py
    python3 tests/probes/preflight_tier_spotcheck.py

## 必读

1. reference/notes/M7-架构契约与分工.md 全文（重点第 1、2、3、4 节）
2. platform/runner/preflight.py 全文（重点 `load_profile、`evaluate、`_check_profile、`_check_need、`preflight、`report_payload）
3. platform/runner/binding.py 的 RoleBinding（字段 harness／provider／model）
4. platform/profiles/kimi.json（现有默认档案，**一个字节都不许改**）
5. tests/probes/preflight_tier_spotcheck.py（主会话的独立抽查，你的改动不许让它失败）

## 允许改动的文件

- platform/providers/__init__.py（新建）
- platform/providers/profiles.py（新建）
- platform/runner/preflight.py（**只加**：load_profile 的可选 provider 参数、evaluate 里按 provider 选档案、四道闸的拦住项；既有判定一个都不许改）
- tests/test_m7_profiles.py（新建）

## 绝对禁止

**不许在 platform/profiles/providers/ 下创建任何文件。** 真实 provider 档案由 T2 的探针跑出证据后再写。
原因：本机绑定 examples/platform.toml 里四个角色的 provider 都是 "moonshot"，一旦你建了
providers/kimi/moonshot.json，体检就会改走 provider 档案并被四道闸拦下，M3–M6 的全部真实运行都会崩。
你的测试夹具一律放临时目录。

## 要做什么

### 1. platform/providers/profiles.py

    PROVIDER_DIR_NAME = "providers"
    GATES = ("tool_calls", "streaming", "context_params", "min_e2e")
    #: 旧档案里 verified 的键名 → 新四道闸的键名
    LEGACY_VERIFIED_KEYS = {"tool_call": "tool_calls", "stream": "streaming",
                            "context": "context_params", "e2e": "min_e2e"}

    def provider_profile_path(harness, provider, profiles_dir) -> Path
    def has_provider_profile(harness, provider, profiles_dir) -> bool
    def load_provider_profile(harness, provider, profiles_dir) -> dict | None
    def list_providers(harness, profiles_dir) -> list[str]
    def provider_identity(profile) -> dict        # {"harness","provider","model"}
    def missing_gates(profile) -> list[str]
    def is_provider_profile(profile) -> bool

- `provider_profile_path：`profiles_dir / "providers" / harness / (provider + ".json")。
- `load_provider_profile：文件不存在返回 None（**不抛**）；存在但读不了或不是对象，抛
  PlatformError(PRECONDITION_FAILED)，details 带 path。
- `list_providers：列 `profiles_dir/providers/<harness>/ 下的 *.json 文件名（去掉后缀），升序；目录不存在返回空列表。
- `provider_identity：从档案里取 harness／provider／model。provider 优先取档案顶层的 `"provider" 字段
  （可以是字符串或对象，对象取它的 `"id"），没有就取 `"providers"[0]["id"]，再没有写 "unknown"；
  model 优先取顶层 `"model"，没有就取 `"providers"[0]["models"][0]，再没有写 "unknown"。
  **返回值里的三个键必须都在，缺一个都算错。**
- `missing_gates：判定四道闸缺哪几项，按 GATES 的顺序返回缺的名字列表。口径：
  - 先找 verified 块：顶层 `"verified"（dict）；没有就找 `"providers"[0]["verified"]；都没有 → 四项全缺。
  - 键名先按新名找，找不到再按 LEGACY_VERIFIED_KEYS 映射。
  - **只有显式的布尔真值算过闸**（`is True）。缺失、None、字符串 "true"、数字 1 一律算没过。
  - 判定必须保守：证据不全就是缺，不许因为"看起来没问题"算过。
- `is_provider_profile：档案顶层有 `"provider" 字段（字符串或对象）才算 provider 档案；默认档案
  （platform/profiles/<harness>.json）返回 False。

### 2. platform/runner/preflight.py

只加这三处，其余一行都不许动：

1. `load_profile(harness, profiles_dir, provider=None)：给了 provider 且 `has_provider_profile 为真时，
   返回 `load_provider_profile 的结果；否则**完全走原来的逻辑**（读 `profiles_dir/<harness>.json）。
   不给 provider 时的行为必须与现在逐字节一致。
2. `evaluate 里把 `load_profile(rb.harness, profiles_dir) 改成
   `load_profile(rb.harness, profiles_dir, provider=rb.provider)，并记下这一行用的是不是 provider 档案。
3. 用的是 provider 档案时，在 `_check_profile 之后加四道闸检查：
   - `missing = missing_gates(profile)；`missing 非空 → add("gate.%s" % role, False, LEVEL_ERROR,
     "角色 %s 绑定的 provider %s/%s 缺这几道闸：%s" % (role, rb.harness, rb.provider, "、".join(missing)))，
     并把 `"gate:%s:%s" % (role, gate) 逐个 append 进 blocked。
   - **allow_unverified 不许放行闸**（硬约束 30）。四道闸缺项是 error，不是 downgrade。
   - 用的是默认档案时，这段完全不执行。

### 3. tests/test_m7_profiles.py

用 unittest，零依赖，夹具放 tempfile。至少覆盖：

- 默认档案路径：`load_profile("kimi", profiles_dir) 与改动前返回的内容一致。
- 给了 provider 但文件不存在 → 仍返回默认档案。
- 给了 provider 且文件存在 → 返回 provider 档案。
- `list_providers 目录不存在返回 []；有两个档案时升序。
- `provider_identity 三种来源（顶层 provider 字符串／顶层 provider 对象／只有 providers[0]）都能取到；
  都没有时写 "unknown"，且三个键都在。
- `missing_gates：四项全真 → []；缺两项 → 按 GATES 顺序返回那两个；
  verified 里写字符串 "true" 或数字 1 → 仍算缺；旧键名（tool_call/stream/context/e2e）能映射；
  完全没有 verified → 四项全缺。
- `evaluate：绑到缺闸 provider 的角色 → report.ok 为假，blocked 里有 "gate:<role>:<gate>"，
  且带 allow_unverified=True 时**仍然**被拦。
- `evaluate：没有 provider 档案时，blocked 里不出现任何 "gate:" 前缀项。

## 报告里要写

- 上面五条前置命令的输出。
- `python3 tests/test_m7_profiles.py 的输出（用例数与结果）。
- 改动前后 `preflight_tier_spotcheck.py 的结果对比。
- 你**没有**在 platform/profiles/providers/ 下建任何文件的确认（用 `ls 证明）。
