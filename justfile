python := ".venv/bin/python3"

# Steps take an optional timeline: "main" (2000–2005 vs 2020–2025, the assignment),
# "long" (1981–2000 vs 2006–2025) or "harvest" (1981–2000 vs 2020–2025).
# Example: just all harvest


default:
    @just --list


setup:
    python3 -m venv .venv
    {{python}} -m pip install -r requirements.txt


download timeline="main":
    TIMELINE={{timeline}} {{python}} src/download.py


prepare timeline="main":
    TIMELINE={{timeline}} {{python}} src/prepare.py


plot timeline="main":
    TIMELINE={{timeline}} {{python}} src/plot.py


process timeline="main":
    TIMELINE={{timeline}} {{python}} src/process.py


api timeline="main":
    TIMELINE={{timeline}} {{python}} -m uvicorn api:app --reload --app-dir src


all timeline="main": (download timeline) (prepare timeline) (process timeline) (plot timeline)


clean:
    rm -rf data/processed
