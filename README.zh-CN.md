# Mini SWE Agent 中文说明

这个目录实现了一个最小可运行的编码 Agent 闭环，灵感来自 Codex、Claude Code 这类 coding agent，但刻意保持简单：不使用 LangChain、AutoGen、CrewAI，也不隐藏复杂框架。

## 架构

- `run.py`：命令行入口，负责解析参数并启动 Agent。
- `agent.py`：主循环，负责 step 日志、工具调用流程、记录修改文件和最终总结。
- `state.py`：定义 Agent 状态和历史记录的数据结构。
- `llm.py`：OpenAI-compatible Chat Completions API 客户端。
- `prompt_builder.py`：构造 system/user prompt，并限制历史上下文长度。
- `parser.py`：解析模型输出的 JSON action。
- `executor.py`：根据 action 分发到具体工具。
- `tool_spec.py`：给模型看的工具协议和行为规则。
- `tools/file_io.py`：在目标仓库内安全读文件、写文件、搜索文本。
- `tools/terminal.py`：执行终端命令，包含 timeout 和简单危险命令拦截。
- `tools/patch.py`：封装 `git apply`、`git diff`、`git status`。

## 环境变量

运行前需要设置：

```bash
export LLM_API_KEY="..."
export LLM_BASE_URL="https://api.openai.com/v1"
export LLM_MODEL="gpt-4o-mini"
```

其中 `LLM_API_KEY` 必填，`LLM_BASE_URL` 和 `LLM_MODEL` 可选。默认值分别是：

```text
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL=gpt-4o-mini
```

PowerShell 示例：

```powershell
$env:LLM_API_KEY="..."
$env:LLM_BASE_URL="https://api.openai.com/v1"
$env:LLM_MODEL="gpt-4o-mini"
```

## 运行方式

在仓库根目录执行：

```bash
python mini_swe_agent/run.py --repo /path/to/target/repo --task "Fix the failing test related to xxx" --max-steps 20
```

参数说明：

- `--repo`：必填，目标代码仓库路径。
- `--task`：必填，自然语言任务描述。
- `--max-steps`：可选，最大循环步数，默认 20。

## 工作流程

Agent 每一轮会执行以下流程：

1. 根据当前 `AgentState` 构造 prompt。
2. 调用 LLM，让模型决定下一步 JSON action。
3. 解析模型输出。
4. 调用对应工具，例如读文件、搜索、运行命令或应用 patch。
5. 把工具返回的 observation 写回历史。
6. 继续下一轮，直到模型调用 `finish` 或达到最大步数。

## 支持的工具

- `read_file`：读取仓库内文件，返回带行号内容，最多 800 行。
- `write_file`：在仓库内写入完整文件内容。
- `search`：搜索文本文件，最多返回 100 条匹配。
- `run_terminal`：在目标仓库内执行终端命令，带 timeout 和输出截断。
- `apply_patch`：通过 `git apply --whitespace=nowarn` 应用 unified diff。
- `git_diff`：查看当前 `git diff`。
- `git_status`：查看 `git status --short`。
- `finish`：结束循环并返回最终总结。

## 安全边界

这个实现做了一些基础保护：

- 文件路径必须限制在 `repo_path` 内，防止路径逃逸。
- `read_file` 会拒绝读取二进制文件。
- `search` 会忽略 `.git`、`node_modules`、`.venv`、`__pycache__` 等目录。
- terminal tool 会拦截包含 `rm -rf`、`sudo`、`git reset --hard`、`curl`、`wget` 等片段的命令。
- 命令执行有 60 秒 timeout。
- 终端输出和 git diff 都会截断，避免 observation 过长。

这些只是最小安全措施，不等价于生产级沙箱或权限系统。

## 当前限制

- 上下文管理比较粗，只保留最近若干轮历史。
- 没有 repo map，大仓库中文件定位能力有限。
- patch 失败后没有自动 retry 或智能修复策略。
- terminal tool 只有简单黑名单，安全能力有限。
- 没有用户确认机制或精细权限系统。
- 测试失败诊断完全依赖模型本身。
- 不是生产级 coding agent，更适合作为学习和实验原型。

## 后续可优化方向

- 增加 `repo_map` 工具，生成文件树和函数/类索引。
- 增加 context compaction，把长历史压缩成任务摘要。
- 增加命令权限系统，区分只读、写入、危险、网络命令。
- 增加 patch retry，让模型根据失败原因重新生成 patch。
- 增加测试失败诊断工具，结构化提取失败用例和 traceback。
- 增加沙箱执行环境，降低 terminal tool 风险。

