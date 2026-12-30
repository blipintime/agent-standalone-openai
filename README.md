# OpenAI question agent

This Python CLI sends a question to the OpenAI Responses API and prints the answer to standard output.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Set `OPENAI_API_KEY` in your shell using a key from the [OpenAI Console](https://platform.openai.com/api-keys), then run:

```sh
python agent.py "Why does the Moon have phases?"
```

The default model is `gpt-6.1-terra`. Set `OPENAI_MODEL` or pass `--model MODEL_ID` to choose another OpenAI model. Each invocation starts a new conversation.

For sky-color questions, OpenAI is instructed to call the local `get_sky_color`
tool before answering. The tool supplies general facts about sky color under
different conditions.

```sh
python agent.py "Why does the sky turn red at sunset?"
```

## Live evals

```sh
python agent.py --eval
```

This runs four cases through the same OpenAI Responses API and local tool as
the question command. It checks which tool OpenAI calls and whether OpenAI
returns a complete text answer. Each case prints a pass or fail, and any
failure gives the command a nonzero exit status. The checks cover routing
and answer completion. They do not grade the answer's factual accuracy.
Live requests use your API key and incur normal API charges.
