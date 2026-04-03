import os
from dotenv import load_dotenv
from google import genai
import argparse
from google.genai import types
from prompts import *
from call_functions import *


load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

client = genai.Client(api_key=api_key)

parser = argparse.ArgumentParser(description="Chatbot")

parser.add_argument("user_prompt", type=str, help="User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")


args = parser.parse_args()


messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]


def main():
    for _ in range(20):
        if not api_key:
            raise RuntimeError("key not found")

    

        response = client.models.generate_content(
            model=model_name,
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions],
                system_instruction=system_prompt,
                temperature=0,
                ),
        )
        if response.candidates:
            for candidate in response.candidates:
                messages.append(candidate.content)
        
        if not response.usage_metadata:
            raise RuntimeError("no usage metadata found")
        
        if args.verbose:
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
            print(f"Total tokens: {response.usage_metadata.total_token_count}")
            

        if response.function_calls:
            f_results = []
            for function_call in response.function_calls:
                function_call_result = call_function(function_call, args.verbose)
                if not function_call_result.parts:
                    raise Exception("function_call_result.parts is empty")
                if not function_call_result.parts[0].function_response:
                    raise Exception("function_call_result.parts[0].function_response is empty")
                if not function_call_result.parts[0].function_response.response:
                    raise Exception("function_call_result.parts[0].function_response.response is empty")
                f_results.append(function_call_result.parts[0])
                if args.verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
                
            messages.append(types.Content(role="user", parts=f_results))
        if not response.function_calls:
            print(f"\n{response.text}")
            return
    print(f"\nresponse limit reached")
    raise SystemExit(1)



if __name__ == "__main__":
    main()

    