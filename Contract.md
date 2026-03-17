# Prompt Contract: Build a Python quiz application using Flask and the Ollama qwen3-vl:235b-cloud model.

## Goal
Create an application that presents Python quiz questions to users, evaluates their answers, and provides feedback along with a final score.

## Inputs
Users will respond to quiz questions within the app. The questions will focus on beginner-level Python concepts.

## Output format
Structure:
- Display the user’s final score as a percentage and also in correct answers / total questions format.
- Provide feedback for each question, including suggestions on how the answer or code could be improved.

## Must
Users should be able to skip questions if they choose. The qwen3-vl:235b-cloud model must generate feedback. Include a README.md, requirements.txt, a Contract.md file containing this prompt contract, and a .gitignore file.

## Quality checklist
- Include around 8 quiz questions
- Ensure scoring and feedback are implemented
- The application must utilize the qwen3-vl:235b-cloud model

