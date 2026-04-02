import os
from dotenv import load_dotenv
from google import genai
import argparse
from google.genai import types


load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

client = genai.Client(api_key=api_key)

parser = argparse.ArgumentParser(description="Chatbot")

parser.add_argument("user_prompt", type=str, help="User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")


args = parser.parse_args()


messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]


def main():
    print("Hello from ai-agent!")

    
    if not api_key:
        raise RuntimeError("key not found")

    response = client.models.generate_content(
        model="gemini-2.5-flash", contents=messages
    )
    
    if not response.usage_metadata:
        raise RuntimeError("no usage metadata found")
    
    if args.verbose:
        print(f"User prompt: {args.user_prompt}")
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
        print(f"Total tokens: {response.usage_metadata.total_token_count}")



    print(f"\n{response.text}")


if __name__ == "__main__":
    main()

    