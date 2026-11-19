"""Seam: scripts/gates.sh against .github/workflows/ci.yml. The gates are what CI runs, locally: a check
that is in one and not the other is a check that passes here and fails there (or never runs there).

Parity is read from the two files as text, with no knowledge of any one gate: every `run "<name>" <cmd>`
line of gates.sh must appear as a `- run: <cmd>` step of ci.yml, except the named few that the toolkit's
reusable workflows run in CI (the template gates, ADR-0014) or CI alone can run. ci.yml is parsed, not
searched: a commented-out step or a step in another job is not a step of the `generated` job."""
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
GATES = (ROOT / "scripts" / "gates.sh").read_text()
CI = (ROOT / ".github" / "workflows" / "ci.yml").read_text()

# Run in CI by the toolkit's reusable workflows (validate-frontmatter, verify-provenance, template-gates),
# not as steps of ci.yml. The placeholder grep is NOT one of them: it is a `generated` step here.
RUN_BY_REUSABLE_WORKFLOWS = {"llms.txt", "frontmatter", "provenance", "graph current", "status current"}
SEPARATE_WORKFLOW = {"codeowners"}      # .github/workflows/codeowners-validate.yml
THE_TEST_SUITE = {"unit tests"}         # the unit-tests job, with the system binaries it needs


def gate_commands() -> dict:
    """{gate name: command} for each `run "<name>" <command>` line of gates.sh."""
    found = {}
    for line in GATES.splitlines():
        m = re.match(r'^run\s+"([^"]+)"\s+(.*?)\s*$', line)
        if m:
            found[m.group(1)] = m.group(2)
    return found


def test_gates_sh_defines_the_gates_this_test_knows_how_to_place():
    names = set(gate_commands())
    assert names >= {"seed list", "ingest current", "ingester loads", "changelog current", "llms.txt current",
                     "frontmatter", "provenance", "graph current", "status current", "codeowners"}


def generated_runs(ci_text: str) -> list:
    """The `run` command of every step of the `generated` job, parsed from the workflow YAML."""
    steps = yaml.safe_load(ci_text)["jobs"]["generated"]["steps"]
    return [" ".join(st["run"].split()) for st in steps if "run" in st]


# Steps of the `generated` job that install what the gates need; every other `run` there is a gate.
SETUP = ("pip install", "sudo apt-get", "curl -sSL", "pandoc --version")


def parity_problems(gates: dict, ci_text: str) -> list:
    runs = generated_runs(ci_text)
    expected = {" ".join(cmd.split()): name for name, cmd in gates.items()
                if name not in RUN_BY_REUSABLE_WORKFLOWS | SEPARATE_WORKFLOW | THE_TEST_SUITE}
    problems = [f"gate {name!r} ({cmd}) is not a step of the generated job in ci.yml"
                for cmd, name in expected.items() if cmd not in runs]
    problems += [f"ci.yml generated step {r!r} is not a gate in gates.sh"
                 for r in runs if r not in expected and not r.startswith(SETUP)]
    return problems


def test_every_other_gate_is_a_step_of_the_generated_job_in_ci_with_the_same_command_and_no_other_gate_is():
    assert parity_problems(gate_commands(), CI) == []


def test_the_parity_check_can_fail_a_commented_out_step_a_misplaced_step_and_an_extra_step():
    cmd = "python3 src/check_seed_list.py --check"
    commented = CI.replace(f"      - run: {cmd}", f"      # - run: {cmd}")
    assert commented != CI and parity_problems(gate_commands(), commented)
    assert not any("check_seed_list" in p for p in parity_problems(gate_commands(), CI))
    moved = CI.replace(f"      - run: {cmd}\n", "")
    moved = moved.replace("      - run: python3 -m pytest tests/ -q", f"      - run: {cmd}\n      - run: python3 -m pytest tests/ -q")
    assert any("check_seed_list" in p for p in parity_problems(gate_commands(), moved))
    extra = CI.replace(f"      - run: {cmd}", f"      - run: {cmd}\n      - run: python3 src/new_check.py --check")
    assert any("new_check" in p for p in parity_problems(gate_commands(), extra))


def test_the_gates_run_by_the_reusable_workflows_really_are_called_in_ci():
    for uses in ("validate-frontmatter.yml@v1", "verify-provenance.yml@v1", "template-gates.yml@v1"):
        assert f"OregonAI/corpus-toolkit/.github/workflows/{uses}" in CI
    assert (ROOT / ".github" / "workflows" / "codeowners-validate.yml").is_file()


def test_ci_runs_the_unit_tests_and_the_ingest_check_on_a_runner_with_pandoc_3_11_checksum_pinned():
    # pandoc 3.1.3 (Ubuntu 24.04's) drops text from some Word files; --check and the Word tests need 3.11.
    assert CI.count("pandoc-3.11-1-amd64.deb") == 2      # the generated job and the unit-tests job
    assert CI.count("sha256sum -c -") == 2
    assert "python3 -m pytest tests/ -q" in CI
    assert "poppler-utils" in CI


def test_the_generated_and_unit_test_jobs_are_pinned_to_ubuntu_24_04_for_poppler():
    jobs = re.findall(r"^  (generated|unit-tests):\n(?:.*\n)*?    runs-on: (\S+)", CI, flags=re.M)
    assert dict(jobs) == {"generated": "ubuntu-24.04", "unit-tests": "ubuntu-24.04"}


def test_no_gate_is_a_drift_run():
    assert "detect-changes" not in GATES and "DRIFT.md" not in GATES
