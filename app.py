import json
import os
from typing import Literal

# pyrefly: ignore[missing-import]
import streamlit as st
# pyrefly: ignore[missing-import]
from dotenv import load_dotenv
# pyrefly: ignore[missing-import]
from google import genai
# pyrefly: ignore[missing-import]
from google.genai import types
# pyrefly: ignore[missing-import]
from pydantic import BaseModel, Field

load_dotenv()

MODEL_NAME = "gemini-3.5-flash-lite"
TEMPERATURE = 0.2

SYSTEM_INSTRUCTION = (
    "You are an expert technical tutor and study assistant. Analyze the provided "
    "lecture notes or technical text and extract accurate, well-structured study "
    "insights strictly grounded in the source material. Follow the JSON schema "
    "constraints precisely: provide a concise 2-3 sentence summary, 4 to 6 key "
    "concepts, and 3 conceptual review questions."
)

SAMPLE_ZENER_TEXT = (
    "A Zener diode is a heavily doped semiconductor p-n junction diode engineered to "
    "operate reliably in the reverse-breakdown region without suffering damage. Unlike "
    "a standard diode that blocks current in reverse bias until destructive breakdown "
    "occurs, a Zener diode is designed with a sharp, predictable breakdown threshold "
    "known as the Zener voltage (Vz). When reverse-biased below Vz, only negligible "
    "leakage current flows; once the applied reverse voltage reaches Vz, current "
    "increases rapidly while the voltage across the diode remains nearly constant. "
    "Two physical mechanisms govern this behavior: the Zener effect (quantum tunneling "
    "across a narrow depletion layer, dominant below ~5.6 V) and avalanche breakdown "
    "(impact ionization, dominant above ~5.6 V). Paired with a series current-limiting "
    "resistor, Zener diodes are widely used as shunt voltage regulators, voltage "
    "references, and overvoltage protection clamps."
)


class NoteAnalysis(BaseModel):
    """Structured schema enforced on the Gemini model response."""

    title: str = Field(description="A concise, descriptive title for the notes")
    difficulty_level: Literal["Beginner", "Intermediate", "Advanced"] = Field(
        description="Estimated technical difficulty of the content"
    )
    summary: str = Field(
        description="A clear 2-3 sentence executive summary grounded in the text"
    )
    key_concepts: list[str] = Field(
        description="4 to 6 core concepts, principles, or formulas covered in the text"
    )
    practice_questions: list[str] = Field(
        description="3 conceptual review questions to test comprehension"
    )


def analyze_notes(raw_text: str, api_key: str) -> tuple[NoteAnalysis, dict]:
    """Call Gemini with structured prompting and return validated analysis and JSON."""
    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=(
            "Analyze the following lecture notes or technical text and extract "
            f"structured study insights:\n\n{raw_text}"
        ),
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION,
            temperature=TEMPERATURE,
            response_mime_type="application/json",
            response_schema=NoteAnalysis,
        ),
    )

    if not response.text:
        raise ValueError("The model returned an empty response.")

    raw_data = json.loads(response.text)
    analysis = NoteAnalysis.model_validate(raw_data)
    return analysis, raw_data


def load_sample_text() -> None:
    """Populate the note input text area with the sample Zener diode paragraph."""
    st.session_state["raw_text_input"] = SAMPLE_ZENER_TEXT


def render_analysis(analysis: NoteAnalysis, raw_data: dict) -> None:
    """Render the validated NoteAnalysis fields in structured Streamlit cards."""
    st.divider()

    with st.container(border=True):
        title_col, level_col = st.columns([3, 1])
        with title_col:
            st.subheader(analysis.title)
        with level_col:
            st.metric("Difficulty", analysis.difficulty_level)

        st.markdown("#### Summary")
        st.info(analysis.summary)

    concepts_col, questions_col = st.columns(2)
    with concepts_col:
        with st.container(border=True):
            st.markdown("#### Key Concepts")
            for concept in analysis.key_concepts:
                st.markdown(f"- {concept}")

    with questions_col:
        with st.container(border=True):
            st.markdown("#### Conceptual Review Questions")
            for idx, question in enumerate(analysis.practice_questions, start=1):
                st.markdown(f"**{idx}.** {question}")

    with st.expander("View Raw Structured JSON Output"):
        st.json(raw_data)


def main() -> None:
    """Configure and render the AI Study & Technical Note Analyzer Streamlit app."""
    st.set_page_config(
        page_title="AI Study & Technical Note Analyzer",
        page_icon="📘",
        layout="centered",
    )

    if "raw_text_input" not in st.session_state:
        st.session_state["raw_text_input"] = ""

    st.title("AI Study & Technical Note Analyzer")
    st.markdown(
        "Transform raw lecture notes or dense technical prose into structured study "
        "guides. This app uses **structured prompting** and **Pydantic JSON schema "
        "enforcement** with Gemini to guarantee consistent, machine-readable outputs."
    )

    env_api_key = os.getenv("GEMINI_API_KEY", "")
    with st.sidebar:
        st.header("Configuration")
        api_key = st.text_input(
            "Gemini API Key",
            type="password",
            value=env_api_key,
            placeholder="Enter your Gemini API key",
            help="Loaded automatically from .env if present; enter a key here to override it.",
        )
        if env_api_key and api_key == env_api_key:
            st.caption("Using `GEMINI_API_KEY` loaded from `.env`.")
        st.markdown("[Get an API key from Google AI Studio](https://aistudio.google.com/)")

    st.text_area(
        "Paste raw lecture notes or technical text:",
        key="raw_text_input",
        height=200,
        placeholder=(
            "Paste lecture notes, textbook excerpts, or documentation here, or click "
            "'Load Sample Text' below..."
        ),
    )

    btn_col1, btn_col2 = st.columns([1, 2])
    with btn_col1:
        st.button(
            "Load Sample Text",
            on_click=load_sample_text,
            use_container_width=True,
        )
    with btn_col2:
        analyze_clicked = st.button(
            "Analyze & Structure",
            type="primary",
            use_container_width=True,
        )

    if analyze_clicked:
        raw_text = st.session_state["raw_text_input"].strip()
        if not api_key.strip():
            st.error("Please provide a Gemini API key in the sidebar or `.env` file.")
        elif not raw_text:
            st.warning("Please paste some text or click 'Load Sample Text' before analyzing.")
        else:
            with st.spinner("Analyzing notes and enforcing structured JSON output..."):
                try:
                    analysis, raw_data = analyze_notes(raw_text, api_key.strip())
                    render_analysis(analysis, raw_data)
                except Exception as exc:
                    st.error(f"Analysis failed: {exc}")


if __name__ == "__main__":
    main()
