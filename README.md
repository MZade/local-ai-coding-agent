# Local AI coding agent on a 32 GB Mac

Scripts to run open Qwen models on an Apple Silicon Mac and use them from Claude Code, plus the two coding tasks used to test them.

In a small, informal test in December 2026, Qwen4 in 4-bit solved both tasks in every attempt. A paid cloud model did too, about five times faster on the harder task.

## Requirements

- Apple Silicon Mac with 32 GB of memory (tested on an Apple M6)
- About 35 GB of free disk space, or 55 GB with the optional second model
- [Homebrew](https://brew.sh) and [Claude Code](https://code.claude.com/docs)

## Quick start

Run this from the folder that contains this README:

```bash
./install.sh
```

Then go to a project folder and start the agent. It starts the model first if needed:

```bash
claude-local
```

Stop the model when you are done, to free about 22 GB of memory:

```bash
qwen-stop
```

`./install.sh --light` also installs Qwen3.6, a faster model for simple tasks. `./install.sh --scripts-only` skips the engines and models.

## Commands

| Command | What it does |
| --- | --- |
| `claude-local` | Starts Claude Code on the local model |
| `claude-local-low`, `-high`, `-xhigh` | The same, with a fixed effort level |
| `qwen-server` | Starts Qwen4 in this terminal |
| `qwen-server-light` | Starts Qwen3.6 in this terminal |
| `qwen-status` | Shows which model is running |
| `qwen-stop` | Stops the model |
| `qwen-check` | Looks for new versions and models; installs nothing |
| `qwen-test`, `qwen-test-hard` | Score the running model on a coding task |

## Settings

| Setting | Default | Example |
| --- | --- | --- |
| Effort (`low`, `high`, `xhigh`) | `low` | `QWEN_EFFORT=high claude-local` |
| Context size | 49152 | `qwen-stop`, then `QWEN_CONTEXT=32768 claude-local` |
| Longest answer | 8192 | `QWEN_MAX_OUTPUT=4096 claude-local` |
| Tools | Six core tools | `QWEN_TOOLS=default claude-local` |
| Model to start | `qwen-server` | `QWEN_SERVER=qwen-server-light claude-local` |

## Test a model

```bash
qwen-test 5
qwen-test-hard 5
```

**Simple task (`qwen-test`).** One Python function merges overlapping time slots, so 1-3 and 2-5 become 1-5. It has three faults: it does not sort, does not join slots that touch, and shortens a slot that contains another. The agent fixes it, adds a function for the total length, and writes two tests.

**Harder task (`qwen-test-hard`).** A small application in `test-app/start` prints a monthly cost report per project. The agent has to:

1. Find two bugs from user complaints: costs from the last day of the month are missing, and refunds raise the figures.
2. Build the budget feature described in [the app's README](test-app/start/README.md).
3. Add tests without changing the existing ones.

It is scored with the 16 hidden checks in `test-app/hidden`.

Both run the agent with permission to edit files and run Python in a folder under `/tmp`.

All attempts are in [results/results.csv](results/results.csv). The tests are small, so use them to compare setups, not as proof of general quality.

## Remove

```bash
qwen-stop
rm ~/.local/bin/{qwen-server,qwen-server-light,qwen-status,qwen-stop,qwen-check,qwen-test,qwen-test-hard}
rm ~/.local/bin/claude-local{,-low,-high,-xhigh}
rm -r ~/.local/share/qwen-models ~/.local/share/qwen-test-hard ~/.claude-local
brew uninstall llama.cpp
```

With `--light`, also remove `~/.cache/huggingface/hub/models--mlx-community--Qwen3.6-35B-A3B-4bit` and run `uv tool uninstall mlx-lm`.

## Good to know

- The model server listens on `127.0.0.1` only and has no password. Do not open it to a network.
- Running the model locally does not by itself make a setup secure or compliant. The agent can run commands, and those may use the network.
- Anthropic does not support using Claude Code with models from other providers.
- The models are not part of this repository and have their own licences. Check them before use.
- This is an independent project, not affiliated with Anthropic, Alibaba (Qwen), Unsloth, Apple or the engine projects. It comes without any warranty; use it at your own risk.

## Licence

[MIT](LICENSE). It covers the scripts, tests and results in this repository, not the models, the engines or Claude Code.
