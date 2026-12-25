#!/bin/bash
# Puts a fresh copy of the previous site into site/ and writes the new pages on top.
# First run once:  git archive f932eb9 --prefix=live/ | tar x
cd "$(dirname "$0")" && rm -rf site && mkdir -p site && cp -r live/. site/ && python3 src/build.py site
