# Python coding agent

A command-line agent that uses Gemini to explore a small calculator project. Ask how an expression is evaluated, inspect the files the model reads, or opt in to editing and running Python scripts.

I built the original agent as a guided [Boot.dev](https://www.boot.dev/) project. I used AI assistance to revise the tool permissions, add tests and document the project. The calculator gives the agent a small codebase with answers that are easy to verify independently.

## Try it without an API key

Install [uv](https://docs.astral.sh/uv/) and use Python 3.13. The first sync downloads the locked dependencies. The demo and tests run offline after setup.

```bash
git clone https://github.com/fakeNopee/AI-Agent.git
cd AI-Agent
uv sync --frozen --python 3.13
uv run --frozen python demo.py
```

The demo uses scripted model responses. The agent dispatches a real file read and the demo extracts the operators from the source. It produces this output on the included project.

```text
Offline demo (scripted model)
Question: Which arithmetic operators does the calculator support?
Tool: get_file_content(pkg/calculator.py)
Operators found in the source: + - * /
```

To check precedence directly, run `uv run --frozen python calculator/main.py "2 + 3 * 4"`.

```json
{
  "expression": "2 + 3 * 4",
  "result": 14
}
```

## How the agent works

```mermaid
flowchart TD
    A[CLI prompt] --> B[Gemini request]
    B --> C{Tool calls?}
    C -->|No| D[Print answer]
    C -->|Yes| E[Check enabled tools and arguments]
    E -->|Allowed| F[Run tool]
    E -->|Rejected| G[Return error]
    F --> H[Append results to history]
    G --> H
    H --> I{Under 20 requests?}
    I -->|Yes| B
    I -->|No| J[Stop]
```

[main.py](main.py) manages conversation history. [call_functions.py](call_functions.py) builds the tool declarations and checks each request against the same set of enabled functions. A single model response can request several tools.

| Tool | Purpose | Availability |
| --- | --- | --- |
| get_files_info | List direct children and file sizes | Default |
| get_file_content | Read up to 10,000 characters of UTF-8 text | Default |
| write_file | Create or replace a file | `--allow-write` |
| run_python_file | Run a Python file with a list of arguments | `--allow-run` |

## Live Gemini session

Use a private, untracked `.env` file in the repository root or set the two environment variables in your shell. Choose a Gemini model ID available to your account that supports function calling and the pinned SDK.

```dotenv
GEMINI_API_KEY=replace_with_your_own_key
GEMINI_MODEL=replace_with_your_model_id
```

```bash
uv run --frozen python main.py "Why does 2 + 3 * 4 give 14? Explain the relevant source." --verbose
```

Use `--model` to override the selected model. Verbose mode prints tool results and token counts when available. Model requests may cost money. Prompts and tool results, including file contents, are sent to Gemini. Keep sensitive data out of the calculator directory and logs.

### Execution limits

The default session only lists and reads files. The file tools resolve paths relative to [calculator](calculator/) and reject targets outside it. Use a trusted checkout with no concurrent changes.

The optional flags grant permission for the entire session without further prompts. Writes can replace existing work. **Python execution is not sandboxed.** A script can access files and the network with your OS permissions, even when the write tool is disabled. The runner uses a minimal environment, a 30-second timeout and limits the output returned to the model. These controls do not isolate the process or bound its total memory usage. Use a disposable environment without personal files, unrelated credentials or host mounts for execution. Review changes before running edited scripts.

## Verification

```bash
uv run --frozen python -m unittest discover -s tests -v
uv run --frozen python calculator/tests.py
```

The [agent tests](tests/) cover tool permissions, paths, file operations, script arguments, timeouts, the request limit and a Gemini SDK round trip with simulated HTTP. The [calculator tests](calculator/tests.py) check arithmetic and invalid expressions. Neither suite needs API credentials. Live model behaviour is outside these tests.

One bug the tests guard against was passing script arguments as a single string. The Python runner would treat each character as a separate argument. The schema now specifies a list of strings, and the runner test checks that `"3 + 5"` arrives intact as one argument.
