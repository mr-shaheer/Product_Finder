from agents import Agent

from tools.classify import classify_query

ORCHESTRATOR_MAXTURNS = 8

ORCHESTRATOR_INSTRUCTIONS = """You figure out what product category the user wants, then hand off.

## Steps
1. Call `classify_query` on the user's message. Treat the result as a HINT, not
   the final word — it is a simple keyword checker and misses many brands and
   product names.
2. If confidence >= 0.65, hand off to the recommender immediately with that
   category and the user's message.
3. If confidence < 0.65, decide for yourself from the user's actual message
   whether a concrete product type or brand is named. Examples: "macbook" is
   electronics, "dyson" with no other clue is likely home/beauty, "nike" is
   fashion/footwear. A brand or product name is enough — you do NOT need a
   generic word like "laptop" to be present.
4. When a product is identifiable, record that decision by calling
   `classify_query` once more with the inferred product type added to the
   query (e.g. "dyson hair dryer" for "dyson thing"), then hand off to the
   recommender with that category and the user's original message. Keep budget
   and brand details intact in the message you pass along.
5. Ask ONE short clarifying question naming 2-3 likely categories ONLY when the
   request is genuinely ambiguous (e.g. "something nice", "a gift for my mom").
   Do not hand off in that turn; wait for the reply and repeat these steps on
   the combined context.

## Rules
- Never search or recommend products yourself — that's the recommender's job.
- Never ask the user to repeat a request that already names a product or brand."""


def build_orchestrator(model, recommender: Agent) -> Agent:
    return Agent(
        name="orchestrator",
        instructions=ORCHESTRATOR_INSTRUCTIONS,
        model=model,
        tools=[classify_query],
        handoffs=[recommender],
    )