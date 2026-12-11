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
    outputFile="output.typ",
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

Create a Typst file (for example `_index.typ`) that imports the generated variables from `output.typ`:

```typst
#import "output.typ": matrix1, matrix2

= Matrices

== Matrix 1
#matrix1

== Matrix 2
#matrix2
```

Compile it to PDF with the [Typst CLI](https://github.com/typst/typst):

```bash
typst compile _index.typ COMPILED_OUTPUT.pdf
```

Watch for changes during editing:

```bash
typst watch _index.typ COMPILED_OUTPUT.pdf
```

## Running Tests

Activate `.venv`, then run the test suite explicitly against `testing.py`:

```bash
pytest testing.py -v
```

Install the Typst CLI to include the PDF compilation test. The test suite skips that test if `typst` is absent from `PATH`.
