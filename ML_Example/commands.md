uv run python ML_example.py

typst compile ML_Example/index.typ ML_Example/report_typst.pdf

tectonic ML_Example/index.tex && mv ML_Example/index.pdf ML_Example/report_latex.pdf

uv run pytest testing.py -v