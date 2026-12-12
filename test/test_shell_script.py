from pathlib import Path
from tempfile import TemporaryDirectory

from .testing_helpers import data_path


def run_shell_script(args):
    from vaxrank.cli.entry_point import main

    main(args)


def ascii_report(predictor_args):
    with TemporaryDirectory() as directory:
        report = Path(directory) / "report.txt"
        args = [
            "--vcf", data_path("b16.f10/b16.vcf"),
            "--bam", data_path("b16.f10/b16.combined.bam"),
            "--vaccine-peptide-length", "25",
            "--mhc-alleles", "H2-Kb,H2-Db",
            "--padding-around-mutation", "5",
            "--count-mismatches-after-variant",
            "--output-ascii-report", str(report),
        ]
        run_shell_script(args + predictor_args)
        assert report.is_file(), "Vaxrank did not create the ASCII report"
        contents = report.read_text(encoding="utf-8")
        assert contents.strip(), "Vaxrank wrote a blank ASCII report"
        assert "Vaccine Design Report" in contents
        assert "MHC alleles:" in contents
        return contents


def test_ascii_report():
    ascii_report(["--mhc-predictor", "random"])


def test_ascii_report_real_predictor():
    contents = ascii_report(["--mhc-predictor", "mhcflurry", "--mhc-epitope-lengths", "8"])
    assert "No variants" not in contents
