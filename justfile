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


plot:
    {{python}} src/plot.py


all: download prepare


clean:
    rm -f data/tmin_P1.csv data/tmin_P2.csv data/tropical_nights.csv
