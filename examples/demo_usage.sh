#!/bin/sh
cd "$(dirname "$0")/.."

python main.py --help
python main.py -i data/input.txt -o data/output.txt --mode process -v
python main.py -i data/input.txt --mode process --to-fahrenheit --reference 50 --min-mm 10 -v
python main.py -i data/input.txt --mode analyze --to-fahrenheit --min-mm 60 -v
python main.py -i data/input.txt --mode stats
python main.py -i data/input.txt --mode stats --min-mm 15
python main.py -i missing.txt
python main.py -i data/