from pathlib import Path

import pytest

from . import test_shell_script as reports


@pytest.mark.parametrize("check", [reports.test_ascii_report, reports.test_ascii_report_real_predictor])
@pytest.mark.parametrize("output", [None, "", "  \n", "error message", "Vaccine Design Report\n"])
def test_invalid_report_fails(monkeypatch, check, output):
    def write(args):
        if output is not None:
            Path(args[args.index("--output-ascii-report") + 1]).write_text(output)

    monkeypatch.setattr(reports, "run_shell_script", write)
    with pytest.raises(AssertionError):
        check()


def test_report_is_read_after_atomic_replacement_and_cleaned_up(monkeypatch):
    destinations = []

    def write(args):
        path = Path(args[args.index("--output-ascii-report") + 1])
        assert not path.exists()
        destinations.append(path)
        staged = path.with_suffix(".tmp")
        staged.write_text("Vaccine Design Report\nMHC alleles: H2-Kb H2-Db\n")
        staged.replace(path)

    monkeypatch.setattr(reports, "run_shell_script", write)
    reports.test_ascii_report()
    assert len(destinations) == 1
    assert not destinations[0].exists()
