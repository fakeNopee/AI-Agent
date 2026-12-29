"""Rehearse the model loop locally with scripted responses and a real file read."""

from google.genai import types
from main import agent
from call_functions import enabled_tools

PROMPT = "Which arithmetic operators does the calculator support?"


def scripted_model(*, model, contents, config):
    if len(contents) == 1:
        part = types.Part.from_function_call(
            name="get_file_content", args={"file_path": "pkg/calculator.py"}
        )
        print("Tool: get_file_content(pkg/calculator.py)")
    else:
        response = contents[-1].parts[0].function_response.response
        if "error" in response:
            raise RuntimeError(response["error"])
        source = response["result"]
        operators = [op for op in "+-*/" if f'"{op}": lambda' in source]
        part = types.Part(text="Operators found in the source: " + " ".join(operators))
    return types.GenerateContentResponse(
        candidates=[types.Candidate(content=types.Content(role="model", parts=[part]))]
    )


if __name__ == "__main__":
    print("Offline demo (scripted model)")
    print("Question:", PROMPT)
    print(agent(scripted_model, "offline", PROMPT, enabled_tools()))
