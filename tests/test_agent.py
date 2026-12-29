import unittest
from unittest.mock import Mock
from google.genai import types
from call_functions import enabled_tools
from config import MAX_STEPS
from demo import scripted_model, PROMPT
from main import agent


def response(*parts):
    return types.GenerateContentResponse(
        candidates=[types.Candidate(content=types.Content(role="model", parts=list(parts)))]
    )


class AgentTests(unittest.TestCase):
    def test_offline_demo(self):
        self.assertTrue(
            agent(scripted_model, "test", PROMPT, enabled_tools()).endswith("+ - * /")
        )

    def test_multiple_calls(self):
        calls = [
            types.Part.from_function_call(name=name, args={})
            for name in ("get_files_info", "write_file")
        ]
        generate = Mock(side_effect=[response(*calls), response(types.Part(text="Done"))])
        self.assertEqual(agent(generate, "test", "Inspect", enabled_tools()), "Done")
        options = generate.call_args.kwargs
        self.assertTrue(options["config"].automatic_function_calling.disable)
        messages = options["contents"]
        self.assertEqual([m.role for m in messages], ["user", "model", "user"])
        first, second = messages[-1].parts
        self.assertIn("result", first.function_response.response)
        self.assertIn("error", second.function_response.response)

    def test_limit(self):
        generate = Mock(
            return_value=response(types.Part.from_function_call(name="missing", args={}))
        )
        with self.assertRaisesRegex(RuntimeError, "Stopped"):
            agent(generate, "test", "Inspect", enabled_tools())
        self.assertEqual(generate.call_count, MAX_STEPS)

    def test_empty_response(self):
        with self.assertRaisesRegex(RuntimeError, "No candidate"):
            agent(
                Mock(return_value=types.GenerateContentResponse()),
                "test",
                "Inspect",
                enabled_tools(),
            )
