"""Check request serialization with real SDK types and a fake HTTP transport."""

import json
import unittest
from unittest.mock import patch
import httpx
from google import genai
from main import agent
from call_functions import enabled_tools


class SDKTests(unittest.TestCase):
    def test_round_trip(self):
        requests = []

        def reply(request):
            requests.append(json.loads(request.content))
            if len(requests) == 1:
                part = {"functionCall": {"name": "get_files_info", "args": {}}}
            else:
                part = {"text": "Done"}
            return httpx.Response(
                200, json={"candidates": [{"content": {"role": "model", "parts": [part]}}]}
            )

        transport = httpx.MockTransport(reply)
        with (
            httpx.Client(transport=transport) as http,
            patch("google.genai._api_client.SyncHttpxClient", return_value=http),
            patch("google.genai._api_client.AsyncHttpxClient"),
        ):
            client = genai.Client(api_key="offline-placeholder")
            answer = agent(
                client.models.generate_content, "test-model", "List files", enabled_tools()
            )
        self.assertEqual(answer, "Done")
        self.assertEqual(len(requests), 2)
        result = requests[1]["contents"][-1]["parts"][0]["functionResponse"]
        self.assertEqual(result["name"], "get_files_info")
        self.assertIn("result", result["response"])
