import subprocess
import sys
from importlib.metadata import distributions

from mandate.check_providers import check_providers


def test_wheel_exposes_mandate_without_docs_generator(tmp_path):
    subprocess.run(
        ["poetry", "build", "--format", "wheel", "--output", str(tmp_path)],
        check=True,
    )
    (wheel,) = tmp_path.glob("*.whl")
    (package,) = distributions(path=[str(wheel)])
    scripts = {
        entry.name: entry.value
        for entry in package.entry_points
        if entry.group == "console_scripts"
    }

    assert scripts["mandate"] == "mandate.mandate:cli"
    assert "generate_docs" not in scripts


def test_rule_docs_can_be_generated_from_source():
    result = subprocess.run(
        [sys.executable, "src/generate_ruleset_docs.py"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    for provider in check_providers:
        assert f"### {provider.name()}\n" in result.stdout
        for check in provider.checks():
            assert f"| {check.id} |" in result.stdout

    # A pipe in a rule's advice must not add a column to the Markdown table.
    for row in result.stdout.splitlines():
        if row.startswith("|"):
            assert row.replace(r"\|", "").count("|") == 6
