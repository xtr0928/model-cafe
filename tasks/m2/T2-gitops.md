# T2 项目 git 基线

## 目标

实现项目初始化与版本基线：检测是否已是仓库、不是就 init 并写 .gitignore 与基线提交、记录 baseline_commit 与 dirty_paths、worktree 与冻结 tag。

## 必读

- reference/notes/M2-架构契约与分工.md 第 1、2、6 节
- reference/notes/多智能体协同平台-架构设计v6.md 第 5.0 节（项目初始化与版本基线）

## 允许改动的文件

platform/gitops.py、tests/test_gitops.py

## 要实现什么

严格按契约第 6.3 节的签名实现。所有 git 调用走 subprocess 的 argv 数组，不拼 shell。提交身份只写仓库级配置，绝不写全局配置。

## 验收（tests/test_gitops.py，unittest，全部在 tempfile 临时目录里做）

1. 空目录跑 ensure_baseline：变成 git 仓库、baseline_commit 非空、.gitignore 含 .env 与 *.key、dirty_paths 为空、identity.source 为 platform_default。
2. 同一个目录再跑一次：created_repo 为假、baseline_commit 不变、gitignore_written 为假且 gitignore_appended 为空。
3. 目录里已有用户写的 .gitignore：用户内容保留，缺失条目被追加并记进 gitignore_appended。
4. 已在仓库且工作区脏：默认抛 PlatformError（PRECONDITION_FAILED）；allow_dirty=True 时成功且 dirty_paths 含该文件；该脏文件没有被提交（git status 仍显示未跟踪）。
5. 不改全局配置：测试前后读 git config --global user.name，断言它没有被改成平台身份（原本读不到就断言仍然读不到）。
6. create_worktree 从 baseline_commit 开出 worktree，worktree 里能看到基线文件；remove_worktree 之后路径消失，git worktree list 不再包含它。
7. freeze_tag 返回 freeze/<stage_id>/v<n>，且 git tag 里确实有这个标签。
8. detect 在非仓库目录返回 is_repo 为假。

运行：python3 tests/test_gitops.py

## 通用约束（摘自契约第 1 节，完整版见契约）

1. 零依赖：只用 Python 3.13 标准库，禁止 pip install 与第三方 import。
2. 不操作网页，不联网。
3. 不编造字段：不确定就写 TODO 并在报告里说明。
4. 密钥值不得出现在代码、文档、日志、命令行参数或报告里。
5. 只创建或修改本任务书列出的文件。
6. 不做 git 提交或推送；git 操作只在临时目录里做。
7. 结束前必须跑测试并把输出原样贴进报告；不过就修到过，不要谎报。

## 报告格式

先一句结论（通过或未通过），然后依次是：改动的文件清单、测试命令与原始输出、遗留问题、未验证项。
