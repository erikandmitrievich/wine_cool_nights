python := ".venv/bin/python3"


default:
    @just --list


setup:
    python3 -m venv .venv
    {{python}} -m pip install -r requirements.txt


download:
    {{python}} src/download.py


prepare:
    {{python}} src/prepare.py


process:
    {{python}} src/process.py


bootstrap:
    {{python}} src/bootstrap.py


plot:
    {{python}} src/plot.py


api:
    {{python}} -m uvicorn api:app --reload --app-dir src


all: download prepare process bootstrap plot


clean:
    rm -rf data/processed
