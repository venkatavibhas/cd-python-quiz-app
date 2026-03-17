## Python Quiz App (Flask + qwen3-vl:235b-cloud)

This is a small Flask web application that presents a short quiz on beginner-level Python concepts, scores the results, and uses the `qwen3-vl:235b-cloud` model (served via Ollama) to provide per-question feedback.

### Features

- **Beginner Python quiz**: Around 8 curated questions that cover basic syntax, data types, control flow, and functions.
- **Skip support**: You can skip any question; skips are reflected in the final results.
- **Scoring**: The results page shows your score both as a percentage and as `correct / total`.
- **AI feedback per question**: For each question, the app calls the `qwen3-vl:235b-cloud` model to generate helpful, beginner-friendly feedback comparing your answer with an ideal solution.
- **Modern UI**: A minimal single-page layout with responsive styling, optimized for quick practice.

### Requirements

- Python 3.10+ (recommended)
- [Ollama](https://ollama.com/) running locally
- The `qwen3-vl:235b-cloud` model pulled into Ollama

Install Python dependencies:

```bash
pip install -r requirements.txt
```

### Running the app

1. **Ensure Ollama is running**, and that the `qwen3-vl:235b-cloud` model is available. For example:

   ```bash
   ollama pull qwen3-vl:235b-cloud
   ```

2. **Set optional environment variables** (recommended for production-like use):

   - `FLASK_SECRET_KEY`: Secret key for Flask sessions.
   - `OLLAMA_BASE_URL`: Base URL for the Ollama server if not `http://localhost:11434`.

3. **Start the Flask development server**:

   ```bash
   python app.py
   ```

4. Open your browser at `http://127.0.0.1:5000/` and work through the quiz.

### How the AI integration works

- When you submit or skip a question, the app:
  - Stores your answer (or marks it as skipped).
  - Calls Ollama's HTTP API at `OLLAMA_BASE_URL` (default `http://localhost:11434`) on the `/api/chat` endpoint.
  - Sends the question prompt, the ideal answer, and (if present) your answer to the `qwen3-vl:235b-cloud` model.
  - Displays the returned feedback alongside the question and ideal answer on the results page.

If the Ollama server is not reachable or there is an error, the app falls back to a short, generic message encouraging you to compare your answer with the ideal one.

### Files of interest

- `app.py` – Flask app, quiz flow, scoring, and Ollama integration.
- `templates/base.html` – Core layout and styling.
- `templates/question.html` – Question page with answer/skip controls.
- `templates/results.html` – Results summary and per-question feedback.
- `requirements.txt` – Python dependencies.
- `Contract.md` – The original prompt contract for this project.

