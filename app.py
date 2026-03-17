from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Dict, Any

import os
import requests
from flask import Flask, render_template, redirect, url_for, request, session


app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-secret-change-me")


@dataclass
class QuizQuestion:
    id: int
    prompt: str
    correct_answer: str
    hint: Optional[str] = None


QUESTIONS: List[QuizQuestion] = [
    QuizQuestion(
        id=0,
        prompt="What is the output of the following code?\n\nx = 5\nprint(type(x))",
        correct_answer="<class 'int'>",
        hint="Think about the data type of 5 in Python.",
    ),
    QuizQuestion(
        id=1,
        prompt="How do you create a list named nums containing 1, 2, and 3?",
        correct_answer="nums = [1, 2, 3]",
        hint="Lists use square brackets.",
    ),
    QuizQuestion(
        id=2,
        prompt="Write a Python function named greet that prints 'Hello, Python!' when called.",
        correct_answer="def greet():\n    print('Hello, Python!')",
        hint="Define a function with def and no parameters.",
    ),
    QuizQuestion(
        id=3,
        prompt="What is the result of this expression?\n\n3 * (2 + 4)",
        correct_answer="18",
        hint="Apply parentheses first, then multiplication.",
    ),
    QuizQuestion(
        id=4,
        prompt="How do you write a comment in Python that says This is a comment?",
        correct_answer="# This is a comment",
        hint="Python comments start with a hash symbol.",
    ),
    QuizQuestion(
        id=5,
        prompt="Which keyword is used to handle an exception in Python after a try block?",
        correct_answer="except",
        hint="Think about try/___ blocks.",
    ),
    QuizQuestion(
        id=6,
        prompt="What is the output of the following code?\n\nfor i in range(3):\n    print(i)",
        correct_answer="0\n1\n2",
        hint="range(3) starts from 0.",
    ),
    QuizQuestion(
        id=7,
        prompt="How do you check if variable name is equal to 'Alice'?",
        correct_answer="if name == 'Alice':",
        hint="Use a double equals sign for comparison.",
    ),
]


def get_ollama_url() -> str:
    """
    Returns the Ollama base URL.
    Defaults to localhost but can be overridden via OLLAMA_BASE_URL.
    """
    return os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")


def call_qwen_feedback(question: QuizQuestion, user_answer: str | None) -> str:
    """
    Call the qwen3-vl:235b-cloud model via Ollama's HTTP API to get feedback.

    The implementation assumes the standard Ollama /api/chat endpoint where the model
    name is qwen3-vl:235b-cloud. You can adjust OLLAMA_BASE_URL via environment.
    """
    base_url = get_ollama_url().rstrip("/")
    url = f"{base_url}/api/chat"

    # Allow users to run the app even if Ollama is unavailable.
    # In that case we return a graceful fallback message.
    system_prompt = (
        "You are a friendly Python tutor. The user has answered a beginner-level "
        "Python quiz question. Provide concise, constructive feedback:\n"
        "- Briefly say if the answer is fully correct, partially correct, or incorrect.\n"
        "- Show the ideal answer or code.\n"
        "- Give 1–2 short suggestions on how to improve their understanding.\n"
        "Keep the tone encouraging and the explanation beginner-friendly."
    )

    if user_answer is None or user_answer.strip() == "":
        user_answer_text = "The user chose to skip this question and did not provide an answer."
    else:
        user_answer_text = f"The user's answer was:\n{user_answer}"

    user_message = (
        f"Quiz question:\n{question.prompt}\n\n"
        f"Ideal answer:\n{question.correct_answer}\n\n"
        f"{user_answer_text}"
    )

    payload: Dict[str, Any] = {
        "model": "qwen3-vl:235b-cloud",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
        "stream": False,
    }

    try:
        response = requests.post(url, json=payload, timeout=60)
        response.raise_for_status()
        data = response.json()

        # Support both /api/chat style ("message": {"content": ...})
        # and OpenAI-compatible-style ("choices": [{"message": {"content": ...}}])
        if isinstance(data, dict) and "message" in data:
            content = data["message"].get("content", "")
        elif isinstance(data, dict) and "choices" in data:
            choices = data.get("choices") or []
            if choices:
                content = choices[0].get("message", {}).get("content", "")
            else:
                content = ""
        else:
            content = ""

        if not content:
            content = "Feedback is temporarily unavailable, but keep practicing and reviewing the ideal answer."
        return content
    except Exception:
        return (
            "I couldn't reach the qwen3-vl:235b-cloud model to generate detailed feedback. "
            "However, compare your answer with the ideal answer shown and note the differences."
        )


def init_quiz_state() -> None:
    session["current_index"] = 0
    session["answers"] = {}
    session["skipped"] = []
    session["feedback"] = {}


@app.route("/")
def home() -> Any:
    init_quiz_state()
    return redirect(url_for("question"))


@app.route("/question", methods=["GET", "POST"])
def question() -> Any:
    current_index = session.get("current_index", 0)

    if request.method == "POST":
        action = request.form.get("action")
        user_answer = request.form.get("answer", "").strip()

        if current_index >= len(QUESTIONS):
            return redirect(url_for("results"))

        q = QUESTIONS[current_index]

        if action == "skip":
            session.setdefault("skipped", [])
            skipped = session["skipped"]
            if q.id not in skipped:
                skipped.append(q.id)
            session["skipped"] = skipped
            session["answers"].setdefault(str(q.id), None)
        else:
            answers = session.get("answers", {})
            answers[str(q.id)] = user_answer or None
            session["answers"] = answers

        # Generate feedback for this question using qwen3-vl model
        feedback_map = session.get("feedback", {})
        feedback_text = call_qwen_feedback(q, session["answers"].get(str(q.id)))
        feedback_map[str(q.id)] = feedback_text
        session["feedback"] = feedback_map

        current_index += 1
        session["current_index"] = current_index

        if current_index >= len(QUESTIONS):
            return redirect(url_for("results"))

        return redirect(url_for("question"))

    if current_index >= len(QUESTIONS):
        return redirect(url_for("results"))

    q = QUESTIONS[current_index]
    progress = {
        "current": current_index + 1,
        "total": len(QUESTIONS),
    }
    return render_template("question.html", question=q, progress=progress)


def calculate_score(answers: Dict[str, Optional[str]]) -> Dict[str, Any]:
    total = len(QUESTIONS)
    correct = 0
    details = []

    for q in QUESTIONS:
        user_answer = answers.get(str(q.id))
        is_correct = False
        if user_answer is not None:
            if "\n" in q.correct_answer:
                is_correct = user_answer.strip() == q.correct_answer.strip()
            else:
                is_correct = user_answer.strip() == q.correct_answer.strip()

        if is_correct:
            correct += 1

        details.append(
            {
                "question": q,
                "user_answer": user_answer,
                "is_correct": is_correct,
            }
        )

    percentage = (correct / total * 100) if total > 0 else 0.0
    return {
        "correct": correct,
        "total": total,
        "percentage": round(percentage, 2),
        "details": details,
    }


@app.route("/results")
def results() -> Any:
    answers: Dict[str, Optional[str]] = session.get("answers", {})
    feedback_map: Dict[str, str] = session.get("feedback", {})
    score = calculate_score(answers)

    enriched_details = []
    for item in score["details"]:
        q: QuizQuestion = item["question"]
        feedback = feedback_map.get(str(q.id), "")
        enriched_details.append(
            {
                **item,
                "feedback": feedback,
            }
        )

    score["details"] = enriched_details

    return render_template("results.html", score=score)


if __name__ == "__main__":
    app.run(debug=True)

