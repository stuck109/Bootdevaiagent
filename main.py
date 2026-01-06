import os
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from functions.invoke_tool import available_functions, invoke_tool

def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key == None:
        raise RuntimeError("invalid api key")

    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    # Now we can access `args.user_prompt`
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    client = genai.Client(api_key=api_key)
    for _ in range(20):
        response = client.models.generate_content(
        model = 'gemini-2.5-flash',
        contents = messages,
        config = types.GenerateContentConfig(
            tools = available_functions,
            system_instruction=system_prompt,
        ),
        )
        if response.usage_metadata == None:
            raise RuntimeError("API call failed")
        if args.verbose:
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
        
        if response.candidates != None:
            for cand in response.candidates:
                messages.append(cand.content)

        if not response.function_calls:
            print("Response:")
            print(response.text)
            return
        
        function_responses = []
        for function_call in response.function_calls:
            result = invoke_tool(function_call, args.verbose)
    
            if (not result.parts 
                or not result.parts[0].function_response 
                or not result.parts[0].function_response.response):
                raise RuntimeError(f"Empty function response for {function_call.name}")

            if args.verbose:
                print(f"-> {result.parts[0].function_response.response}")

            function_responses.append(result.parts[0])

        messages.append(types.Content(role="user", parts= function_responses))

    print("Maximum iterations reached without a final response")
    import sys
    sys.exit(1)
    
if __name__ == "__main__":
    main()
