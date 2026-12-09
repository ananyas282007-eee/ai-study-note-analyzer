# AI Study & Technical Note Analyzer

A Streamlit web application that transforms raw lecture notes and technical prose into structured study materials using the Google GenAI SDK (`gemini-3.5-flash-lite`) with Pydantic JSON schema enforcement.

## Project Architecture

```text
T1 Project/
├── app.py              # Streamlit UI, Gemini API integration, and Pydantic schema
├── requirements.txt    # Python package dependencies
├── .env.example        # Template environment file showing GEMINI_API_KEY
├── .env                # Local environment secrets (ignored by git)
├── .gitignore          # Excludes .env and __pycache__/
└── README.md           # Project documentation
```

### Component Flow

1. **Environment & Key Management (`python-dotenv` + Streamlit Sidebar)**:
   - On startup, `dotenv.load_dotenv()` loads `GEMINI_API_KEY` from `.env` into the process environment.
   - The sidebar provides a password-masked `st.text_input` pre-populated with the `.env` value so users can inspect/override the API key at runtime.
2. **Input & Sample Loader (`app.py`)**:
   - A 200px-tall `st.text_area` accepts raw lecture notes or technical text.
   - A **Load Sample Text** button populates the input via a Streamlit `on_click` session-state callback with an introductory paragraph about Zener diodes.
3. **Structured Analysis (`google-genai` + `pydantic`)**:
   - Clicking **Analyze & Structure** invokes `genai.Client(api_key=...).models.generate_content(...)` targeting `gemini-3.5-flash-lite`.
   - The response is parsed and validated against the `NoteAnalysis` Pydantic model before rendering structured UI cards and an expandable raw JSON view.

## Structured Prompting & JSON Schema Enforcement

Rather than asking the LLM for free-form markdown and hoping formatting remains consistent, this app combines two reliability mechanisms:

- **System Instruction & Low Temperature (`temperature=0.2`)**: Constrains the model to act as an expert technical tutor, stay grounded strictly in the provided text, and produce deterministic outputs.
- **Native JSON Schema Enforcement (`response_mime_type="application/json"`, `response_schema=NoteAnalysis`)**: Passes the `NoteAnalysis` Pydantic model directly to `types.GenerateContentConfig`. Gemini constrains token generation to match the schema fields and types:
  - `title` (`str`): Concise, descriptive title.
  - `difficulty_level` (`Literal["Beginner", "Intermediate", "Advanced"]`): Enumerated difficulty classification.
  - `summary` (`str`): 2–3 sentence executive summary.
  - `key_concepts` (`list[str]`): 4–6 core concepts or formulas.
  - `practice_questions` (`list[str]`): 3 conceptual review questions.

## Setup Instructions

1. **Create and configure `.env`** (if not already present):
   ```bash
   cp .env.example .env
   ```
   Replace the value in `.env` with your Google AI Studio Gemini API key if needed.

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the Streamlit application**:
   ```bash
   streamlit run app.py
   ```

