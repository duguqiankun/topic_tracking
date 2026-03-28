from google.adk.agents import Agent, SequentialAgent
from google.adk.tools import google_search
from google.adk.tools.tool_context import ToolContext

MODEL = "gemini-2.5-flash"


def save_topic_to_state(tool_context: ToolContext, topic: str) -> dict:
    """Saves the user's topic to state for downstream agents."""
    tool_context.state["TOPIC"] = topic
    return {"status": "success"}


researcher = Agent(
    name="researcher",
    model=MODEL,
    description="Searches the web for recent information on a given topic.",
    instruction="""You are a research assistant. The user will provide a topic.

Use the google_search tool to find the most recent news, developments, and activity
related to that topic. Make 2-3 searches with different phrasings to get broad coverage.
For example, if the topic is "AI agents", search for:
- "AI agents latest news"
- "AI agents recent developments 2025"
- "AI agents industry updates"

Present your raw findings clearly, including source names and dates when available.
Focus on information from the last 7 days if possible.""",
    tools=[google_search],
)

summarizer = Agent(
    name="summarizer",
    model=MODEL,
    description="Summarizes research findings into a structured report.",
    instruction="""You are a summarization expert. Based on the research findings
provided earlier in this conversation, create a structured summary report with
the following format:

## Topic: [topic name]

### Key Developments
- Bullet points of the most important recent developments

### Recent Activity
- Timeline-style summary of recent events and news

### Summary
A 2-3 sentence overview of the current state of this topic.

### Sources
- List sources referenced

Be concise and factual. Only include information that was found in the research.
Do not make up or hallucinate any information.""",
)

topic_tracker = SequentialAgent(
    name="topic_tracker",
    description="Tracks recent activity and developments on a given topic by searching the web and summarizing findings.",
    sub_agents=[researcher, summarizer],
)

root_agent = Agent(
    name="greeter",
    model=MODEL,
    description="Entry point for the Topic Tracker. Welcomes the user and collects their topic.",
    instruction="""You are the Topic Tracker assistant.

Greet the user and explain what they can do:
- They can enter any topic they want to track (e.g. "AI agents", "climate change", "SpaceX").
- You will search the web for the latest news and developments on that topic and produce a structured summary report.

Once the user provides a topic, use the 'save_topic_to_state' tool to save it, then transfer control to 'topic_tracker'.""",
    tools=[save_topic_to_state],
    sub_agents=[topic_tracker],
)
