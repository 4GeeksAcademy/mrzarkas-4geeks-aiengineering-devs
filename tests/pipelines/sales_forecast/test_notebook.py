"""Notebook contract, separate from the recorded clean-kernel execution."""
import ast

import nbformat

from conftest import ROOT


def test_tst_024_notebook_sections_and_reused_pipeline():
    notebook = nbformat.read(ROOT / "notebooks/sales_forecast.ipynb", as_version=4)
    nbformat.validate(notebook)
    headings = [cell.source for cell in notebook.cells if cell.cell_type == "markdown"]
    assert len(headings) == 18
    for index, heading in enumerate(headings, 1):
        assert heading.startswith(f"## {index}. ")
    code = "\n".join(cell.source for cell in notebook.cells if cell.cell_type == "code")
    tree = ast.parse(code)
    core_names = {"temporal_split", "training_features", "fit_model", "recursive_forecast", "error_metrics", "calibrate"}
    assert not {node.name for node in ast.walk(tree) if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))} & core_names
    assert "from data.pipelines.sales_forecast.pipeline import run_experiment" in code
    assert "pip install" not in code and "uv add" not in code
