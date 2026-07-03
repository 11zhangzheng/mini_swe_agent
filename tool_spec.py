TOOL_SPEC = """
You must respond with exactly one valid JSON object and nothing else.
Do not use Markdown fences. Do not explain outside JSON.

Available tools:

1. read_file
{
  "tool": "read_file",
  "path": "relative/path.py"
}

2. write_file
{
  "tool": "write_file",
  "path": "relative/path.py",
  "content": "full file content"
}

3. search
{
  "tool": "search",
  "query": "keyword"
}

4. run_terminal
{
  "tool": "run_terminal",
  "command": "pytest -q"
}

5. apply_patch
{
  "tool": "apply_patch",
  "patch": "unified diff patch"
}

6. git_diff
{
  "tool": "git_diff"
}

7. git_status
{
  "tool": "git_status"
}

8. finish
{
  "tool": "finish",
  "answer": "summary of changes and validation"
}

Rules:
- Output JSON only.
- Call exactly one tool per step.
- Read relevant files before modifying them.
- Prefer apply_patch for edits. Do not rewrite whole files unless needed.
- After code changes, run the smallest relevant validation command.
- Do not run dangerous commands.
- Do not read, print, or expose secrets.
- Keep changes small and targeted to the user's task.
"""

