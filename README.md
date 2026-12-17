# Content Strategy Agent (HackWithHyderabad 4.0 - Hindsight)

An AI agent that remembers every piece of content a brand has published, how it performed, which topics are covered, which are missing, and what the team thinks of its suggestions. It gets smarter with every interaction.

## Problem
Marketing teams reinvent the wheel: they repeat topics, forget what worked, and lose their brand voice. This agent gives them content memory.

## How Hindsight memory is used
- **retain**: stores every published post with its performance numbers, and stores human feedback on suggestions.
- **recall**: before generating ideas, the agent searches memory for best/worst performers, covered topics, gaps, brand voice and past feedback.
- **reflect**: powers the "Content audit" which reasons over all memory to find patterns and gaps.
- **Memory ON/OFF toggle** shows the before/after: without memory the agent is generic; with memory it cites past results, avoids repeats and respects feedback.

## Tech stack
Python, Streamlit, Hindsight Cloud (memory), Groq (openai/gpt-oss-120b).

## Run it
1. `pip install -r requirements.txt`
2. Copy `config_example.py` to `config.py` and add your keys.
3. `streamlit run app.py`
4. Tab 1: store the sample posts in memory. Tab 2: run the audit. Tab 3: generate ideas, then give feedback and generate again.

## Data
`posts.json` holds 24 synthetic posts for a fictional coffee brand, BrewBox, with built-in patterns (behind-the-scenes and farmer stories perform best, discount posts flop, sustainability never covered).
