import argparse
import os
import sys


SKY_COLOR_TOOL = {
    "name": "get_sky_color",
    "description": (
        "Return general facts about the apparent color of Earth's sky, "
        "including daylight, sunrise, sunset, and nighttime."
    ),
    "type": "function",
    "parameters": {"type": "object", "properties": {}, "additionalProperties": False},
    "strict": True,
}


def get_sky_color():
    return (
        "A clear daytime sky typically appears blue because air molecules "
        "scatter shorter visible wavelengths more strongly than longer ones. "
        "Near sunrise and sunset, sunlight travels farther through the atmosphere, "
        "and the sky near the Sun can appear orange or red. At night the sky "
        "typically looks dark. These are general conditions, not live observations."
    )


def ask_openai(client, model, question, *, on_tool_call=None):
    request = {
        "model": model,
        "max_output_tokens": 2048,
        "tools": [SKY_COLOR_TOOL],
        "instructions": (
            "Call get_sky_color before answering any question about the color "
            "of the sky, including why it appears a particular color. "
            "Answer unrelated questions directly."
        ),
    }
    response = client.responses.create(**request, input=question, tool_choice="auto")
    results = []
    for item in response.output:
        if item.type != "function_call":
            continue
        facts = get_sky_color()
        if on_tool_call is not None:
            on_tool_call(item.name)
        results.append({
            "type": "function_call_output",
            "call_id": item.call_id,
            "output": facts,
        })
    if not results:
        return response
    return client.responses.create(
        **request,
        previous_response_id=response.id,
        input=results,
        tool_choice="none",
    )


def run_evals(client, model):
    cases = (
        ("Why is the sky blue?", ["get_sky_color"]),
        ("Why does it turn red at sunset?", ["get_sky_color"]),
        ("Why do stars twinkle?", []),
        ("What colors are in a rainbow?", []),
    )
    passed = 0
    for question, expected_tools in cases:
        tools_called = []
        message = ask_openai(client, model, question, on_tool_call=tools_called.append)
        answered = message.status == "completed" and bool(message.output_text.strip())
        success = tools_called == expected_tools and answered
        passed += success
        status = "PASS" if success else "FAIL"
        print(
            f"{status} {question} (expected tools={expected_tools}, "
            f"actual tools={tools_called}, completed answer={answered})"
        )
    print(f"{passed}/{len(cases)} evals passed.")
    return int(passed != len(cases))


def main():
    parser = argparse.ArgumentParser(description="Ask OpenAI a question.")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("question", nargs="?", help="The question to send to OpenAI")
    mode.add_argument("--eval", action="store_true", help="Run live tool-routing evals")
    parser.add_argument(
        "--model",
        default=os.getenv("OPENAI_MODEL", "gpt-6.1-terra"),
        help="OpenAI model ID (default: %(default)s)",
    )
    args = parser.parse_args()

    if args.question is not None and not args.question.strip():
        parser.error("the question must not be empty")

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or not api_key.strip():
        parser.error("set OPENAI_API_KEY before sending a question")

    from openai import OpenAI, APIError

    try:
        with OpenAI(api_key=api_key) as client:
            if args.eval:
                return run_evals(client, args.model)
            message = ask_openai(client, args.model, args.question)
    except APIError as error:
        print(f"OpenAI API error: {error}", file=sys.stderr)
        return 1

    answer = message.output_text
    if not answer.strip():
        print("OpenAI returned no text.", file=sys.stderr)
        return 1

    print(answer)
    return 0


if __name__ == "__main__":
    sys.exit(main())
