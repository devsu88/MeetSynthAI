# 🎙️ MeetSynthAI - Meeting Intelligence Agent

An AI agent built with **LangGraph** and **Streamlit** that transforms raw meeting audio or text transcripts into structured, highly accurate markdown reports.

## ✨ Features

- **Fast & Efficient Extraction**: Uses LangChain's `with_structured_output` (Pydantic schema) to extract summaries, participants, decisions, action items, and open questions in a single LLM pass, drastically reducing latency and token costs.
- **Self-Reflection Loop**: Features an autonomous "Self-Healing" Evaluation Node. The agent reviews its own generated report against the original transcript. If hallucinations or omissions are detected, it automatically loops back to correct its mistakes before presenting the final result.
- **Audio Support**: Transcribes `.mp3`, `.wav` and `.m4a` files with the OpenAI Whisper API, so no local GPU is needed.
- **Tracing & Debugging**: Native integration with LangSmith for deep observability and execution logging.
- **Simple UI**: A Streamlit web interface to upload a file and download the report.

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

- Python 3.12+
- [uv](https://github.com/astral-sh/uv) (Extremely fast Python package installer and resolver)

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/devsu88/MeetSynthAI.git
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
   *Variables:*
   - `OPENAI_API_KEY` (required): LLM extraction and evaluation, and Whisper speech-to-text.
   - `OPENAI_MODEL` (optional): chat model for extraction and evaluation. Default `gpt-4o-mini`.
   - `TEMPERATURE` (optional): sampling temperature. Default `0.0`.
   - `LANGCHAIN_TRACING_V2`, `LANGCHAIN_API_KEY` & `LANGCHAIN_PROJECT` (optional): LangSmith observability.

### Running the App

Start the Streamlit user interface:

```bash
uv run streamlit run src/ui/app.py
```

Upload a transcript or audio file, and the agent will automatically process the meeting and allow you to download the finalized Markdown report!

Try it with the included transcript: `samples/transcript.txt`.

## Example output

The report generated from `samples/transcript.txt` (a county commission meeting) is in [`docs/example-report.md`](docs/example-report.md):
executive summary, key discussion points, participants, decisions, action items and open questions. The agent's own
evaluation scored it 9/10 on the first pass, so no retry was needed.

## Key decisions

- **One extraction call, not a chain of them.** A single structured-output pass fills the whole report schema, which keeps latency and token cost low.
- **The agent checks its own work.** A second LLM call compares the report with the transcript and returns a score and feedback. On failure the graph loops back to extraction with that feedback, at most twice, so a bad report cannot loop forever.
- **Routing is plain code.** The graph's decisions (audio or text, stop on error, retry or finish) are small pure functions, tested without any LLM.

## Limitations

- The self-evaluation is another LLM judging the report: it can miss errors, and it costs one extra call per pass.
- Long meetings are sent in a single prompt, so very long transcripts can hit the model's context limit (see the roadmap).
- No speaker diarization: speaker names come from the transcript text, not from the audio.
- Whisper audio uploads are limited by the OpenAI API file-size limit.

## 🧪 Testing

The project includes automated tests for the graph logic, the retry loop and the schemas. Run them with:

```bash
uv run pytest
```

The tests replace the LLM with a scripted fake, so they need no API key. They cover the routing functions, the Markdown generator, input validation, and the full graph including the retry-with-feedback loop. CI runs lint and tests on every push.

---

## 🗺️ Roadmap & Future Evolutions

As we scale this project towards an enterprise-grade agent, the following features are planned for future iterations:

- [ ] **Real-time Streaming UX**: Update Streamlit to stream LangGraph node events (e.g., "Extracting...", "Evaluating...") directly to the UI instead of a static spinner.
- [ ] **Interactive Q&A Chat**: Add a conversational interface allowing users to ask specific questions about the meeting after the report is generated.
- [ ] **Cross-Meeting Intelligence (RAG)**: Implement a Vector Database (like Chroma or Pinecone) to persist meetings, enabling the agent to answer questions across historical data (e.g., "What were the marketing budget decisions over the last 3 meetings?").
- [ ] **External Integrations**: Automatically sync extracted *Action Items* to task management tools like Jira, Notion, or Trello via webhooks.
- [ ] **Map-Reduce for Massive Contexts**: Implement chunking and iterative parallel extraction to handle 4+ hour meetings without hitting context window degradation (Lost in the Middle).
- [ ] **Speaker Diarization**: Integrate AssemblyAI or Deepgram to accurately identify distinct speakers (Speaker A, Speaker B) rather than relying solely on the LLM's context heuristics.
