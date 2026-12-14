import shutil
import subprocess

import numpy as np
import pytest

from numpyToTypst import NumpyToTypst, NumberFormat, FormatOptions  # adjust to your module name
from numpyToLatex import NumpyToLatex


@pytest.fixture
def make(tmp_path):
    def _make(**kwargs):
        path = tmp_path / "out.typ"
        exporter = NumpyToTypst(str(path), **kwargs)
        return exporter, path
    return _make


def read(path):
    return path.read_text()


# ---------------- Basic cases ----------------

def test_preamble_and_default_delimiter(make):
    _, path = make()
    text = read(path)
    assert "This file was generated using the numpyToTypst library" in text
    assert '#set math.mat(delim: "(")' in text


def test_custom_delimiter(make):
    _, path = make(delimiter="[")
    assert '#set math.mat(delim: "[")' in read(path)


def test_invalid_delimiter_skips_set_rule(make, capsys):
    _, path = make(delimiter="((")
    assert "#set math.mat" not in read(path)
    assert "Invalid delimiter" in capsys.readouterr().out


def test_constructor_truncates_existing_file(tmp_path):
    path = tmp_path / "out.typ"
    path.write_text("OLD CONTENT")
    NumpyToTypst(str(path))
    assert "OLD CONTENT" not in read(path)


def test_scalar_numpy_int(make):
    exp, path = make()
    assert exp.export_to_typst(np.int64(5), "n") is True
    assert "#let n = $5$" in read(path)


def test_scalar_python_int(make):
    exp, path = make()
    assert exp.export_to_typst(7, "seven") is True
    assert "#let seven = $7$" in read(path)


def test_scalar_float(make):
    exp, path = make()
    assert exp.export_to_typst(np.float64(3.14), "pi") is True
    assert "#let pi = $3.14$" in read(path)


def test_2d_matrix(make):
    exp, path = make()
    assert exp.export_to_typst(np.array([[1, 2], [3, 4]]), "A") is True
    text = read(path)
    assert "#let A = $mat(" in text
    assert '\t"1","2";' in text
    assert '\t"3","4";' in text


def test_1d_array_becomes_column(make):
    exp, path = make()
    assert exp.export_to_typst(np.array([1, 2, 3]), "v") is True
    text = read(path)
    assert '\t"1";' in text
    assert '\t"2";' in text
    assert '\t"3";' in text


def test_number_format_applied_to_matrix(make):
    exp, path = make(numberFormat=".2f")
    exp.export_to_typst(np.array([[1, 2.5]]), "M")
    assert '"1.00","2.50"' in read(path)


def test_number_format_applied_to_scalar(make):
    exp, path = make(numberFormat=".1e")
    exp.export_to_typst(np.float64(1500.0), "s")
    assert "#let s = $1.5e+03$" in read(path)


def test_name_is_sanitized(make):
    exp, path = make()
    assert exp.export_to_typst(np.int64(1), "my-name!") is True
    assert "#let myname = $1$" in read(path)


def test_name_whitespace_is_stripped(make):
    exp, path = make()
    assert exp.export_to_typst(np.int64(1), " A ") is True
    assert "#let A = $1$" in read(path)


def test_duplicate_name_rejected(make):
    exp, path = make()
    assert exp.export_to_typst(np.int64(1), "x") is True
    assert exp.export_to_typst(np.int64(2), "x") is False
    assert read(path).count("#let x = ") == 1


def test_multiple_objects_written_in_order(make):
    exp, path = make()
    assert exp.export_to_typst(np.int64(1), "first") is True
    assert exp.export_to_typst(np.array([[2]]), "second") is True
    assert exp.export_to_typst(np.float64(3.5), "third") is True
    text = read(path)
    assert text.index("#let first") < text.index("#let second") < text.index("#let third")


def test_exported_values_compile_with_typst(make, tmp_path):
    typst = shutil.which("typst")
    if typst is None:
        pytest.skip("Typst CLI is not installed")

    exporter, _ = make()
    assert exporter.export_to_typst(3.14, "scalar")
    assert exporter.export_to_typst(np.array([1, 2]), "vector")
    assert exporter.export_to_typst(np.array([[1, 2], [3, 4]]), "matrix")
    (tmp_path / "main.typ").write_text(
        '#import "out.typ": scalar, vector, matrix\n#scalar\n#vector\n#matrix\n',
        encoding="utf-8",
    )

    result = subprocess.run(
        [typst, "compile", "main.typ", "main.pdf"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == 0, result.stderr
    assert (tmp_path / "main.pdf").is_file()


# ---------------- Edge cases: names ----------------

@pytest.mark.parametrize("name", ["", "!@#$", "   "])
def test_empty_or_symbol_only_name_rejected(make, name):
    exp, path = make()
    assert exp.export_to_typst(np.int64(1), name) is False
    assert "#let" not in read(path)


def test_sanitized_collision_rejected(make):
    exp, path = make()
    assert exp.export_to_typst(np.int64(1), "a-b") is True
    assert exp.export_to_typst(np.int64(2), "ab") is False


def test_name_starting_with_digit_rejected(make):
    exp, _ = make()
    assert exp.export_to_typst(np.int64(1), "1st") is False


@pytest.mark.parametrize("name", ["let", "none", "if", "for"])
def test_typst_keyword_names_rejected(make, name):
    exp, _ = make()
    assert exp.export_to_typst(np.int64(1), name) is False


def test_non_string_name_raises(make):
    exp, _ = make()
    with pytest.raises(TypeError):
        exp.export_to_typst(np.int64(1), 42)


# ---------------- Edge cases: input types and shapes ----------------

@pytest.mark.parametrize("obj", [[1, 2], [[1, 2], [3, 4]], "abc", None, True, np.bool_(True)])
def test_unsupported_types_rejected(make, obj):
    exp, path = make()
    assert exp.export_to_typst(obj, "bad") is False
    assert "#let bad" not in read(path)


def test_failed_export_does_not_reserve_name(make):
    exp, _ = make()
    assert exp.export_to_typst([1, 2], "x") is False
    assert exp.export_to_typst(np.int64(1), "x") is True


def test_bool_array_is_exported(make):
    exp, path = make()
    assert exp.export_to_typst(np.array([[True, False]]), "b") is True
    assert '"True","False"' in read(path)


def test_3d_array_skipped(make):
    exp, path = make()
    assert exp.export_to_typst(np.zeros((2, 2, 2)), "cube") is False
    assert "#let cube" not in read(path)


def test_transposed_array_iterates_logically(make):
    arr = np.arange(6).reshape(2, 3).T  # rows are [0, 3], [1, 4], [2, 5]
    exp, path = make()
    assert exp.export_to_typst(arr, "t") is True
    text = read(path)
    assert '\t"0","3";' in text
    assert '\t"2","5";' in text


def test_object_array_of_ints(make):
    exp, path = make()
    arr = np.array([[1, 2]], dtype=object)
    assert exp.export_to_typst(arr, "o") is True
    assert '"1","2"' in read(path)


def test_large_matrix_row_count(make):
    exp, path = make()
    assert exp.export_to_typst(np.arange(10000).reshape(100, 100), "big") is True
    rows = [line for line in read(path).splitlines() if line.startswith("\t")]
    assert len(rows) == 100


def test_zero_dim_array_exported_as_scalar(make):
    exp, path = make()
    assert exp.export_to_typst(np.array(5), "z") is True
    assert "#let z = $5$" in read(path)


def test_huge_python_int_accepted(make):
    exp, path = make()
    assert exp.export_to_typst(10**30, "big") is True


def test_empty_1d_array_emits_no_empty_matrix(make):
    exp, path = make()
    exp.export_to_typst(np.array([]), "e")
    assert "mat(\n)" not in read(path)


def test_zero_width_matrix_emits_no_bare_rows(make):
    exp, path = make()
    exp.export_to_typst(np.zeros((2, 0)), "e")
    assert "\n;\n" not in read(path)



# ---------------- Edge cases: number formatting and special values ----------------

def test_invalid_number_format_raises_and_leaves_state_clean(make):
    exp, _ = make(numberFormat="xyz")
    with pytest.raises(ValueError):
        exp.export_to_typst(np.int64(1), "x")
    exp.numberFormat = ""
    assert exp.export_to_typst(np.int64(1), "x") is True


def test_integer_format_on_float_raises(make):
    exp, _ = make(numberFormat="d")
    with pytest.raises(ValueError):
        exp.export_to_typst(np.float64(1.5), "f")


def test_none_number_format_raises(make):
    exp, _ = make(numberFormat=None)
    with pytest.raises(TypeError):
        exp.export_to_typst(np.int64(1), "x")


def test_nan_and_inf_are_written_as_text(make):
    exp, path = make()
    assert exp.export_to_typst(np.array([[np.nan, np.inf, -np.inf]]), "special") is True
    assert '"nan","inf","-inf"' in read(path)


def test_negative_zero_scalar(make):
    exp, path = make()
    assert exp.export_to_typst(np.float64(-0.0), "nz") is True
    assert "#let nz = $-0.0$" in read(path)


# ---------------- Edge cases: delimiter and output file ----------------

@pytest.mark.parametrize("delim", [None, "", 5])
def test_non_single_char_delimiters_skip_set_rule(make, delim, capsys):
    _, path = make(delimiter=delim)
    assert "#set math.mat" not in read(path)
    assert "Invalid delimiter" in capsys.readouterr().out


def test_quote_delimiter_not_emitted_raw(make):
    _, path = make(delimiter='"')
    assert 'delim: """' not in read(path)


def test_missing_directory_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        NumpyToTypst(str(tmp_path / "missing" / "out.typ"))


# ---------------- NumberFormat presets & FormatOptions ----------------

@pytest.mark.parametrize("fmt,val,expected", [
    (NumberFormat.ENGLISH, 1234567.89, '"1,234,567.89"'),
    (NumberFormat.FRENCH, 1234567.89, '"1\u00a0234\u00a0567,89"'),
    (NumberFormat.MANDARIN, 12345678.9, '"1234\u00a05678.90"'),
    (NumberFormat.ENGLISH, -100, '"-100.00"'),
    (NumberFormat.ENGLISH, -1000, '"-1,000.00"'),
    (NumberFormat.ENGLISH_SCIENTIFIC, 5_000_000, '"5.00e+06"'),
    (NumberFormat.FRENCH_SCIENTIFIC, 0.0005, '"5,00e-04"'),
    (NumberFormat.ENGLISH_SCIENTIFIC, 0.0, '"0.00"'),
    (FormatOptions(group_size=3, group_separator=" ", decimal_separator=",", float_precision=0), 1234.6, '"1 235"'),
    (FormatOptions(group_size=0, float_precision=1), 12345.6, '"12345.6"'),
])
def test_number_format_presets_and_options(make, fmt, val, expected):
    exp, path = make(numberFormat=fmt)
    assert exp.export_to_typst(np.array([[val]]), "M") is True
    assert expected in read(path)


def test_number_format_preserves_bool_nan_inf(make):
    exp, path = make(numberFormat=NumberFormat.FRENCH)
    assert exp.export_to_typst(np.array([[True, False]]), "b") is True
    assert exp.export_to_typst(np.array([[np.nan, np.inf, -np.inf]]), "s") is True
    text = read(path)
    assert '"True","False"' in text
    assert '"nan","inf","-inf"' in text


# ---------------- LaTeX exporter ----------------

@pytest.fixture
def make_latex(tmp_path):
    def _make(**kwargs):
        path = tmp_path / "out.tex"
        exporter = NumpyToLatex(str(path), **kwargs)
        return exporter, path
    return _make


def test_latex_preamble_and_truncation(tmp_path):
    path = tmp_path / "out.tex"
    path.write_text("OLD CONTENT")
    NumpyToLatex(str(path))
    text = read(path)
    assert "OLD CONTENT" not in text
    assert r"\usepackage{amsmath}" in text
    assert r"\input{<filename>}" in text


@pytest.mark.parametrize("delim,env", [
    ("(", "pmatrix"),
    ("[", "bmatrix"),
    ("{", "Bmatrix"),
    ("|", "vmatrix"),
    ("||", "Vmatrix"),
])
def test_latex_delimiters(make_latex, delim, env):
    exp, path = make_latex(delimiter=delim)
    assert exp.export_to_latex(np.array([[1, 2]]), "A") is True
    text = read(path)
    assert f"\\begin{{{env}}}" in text
    assert f"\\end{{{env}}}" in text


@pytest.mark.parametrize("delim", ["((", None, "", 5, '"'])
def test_latex_invalid_delimiter_falls_back_to_pmatrix(make_latex, delim, capsys):
    exp, path = make_latex(delimiter=delim)
    assert "Invalid delimiter" in capsys.readouterr().out
    assert exp.export_to_latex(np.array([[1]]), "A") is True
    assert r"\begin{pmatrix}" in read(path)


def test_latex_scalar_and_zero_dim(make_latex):
    exp, path = make_latex()
    assert exp.export_to_latex(7, "seven") is True
    assert exp.export_to_latex(np.float64(3.14), "piVal") is True
    assert exp.export_to_latex(np.array(5), "zeroDim") is True
    text = read(path)
    assert r"\newcommand{\seven}{\ensuremath{7}}" in text
    assert r"\newcommand{\piVal}{\ensuremath{3.14}}" in text
    assert r"\newcommand{\zeroDim}{\ensuremath{5}}" in text


def test_latex_2d_and_1d_arrays(make_latex):
    exp, path = make_latex()
    assert exp.export_to_latex(np.array([[1, 2], [3, 4]]), "A") is True
    assert exp.export_to_latex(np.array([1, 2, 3]), "vec") is True
    text = read(path)
    assert "\t1 & 2 \\\\\n\t3 & 4" in text
    assert "\t1 \\\\\n\t2 \\\\\n\t3" in text


@pytest.mark.parametrize("name", ["", "!@#$", "   ", "1st", "matrix1", "begin", "matrix", "newcommand"])
def test_latex_invalid_names_rejected(make_latex, name):
    exp, path = make_latex()
    assert exp.export_to_latex(1, name) is False
    assert r"\newcommand" not in read(path)


def test_latex_name_sanitization_and_duplicates(make_latex):
    exp, path = make_latex()
    assert exp.export_to_latex(1, "my-name!") is True
    assert exp.export_to_latex(2, "my_name") is False
    assert read(path).count(r"\newcommand{\myname}") == 1
    with pytest.raises(TypeError):
        exp.export_to_latex(1, 42)


@pytest.mark.parametrize("obj", [[1, 2], "abc", None, True, np.bool_(True), np.array([]), np.zeros((2, 0)), np.zeros((2, 2, 2))])
def test_latex_unsupported_or_invalid_shapes_rejected(make_latex, obj):
    exp, path = make_latex()
    assert exp.export_to_latex(obj, "bad") is False
    assert r"\newcommand{\bad}" not in read(path)
    assert exp.export_to_latex(1, "bad") is True


@pytest.mark.parametrize("fmt,val,expected", [
    (NumberFormat.ENGLISH, 1234567.89, "1,234,567.89"),
    (NumberFormat.FRENCH, 1234567.89, r"1\,234\,567,89"),
    (NumberFormat.MANDARIN, 12345678.9, r"1234\,5678.90"),
    (NumberFormat.ENGLISH_SCIENTIFIC, 5_000_000, "5.00e+06"),
    (FormatOptions(group_size=3, group_separator=" ", decimal_separator=",", float_precision=0), 1234.6, r"1\,235"),
    (".1%", 0.5, r"50.0\%"),
])
def test_latex_number_formats(make_latex, fmt, val, expected):
    exp, path = make_latex(numberFormat=fmt)
    assert exp.export_to_latex(np.array([[val]]), "M") is True
    assert expected in read(path)


def test_latex_invalid_number_format_leaves_state_clean(make_latex):
    exp, _ = make_latex(numberFormat="xyz")
    with pytest.raises(ValueError):
        exp.export_to_latex(1, "x")
    exp.numberFormat = ""
    assert exp.export_to_latex(1, "x") is True


def test_exported_values_compile_with_latex(make_latex, tmp_path):
    tectonic = shutil.which("tectonic")
    if tectonic is None:
        pytest.skip("Tectonic CLI is not installed")

    exporter, _ = make_latex(numberFormat=NumberFormat.FRENCH)
    assert exporter.export_to_latex(3.14, "scalarVal")
    assert exporter.export_to_latex(np.array([1, 2]), "vectorVal")
    assert exporter.export_to_latex(np.array([[1000, 2.5], [3, 4]]), "matrixVal")
    (tmp_path / "main.tex").write_text(
        "\\documentclass{article}\n"
        "\\usepackage{amsmath}\n"
        "\\input{out.tex}\n"
        "\\begin{document}\n"
        "\\scalarVal\n"
        "\\[ \\vectorVal \\quad \\matrixVal \\]\n"
        "\\end{document}\n",
        encoding="utf-8",
    )

    result = subprocess.run(
        [tectonic, "main.tex"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert (tmp_path / "main.pdf").is_file()


def test_exponential_matrix_typst_and_latex(make, make_latex, tmp_path):
    # Matrix of e^(m * l) for row l in 1..4 and col m in 1..5 (spans e^1 to e^20)
    rows, cols = 4, 5
    exp_matrix = np.exp(np.outer(np.arange(1, rows + 1), np.arange(1, cols + 1)))

    typst_exp, typst_path = make(numberFormat=NumberFormat.FRENCH_SCIENTIFIC, delimiter="[")
    assert typst_exp.export_to_typst(exp_matrix, "expMatrix") is True
    typst_text = read(typst_path)
    typst_rows = [line for line in typst_text.splitlines() if line.startswith("\t")]
    assert len(typst_rows) == rows
    assert all(row.count('","') == cols - 1 for row in typst_rows)
    assert '"2,72"' in typst_rows[0]                    # e^(1*1)
    assert '"162\u00a0754,79"' in typst_rows[2]         # e^(4*3) = e^12
    assert '"4,85e+08"' in typst_rows[3]                # e^(5*4) = e^20

    latex_exp, latex_path = make_latex(numberFormat=NumberFormat.FRENCH_SCIENTIFIC, delimiter="[")
    assert latex_exp.export_to_latex(exp_matrix, "expMatrix") is True
    latex_text = read(latex_path)
    latex_rows = [line for line in latex_text.splitlines() if line.startswith("\t")]
    assert len(latex_rows) == rows
    assert all(row.count("&") == cols - 1 for row in latex_rows)
    assert r"\begin{bmatrix}" in latex_text
    assert "2,72" in latex_rows[0]                      # e^(1*1)
    assert r"162\,754,79" in latex_rows[2]              # e^(4*3) = e^12
    assert "4,85e+08" in latex_rows[3]                  # e^(5*4) = e^20

    if typst := shutil.which("typst"):
        (tmp_path / "exp_main.typ").write_text('#import "out.typ": expMatrix\n#expMatrix\n', encoding="utf-8")
        res = subprocess.run([typst, "compile", "exp_main.typ", "exp_typst.pdf"], cwd=tmp_path, capture_output=True, text=True, timeout=30)
        assert res.returncode == 0, res.stderr
        assert (tmp_path / "exp_typst.pdf").is_file()

    if tectonic := shutil.which("tectonic"):
        (tmp_path / "exp_main.tex").write_text(
            "\\documentclass{article}\n\\usepackage{amsmath}\n\\input{out.tex}\n\\begin{document}\n\\[ \\expMatrix \\]\n\\end{document}\n",
            encoding="utf-8",
        )
        res = subprocess.run([tectonic, "exp_main.tex"], cwd=tmp_path, capture_output=True, text=True, timeout=120)
        assert res.returncode == 0, res.stdout + res.stderr
        assert (tmp_path / "exp_main.pdf").is_file()

