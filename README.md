# 🎙️ MeetSynthAI - Meeting Intelligence Agent

An autonomous, production-grade AI Agent built with **LangGraph** and **Streamlit** that transforms raw meeting audio or text transcripts into structured, highly accurate markdown reports.

## ✨ Features

- **Fast & Efficient Extraction**: Uses OpenAI's `with_structured_output` to extract summaries, participants, decisions, action items, and open questions in a single LLM pass, drastically reducing latency and token costs.
- **Self-Reflection Loop**: Features an autonomous "Self-Healing" Evaluation Node. The agent reviews its own generated report against the original transcript. If hallucinations or omissions are detected, it automatically loops back to correct its mistakes before presenting the final result.
- **Audio Support**: Seamlessly integrates with the OpenAI Whisper API to handle `.mp3`, `.wav`, and `.m4a` files without requiring heavy local GPU setups.
- **Tracing & Debugging**: Native integration with LangSmith for deep observability and execution logging.
- **Modern UI**: A clean, intuitive web interface built with Streamlit.

## 🏗️ Architecture

The application is orchestrated using **LangGraph**, ensuring a robust state-machine flow with conditional routing and self-correction loops.

![LangGraph Architecture](graph.png)

1. **Input Validation**: Checks file type and format.
2. **Speech-to-Text**: Converts audio to text using Whisper API (skipped if input is already text).
3. **Unified Extraction**: A single LLM pass extracts all required structured data.
4. **Markdown Generator**: Formats the extracted JSON data into a clean Markdown report.
5. **Report Evaluation**: A QA agent evaluates the report. If the report fails the quality check, the graph **loops back** to the Extraction node with specific feedback.

## 🚀 Getting Started

### Prerequisites

- Python 3.10+
- [uv](https://github.com/astral-sh/uv) (Extremely fast Python package installer and resolver)

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/MeetSynthAI.git
   cd MeetSynthAI
   ```

2. **Install dependencies using uv:**
   ```bash
   uv sync
   ```

3. **Environment Setup:**
   Copy the example environment file and fill in your API keys.
   ```bash
   cp .env.example .env
   ```
   *Required variables:*
   - `OPENAI_API_KEY`: For LLM extraction and Whisper STT.
   - `LANGCHAIN_TRACING_V2` & `LANGCHAIN_API_KEY`: For LangSmith observability.

### Running the App

Start the Streamlit user interface:

```bash
uv run streamlit run src/ui/app.py
```

Upload a transcript or audio file, and the agent will automatically process the meeting and allow you to download the finalized Markdown report!

## 🧪 Testing

The project includes automated unit tests to verify the graph logic and schemas. Run them with:

```bash
PYTHONPATH=. uv run pytest
```

---

## 🗺️ Roadmap & Future Evolutions

As we scale this project towards an enterprise-grade agent, the following features are planned for future iterations:

- [ ] **Real-time Streaming UX**: Update Streamlit to stream LangGraph node events (e.g., "Extracting...", "Evaluating...") directly to the UI instead of a static spinner.
- [ ] **Interactive Q&A Chat**: Add a conversational interface allowing users to ask specific questions about the meeting after the report is generated.
- [ ] **Cross-Meeting Intelligence (RAG)**: Implement a Vector Database (like Chroma or Pinecone) to persist meetings, enabling the agent to answer questions across historical data (e.g., "What were the marketing budget decisions over the last 3 meetings?").
- [ ] **External Integrations**: Automatically sync extracted *Action Items* to task management tools like Jira, Notion, or Trello via webhooks.
- [ ] **Map-Reduce for Massive Contexts**: Implement chunking and iterative parallel extraction to handle 4+ hour meetings without hitting context window degradation (Lost in the Middle).
- [ ] **Speaker Diarization**: Integrate AssemblyAI or Deepgram to accurately identify distinct speakers (Speaker A, Speaker B) rather than relying solely on the LLM's context heuristics.
