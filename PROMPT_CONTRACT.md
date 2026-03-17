# Prompt Contract for Cursor

Project: Python Quiz App with Flask, Ollama, and qwen3-vl:235b-cloud

## Goal
Build a Flask web app that quizzes users about Python programming, gives feedback, tracks score, and uses Ollama to generate questions.

## Rules for Cursor
1. Always propose a plan before coding
2. Keep code simple and modular
3. Use Flask routes and templates
4. Use session for quiz state
5. Use Ollama via HTTP requests
6. Ensure output is strict JSON
7. Add fallback questions if model fails
8. Make small, reviewable changes
9. Explain all changes

## Requirements
- Start page
- Quiz page
- Multiple choice questions
- Feedback after answer
- Score tracking
- Result page
- Restart button

## Model
qwen3-vl:235b-cloud