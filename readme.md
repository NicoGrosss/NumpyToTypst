# NumpyToTypst

`NumpyToTypst` turns NumPy arrays and numbers into reusable Typst math variables. Export your matrices from Python, import the generated `.typ` file, and compile a clean PDF report.

## Setup

Create a virtual environment and install the dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows (PowerShell): .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Usage

### 1. Export from Python

```python
import numpy as np
import numpyToTypst as ntt

m1 = np.array([[1.2456789, 2536012.15], [0.045231, 400]])

exporter = ntt.NumpyToTypst(
    outputFile="examples/output.typ",
    numberFormat=ntt.NumberFormat.ENGLISH,
    delimiter="(",
)
exporter.export_to_typst(m1, "matrix1")
exporter.export_to_typst(m1, "matrix2")
```

Run the bundled example directly:

```bash
python demonstration.py
```

**Constructor parameters**
- `outputFile`: destination `.typ` path. Each new `NumpyToTypst` instance overwrites the file.
- `numberFormat`: accepts a `NumberFormat` preset (`ENGLISH`, `FRENCH`, `MANDARIN`, `ENGLISH_SCIENTIFIC`, `FRENCH_SCIENTIFIC`, `MANDARIN_SCIENTIFIC`), a custom `FormatOptions(...)`, or a Python format string (e.g. `".2f"`). Defaults to `""` (raw formatting).
- `delimiter`: matrix bracket style (`"("`, `"["`, `"{"`, `"|"`). Defaults to `"("`.

**`export_to_typst(np_object, name)`**
- `np_object`: accepts 1D/2D NumPy arrays and numeric scalars (`int`, `float`, NumPy number types).
- `name`: Typst identifier for the exported variable. Non-alphanumeric characters (except `_`) are stripped, and duplicate or reserved names are rejected.

### 2. Import and compile with Typst

Create a Typst file (for example `examples/index.typ`) that imports the generated variables from `examples/output.typ`:

```typst
#import "output.typ": matrix1, matrix2

= Matrices

== Matrix 1
#matrix1

== Matrix 2
#matrix2
```

Compile it to PDF with the Typst CLI:

```bash
typst compile examples/index.typ examples/report_typst.pdf
```

Watch for changes during editing:

```bash
typst watch examples/index.typ examples/report_typst.pdf
```

### 3. Export to LaTeX

`NumpyToLatex` provides the same interface for LaTeX output (`amsmath` matrix environments and `\newcommand` macros):

```python
import numpy as np
import numpyToLatex as ntl

m1 = np.array([[1.2456789, 2536012.15], [0.045231, 400]])

exporter = ntl.NumpyToLatex(
    outputFile="examples/output.tex",
    numberFormat=ntl.NumberFormat.ENGLISH,
    delimiter="(",
)
exporter.export_to_latex(m1, "matrixA")
```

Include `\usepackage{amsmath}` and `\input{output.tex}` in your `.tex` document (see `examples/index.tex`), then compile with Tectonic:

```bash
tectonic examples/index.tex && mv examples/index.pdf examples/report_latex.pdf
```

Note that LaTeX command names must contain ASCII letters only (`a-z`, `A-Z`).

## Running Tests

Activate `.venv`, then run the test suite explicitly against `testing.py`:

```bash
pytest testing.py -v
```

Each PDF compilation test is skipped automatically if its compiler is absent from `PATH`. To enable them, install the compilers below:

**Typst**

Linux:
```bash
curl -LO https://github.com/typst/typst/releases/latest/download/typst-x86_64-unknown-linux-musl.tar.xz
tar -xf typst-x86_64-unknown-linux-musl.tar.xz
mv typst-x86_64-unknown-linux-musl/typst ~/.local/bin/
```

Windows (PowerShell):
```powershell
winget install --id Typst.Typst --exact
```

**LaTeX (`tectonic`)**

Linux:
```bash
curl --proto '=https' --tlsv1.2 -fsSL https://drop-sh.fullyjustified.net | sh && mv tectonic ~/.local/bin/
```

Windows (PowerShell):
```powershell
# Downloads tectonic.exe into the current folder; add it to your PATH
[System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072; iex ((New-Object System.Net.WebClient).DownloadString('https://drop-ps1.fullyjustified.net'))
```
