import json

import numpy as np
import pytest

import main
from backend.core.model import load_dataset


@pytest.mark.parametrize("value", ["nan", "inf", "-1", "1.01"])
def test_rejects_bad_levels(value):
    with pytest.raises(SystemExit):
        main.parse_args(["--levels", value])


def test_no_output_overwrites_csv_or_other_output(tmp_path):
    path = str(tmp_path / "input.csv")
    for args in (["--csv", path, "--report", path], ["--save", path, "--report", path]):
        with pytest.raises(SystemExit):
            main.parse_args(args)


def test_levels_are_independent_and_do_not_consume_caller_randomness():
    X, y, _ = load_dataset("iris")
    before = np.random.get_state()
    single = main.run_experiment(X, y, [0.2], "combined")
    multiple = main.run_experiment(X, y, [0.2, 0.1, 0.2], "combined")
    assert len(multiple["results"]) == 2
    assert single["results"][0] == multiple["results"][1]
    after = np.random.get_state()
    np.testing.assert_array_equal(before[1], after[1])
    assert before[2:] == after[2:]


def test_only_selected_distortion_changes_the_sample_count():
    X, y, _ = load_dataset("iris")
    for mode, count in [("noise", 30), ("imbalance", 20)]:
        result = main.run_experiment(X, y, [0.5], mode)
        assert result["results"][0]["samples"] == count


def test_report_and_plot_with_missing_auc(tmp_path, capsys, monkeypatch):
    original = main.evaluate

    def unavailable(model, X, y):
        return {**original(model, X, y), "roc_auc": None}

    monkeypatch.setattr(main, "evaluate", unavailable)
    report = tmp_path / "out" / "iris.json"
    plot = report.with_suffix(".png")
    main.main(["--levels", "0", "--report", str(report), "--save", str(plot), "--no-show"])
    data = json.loads(report.read_text())
    assert plot.read_bytes().startswith(bytes.fromhex("89504e47"))
    assert data["test_samples"] == 30
    assert capsys.readouterr().out.count("N/A") == 3
    metrics = data["results"][0]["metrics"]
    assert set(metrics) == set(main.MODELS)
    assert all(row["roc_auc"] is None for row in metrics.values())
    assert main.format_auc(0) == "0.000"


def test_fractional_class_codes_are_distinct(tmp_path):
    csv = tmp_path / "data.csv"
    csv.write_text("x,class\n1,0.1\n2,0.1\n3,0.9\n4,0.9\n")
    _, labels, _ = load_dataset(csv_path=csv)
    assert list(labels) == [0, 0, 1, 1]


@pytest.mark.parametrize("body", ["x\n1", "x,y\n1,\n", "x,y\ninf,1", "x,y\n1,1\n2,1"])
def test_bad_csv_is_rejected(tmp_path, body):
    csv = tmp_path / "data.csv"
    csv.write_text(body)
    with pytest.raises(ValueError):
        load_dataset(csv_path=csv)
