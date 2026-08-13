# Smart Resume Analyzer 📚🤖

> Smart Resume Analyzer is a lightweight Python tool that parses, scores, and ranks resumes to help recruiters quickly shortlist top candidates. It combines simple, extensible scoring heuristics with a priority-queue-backed ranking engine so you can swap in improved parsing or ML models later. Ideal for prototyping recruitment automation or teaching basic data-structure and NLP integration concepts.

---

## Table of Contents 📋
- [Description](#description-)
- [Key Features ✨](#key-features-)
- [Platform Workflow Diagram 🧭](#platform-workflow-diagram-)
- [Tech Stack 🛠️](#tech-stack-️)
- [How to Run ▶️](#how-to-run-️)
- [Project Structure 📂](#project-structure-️)

---

## Description 📝

This repository contains two Python components:

- `Smart_Resume_Analyzer`: A script that analyzes and scores resumes (basic heuristics) and uses the `Priority_Queue` utility to rank candidates.
- `Priority_Queue`: A simple priority queue implementation used by the analyzer to order candidates by score.

The code is designed for teaching, prototyping, and small automation tasks in recruitment workflows.

## Key Features ✨

- Resume parsing & scoring (heuristic-based) 🔍
- Candidate ranking using a priority queue ⬆️
- Lightweight, dependency-free (pure Python) where possible 🐍
- Easy to extend: swap scoring heuristics or integrate NLP models later 🔁

## Platform Workflow Diagram 🧭

![Platform Workflow](assets/Workflow%20diagram.png)

### Workflow Description 🧩

This diagram shows the end-to-end flow for processing resumes and producing a shortlist:

- **Upload Resumes** 📤 — Recruiters or applicants upload resume files (PDF, DOCX, TXT).
- **Parse Resume** 🧾 — The system extracts text and key fields (name, skills, experience).
- **Score Resume** 🔎 — A heuristic or ML scoring function assigns a suitability score for the role.
- **Enqueue into Priority Queue** ➕ — Each candidate is inserted into the priority queue ordered by score.
- **Dequeue Top Candidates** 🔝 — The system retrieves the highest-scoring candidates for review.
- **Shortlist / Export** ✅ — Shortlisted candidates are presented to recruiters or exported (CSV, JSON).

This flow is intentionally modular so you can improve parsing or scoring independently and the queue will continue to order candidates correctly.

## Tech Stack 🛠️

- Language: Python 3.8+ 🐍
- No external dependencies by default — pure Python modules 

## How to Run ▶️

1. Clone or open this repository locally.
2. (Optional but recommended) Create and activate a virtual environment:

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate
```

4. Run the analyzer (example):

```bash
python Smart_Resume_Analyzer\Smart_Resume_Analyzer.py
```

5. Or run the priority queue demo:

```bash
python Priority_Queue\Priority_Queue.py
```

Notes:
- If your system Python maps to `python3`, replace `python` with `python3` in the commands.
- Provide your resumes (PDF/TXT) or sample input as described in the script docstrings or prompts.

## Project Structure 📂

- Priority_Queue/
  - `Priority_Queue.py` — priority queue implementation and demo
- Smart_Resume_Analyzer/
  - `Priority_Queue.py` — local copy or variant used by the analyzer
  - `Smart_Resume_Analyzer.py` — main analyzer script


