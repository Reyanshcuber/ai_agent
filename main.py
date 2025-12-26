import os
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types

from prompts import system_prompt
from functions.get_files_info import (
    schema_get_files_info,
    schema_get_file_content,
    schema_run_python_file,
    schema_write_file,
)
from call_function import *  

load_dotenv()

api_key = os.environ.get("GEMINI_API_KEY")
if api_key is None:
    raise RuntimeError("no api key")

client = genai.Client(api_key=api_key)

available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_run_python_file,
        schema_write_file,
    ],
)

def main():
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    max_iters = 20
    for iteration in range(max_iters):
        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=messages,
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt,
                    tools=[available_functions],
                ),
            )
        except Exception as e:
            print(f"Error calling model: {e}")
            break

        # Add all candidates' content to the conversation messages
        candidates = getattr(response, "candidates", []) or []
        for cand in candidates:
            if getattr(cand, "content", None):
                messages.append(cand.content)

        # If the model requested tools, call them and attach their responses
        function_calls = getattr(response, "function_calls", []) or []
        if function_calls:
            function_results = []
            for function_call in function_calls:
                function_call_result = call_function(function_call, verbose=args.verbose)

                if not function_call_result.parts:
                    raise RuntimeError("Function call returned no parts")

                function_response = function_call_result.parts[0].function_response
                if function_response is None:
                    raise RuntimeError("Missing function_response")

                response_payload = function_response.response
                if response_payload is None:
                    raise RuntimeError("Missing function response payload")

                # collect the Part returned by the tool
                function_results.append(function_call_result.parts[0])

                if args.verbose:
                    print(f"-> {response_payload}")

            # Convert the list of tool Parts into a single user-role message
            messages.append(types.Content(role="user", parts=function_results))
            # continue the loop so the model can act on tool results
            continue

        # No function calls; if model produced final text, print and finish
        if getattr(response, "text", None):
            print(response.text)
            break
    else:
        print("Reached maximum iterations without a final response")

if __name__ == "__main__":
    main()
