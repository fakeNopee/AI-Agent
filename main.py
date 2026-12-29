"""Gemini command-line client. Importing the module never starts a session."""

import argparse
import os
from pathlib import Path
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types

from call_functions import call_function, declarations, enabled_tools
from config import MAX_STEPS
from prompts import system_prompt


def agent(generate, model, prompt, tools, verbose=False):
    messages = [types.Content(role="user", parts=[types.Part(text=prompt)])]
    config = types.GenerateContentConfig(
        tools=[declarations(tools)],
        system_instruction=system_prompt,
        temperature=0,
        automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
    )
    for step in range(1, MAX_STEPS + 1):
        response = generate(model=model, contents=list(messages), config=config)
        if verbose and response.usage_metadata:
            usage = response.usage_metadata
            print(
                f"Step {step}: input={usage.prompt_token_count}, output={usage.candidates_token_count}, total={usage.total_token_count}",
                file=sys.stderr,
            )
        if not response.candidates or not response.candidates[0].content:
            raise RuntimeError("No candidate content returned")
        content = response.candidates[0].content
        messages.append(content)
        parts = content.parts or []
        calls = [part.function_call for part in parts if part.function_call]
        if not calls:
            answer = "".join(
                p.text for p in parts if p.text and not getattr(p, "thought", False)
            )
            if not answer.strip():
                raise RuntimeError("No answer returned")
            return answer
        results = []
        for call in calls:
            result = call_function(call, tools)
            if verbose:
                print(f"{call.name}: {result.function_response.response!r}", file=sys.stderr)
            results.append(result)
        messages.append(types.Content(role="user", parts=results))
    raise RuntimeError(f"Stopped after {MAX_STEPS} model calls")


def main():
    parser = argparse.ArgumentParser(description="Explore the sample calculator with Gemini.")
    parser.add_argument("user_prompt")
    parser.add_argument(
        "--verbose", action="store_true", help="Print tool results and token counts to stderr"
    )
    parser.add_argument(
        "--allow-write", action="store_true", help="Allow automatic file replacement"
    )
    parser.add_argument(
        "--allow-run", action="store_true", help="Allow unsandboxed Python execution"
    )
    parser.add_argument("--model", help="Gemini model ID (or set GEMINI_MODEL)")
    args = parser.parse_args()
    load_dotenv(Path(__file__).with_name(".env"))
    key = os.getenv("GEMINI_API_KEY")
    model = args.model or os.getenv("GEMINI_MODEL")
    if not key or not model:
        parser.error("Set GEMINI_API_KEY and select a model via --model or GEMINI_MODEL")
    client = genai.Client(api_key=key)
    try:
        print(
            agent(
                client.models.generate_content,
                model,
                args.user_prompt,
                enabled_tools(args.allow_write, args.allow_run),
                args.verbose,
            )
        )
    except genai.errors.APIError as exc:
        sys.exit(
            f"Gemini request failed ({exc.code}). Check model access, credentials and quota."
        )
    except RuntimeError as exc:
        sys.exit(str(exc))


if __name__ == "__main__":
    main()
