# Q-A Analyzer

A tool for analyzing question-and-answer interactions using LLMs — extracting insights, identifying knowledge gaps, and generating study recommendations from technical Q&A datasets.

---

## What It Does

| Feature | Description |
|---------|-------------|
| **Q&A Ingestion** | Load question-answer pairs from JSON, CSV, or text files |
| **Answer Quality Scoring** | Uses LLM to score answers based: correctness, completeness, clarity, depth |
| **Knowledge Gap Detection** | Identifies unanswered questions, missing concepts, follow-up needs |
| **Answer Classification** | Categorizes answers: factual, explanatory, code, tutorial, troubleshooting |
| **Insight Extraction** | Pulls key insights, patterns, common mistakes, best practices |
| **Study Plan Generation** | Recommends learning paths based on gap analysis |

---

## Quick Start

### Prerequisites

```bash
# 1. Install Ollama (free, local LLM)
ollama serve

# 2. Pull required model
ollama pull llama3.2:3b
```

### Install

```bash
cd q-a-analyzer
uv sync
```

### Configure

```bash
# Copy and edit .env
cp .env.example .env
```

**.env** — Configuration for LLM provider:

```bash
# PRIMARY: Ollama only (free, local, private)
USE_PAID_API=false

# FALLBACK: Enable paid APIs when Ollama fails
USE_PAID_API=true
GOOGLE_API_KEY=your_key_here
```

---

## Usage

### 1. Ingest Q&A Data

```bash
# From JSON file
uv run api run questions.json

# From CSV file
uv run api run questions.csv --format csv

# From text file (one Q/A per block)
uv run api run questions.txt --block-separator "---"
```

### 2. Analyze Quality

```bash
# Basic analysis
uv run api analyze questions.json --output analysis.json

# With LLM fallback enabled
USE_PAID_API=true uv run api analyze questions.json --output analysis.json
```

### 3. Generate Study Recommendations

```bash
uv run api recommend questions.json --output study-plan.json
```

---

## CLI Commands

| Command | Description |
|---------|-------------|
| `api ingest <file>` | Load Q&A data from JSON/CSV/text |
| `api analyze <file>` | Run LLM-powered quality analysis |
| `api recommend <file>` | Generate study recommendations based on gaps |
| `api list` | List loaded Q&A entries |
| `api --help` | Show all options |

### `analyze` Options

| Option | Short | Description |
|--------|-------|-------------|
| `--output` | `-o` | Output file path (JSON) |
| `--model` | None | Force specific LLM model |
| `--concurrent` | None | Max concurrent LLM calls |

### `recommend` Options

| Option | Short | Description |
|--------|-------|-------------|
| `--depth` | None | Depth of gap analysis (shallow, medium, deep) |
| `--format` | None | Output format (json, markdown, txt) |

---

## Data Format

### JSON (`questions.json`)

```json
[
  {
    "id": "q1",
    "question": "How do I reverse a string in Python?",
    "answer": "Use slicing: s[::-1]",
    "category": "programming",
    "difficulty": "beginner"
  },
  {
    "id": "q2",
    "question": "Explain the difference between threading and multiprocessing",
    "answer": "Threading is for I/O-bound, multiprocessing for CPU-bound",
    "category": "concurrency",
    "difficulty": "intermediate"
  }
]
```

### CSV (`questions.csv`)

```csv
id,question,answer,category,difficulty
q1,"How do I reverse a string in Python?","Use slicing: s[::-1]",programming,beginner
q2,"Explain the difference between threading and multiprocessing","Threading is for I/O-bound, multiprocessing for CPU-bound",concurrency,intermediate
```

---

## Analysis Output

```json
{
  "total_questions": 2,
  "average_score": 8.5,
  "gap_analysis": {
    "unanswered": [],
    "low_clarity": ["q2"],   // answer could be clearer
    "missing_concepts": [], // no concepts missing
    "recommendations": [
      "Add real-world examples to q2",
      "Provide code snippets for q1"
    ]
  },
  "classification": {
    "programming": 1,
    "concurrency": 1
  },
  "difficulty_distribution": {
    "beginner": 1,
    "intermediate": 1
  }
}
```

---

## Week 1 Concepts Demonstrated

| Concept | Implementation |
|---------|----------------|
| **Environment config** | `.env` + `pydantic-settings` |
| **Multi-provider LLM** | OpenAI-compatible client (Ollama + fallback) |
| **Structured JSON** | Pydantic models for QA, analysis, recommendations |
| **File I/O** | JSON, CSV, text parsing with configurable delimiters |
| **CLI** | Typer + Rich for beautiful terminal output |
| **Modular package** | `src/` layout, clean separation of concerns |
| **Testing** | Pytest with mocked LLM calls |

---

### Project Structure

```
q-a-analyzer/
├── .env                    # Config (gitignored)
├── .gitignore
├── pyproject.toml
├── README.md
├── src/
│   └── q_a_analyzer/       # Package (importable)
│       ├── __init__.py
│       ├── cli.py          # Typer + Rich CLI
│       ├── config.py       # Pydantic Settings from .env
│       ├── analyzer.py     # Core QA analysis logic
│       ├── models.py       # Pydantic models
│       └── reporter.py     # Analysis report generation
├── tests/                  # Test suite (parallel to src/)
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_models.py
│   ├── test_cli.py
│   └── test_analyzer.py
└── data/                   # Sample datasets (optional)
    ├── questions.json
    └── questions.csv
```

---

### Testing

```bash
# Unit tests (mocked LLM, fast)
uv run pytest tests/ -v

# Run all tests
uv run pytest tests/ --cov=q_a_analyzer --cov-report=term-missing
```

---

### Extending

| Feature | How |
|---------|-----|
| **New question type** | Add to `models.py` `Question` dataclass, update `analyzer.py` |
| **Custom scoring rubric** | Modify `analyzer.py` `_score_answer()` method |
| **New output format** | Add `reporter.py` `generate_<format>()` method |
| **Different data source** | Update `cli.py` `ingest_*` methods |
| **Custom LLM prompts** | Update `analyzer.py` system prompts |

---

### License

MIT License — feel free to use, modify, and distribute.

---

### Acknowledgments

Built as part of the **LLM Engineering** course Week 1 community contributions. Inspired by the need to systematically analyze technical Q&A interactions and generate targeted learning recommendations.

---

## Usage Example

```bash
# 1. Ingest questions
uv run api ingest questions.json

# 2. Run analysis
uv run api analyze questions.json -o analysis.json

# 3. Get study recommendations
uv run api recommend questions.json -o study-plan.json --depth deep

# 4. View results
cat analysis.json
cat study-plan.json
```
<tool_call>