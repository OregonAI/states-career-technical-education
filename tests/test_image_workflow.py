"""Seam: .github/workflows/image.yml against the files it depends on. The workflow is a caller of
OregonAI/.github's build-image.yml: it builds this repo's Dockerfile after `ci` passes on a push to
main and pushes ghcr.io/oregonai/<repo>-mcp:<full sha>, which the cluster's Kargo warehouse watches.

What these catch: a `workflow_run.workflows` entry that no longer equals ci.yml's `name:` (the image
workflow then never fires and no image is built, with no error anywhere), an image name that is not
`<repo>-mcp` (Kargo watches that name), a build that is no longer gated on a successful push run of
`ci`, a missing Dockerfile at the build context, and a promotable tag on a hand-run rebuild. What
they do not catch: anything GitHub does when the workflow runs (permissions, package visibility,
disk, build time).
"""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
WORKFLOWS = ROOT / ".github" / "workflows"
REPO = "states-career-technical-education"
REUSABLE = "OregonAI/.github/.github/workflows/build-image.yml@main"


def load(name: str) -> dict:
    doc = yaml.safe_load((WORKFLOWS / name).read_text(encoding="utf-8"))
    # PyYAML reads the bare key `on` as the boolean True.
    doc["on"] = doc.pop(True)
    return doc


def image_job() -> dict:
    return load("image.yml")["jobs"]["image"]


def test_it_runs_after_the_workflow_ci_yml_names():
    ci_name = load("ci.yml")["name"]
    trigger = load("image.yml")["on"]["workflow_run"]
    assert trigger["workflows"] == [ci_name]
    assert trigger["types"] == ["completed"]
    assert trigger["branches"] == ["main"]


def test_it_builds_only_a_successful_push_run_of_ci_or_a_manual_run():
    # The whole condition, so `||` -> `&&` or a changed dispatch clause fails here.
    assert image_job()["if"] == (
        "github.event_name == 'workflow_dispatch' || "
        "(github.event.workflow_run.conclusion == 'success' && "
        "github.event.workflow_run.event == 'push')"
    )


def test_it_calls_the_shared_build_with_the_default_image_name():
    job = image_job()
    assert job["uses"] == REUSABLE
    # The reusable workflow names the image <repo>-mcp unless `image` is set; Kargo watches that
    # name, so no override may change it.
    image = job["with"].get("image", f"{REPO}-mcp")
    assert image == f"{REPO}-mcp"
    # The build context is the repo root, where the Dockerfile is.
    assert job["with"].get("context", ".") == "."
    assert (ROOT / "Dockerfile").is_file()


def test_a_gated_build_is_promotable_and_a_manual_rebuild_is_not():
    job = image_job()
    # A manual rebuild of an older commit must not push the tag Kargo promotes unless it is a
    # gated build: `promotable` is true only for the workflow_run event.
    assert job["with"]["promotable"] == "${{ github.event_name == 'workflow_run' }}"
    assert "github.event.workflow_run.head_sha" in job["with"]["ref"]


def test_the_caller_grants_what_the_reusable_workflow_asks_for():
    perms = load("image.yml")["permissions"]
    assert perms == {"contents": "read", "packages": "write"}
