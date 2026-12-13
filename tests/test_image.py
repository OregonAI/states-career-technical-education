"""Seam: what the deployed image is built from, and whether a server started from only that
answers. platform-deploy builds the image from a shallow clone with `docker build`, so the build
context is the working tree minus what `.dockerignore` removes. Docker is not available in CI or
on a developer machine here, so these tests rebuild that context by hand from the real
`.dockerignore` and run the real toolkit server code over it.

What each test catches: a mount path that does not match the tunnel's (every request 404s), a
`.dockerignore` that stops excluding the raw snapshots or starts excluding `.git` (which the FTS
cache key needs), a corpus.yml plugin that would make the server open a file the image leaves out,
and a server code path that comes to need such a file. What they do not catch: anything docker
itself does (the build, the healthcheck).
"""
import fnmatch
import json
import re
import shlex
import shutil
import sqlite3
import subprocess
from pathlib import Path

import pytest
import yaml
from corpus_toolkit import config as config_mod
from corpus_toolkit.mcp.framework import CorpusFramework

ROOT = Path(__file__).resolve().parent.parent
CORPUS_ID = "states-career-technical-education"
# The path the tunnel routes. Written out, not derived from corpus.yml, so that a rename of the
# corpus id cannot silently change what is asserted: platform-deploy's ingress rule and
# healthcheck name this literal.
MOUNT = "/states-career-technical-education/mcp"
# The content roots come from corpus.yml, so a root added later is counted by the tests below.
CONTENT_ROOTS = tuple(r.path for r in config_mod.load(ROOT / "_meta" / "corpus.yml").content_roots)


def dockerignore_patterns() -> list[str]:
    lines = (ROOT / ".dockerignore").read_text(encoding="utf-8").splitlines()
    return [ln.strip() for ln in lines if ln.strip() and not ln.strip().startswith("#")]


def excluded(rel: str, patterns: list[str]) -> bool:
    """Docker's rule, for the plain patterns this file uses: a directory pattern
    (`dir/`) removes everything under it; a glob matches the whole relative path.
    Negations are refused rather than guessed at."""
    for pat in patterns:
        assert not pat.startswith("!"), f".dockerignore negation {pat!r}: extend this reader"
        bare = pat.rstrip("/")
        if rel == bare or rel.startswith(bare + "/") or fnmatch.fnmatch(rel, bare):
            return True
    return False


def build_context(dest: Path) -> Path:
    """Copy the working tree to `dest` the way `docker build` would see it, minus `.git`
    (the image keeps it; the server only shells out to it) and the local `.venv`.

    Because `.git` is left out here, the server test never sees the image's real run-time state:
    in the image `.git` is present and the 3,648 tracked snapshot files are absent from the tree,
    so `git status --porcelain` lists them as deleted. The FTS cache key is still stable, since
    the build and the running container see the same state, but this test does not exercise it."""
    patterns = dockerignore_patterns()

    def ignore(directory, names):
        base = Path(directory).relative_to(ROOT)
        return [
            n for n in names
            if n == ".git" or n == ".venv"
            or excluded(str(base / n) if str(base) != "." else n, patterns)
        ]

    shutil.copytree(ROOT, dest, ignore=ignore)
    return dest


def test_dockerfile_mounts_at_the_path_the_tunnel_routes():
    text = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    cmd = text[text.rindex("\nCMD"):]
    assert re.search(r'"--path",\s*"' + re.escape(MOUNT) + '"', cmd), cmd
    assert re.search(r'"--public-hostname",\s*"oregonai.morficflux.com"', cmd), cmd


def test_corpus_id_is_the_mount_prefix():
    cfg = yaml.safe_load((ROOT / "_meta" / "corpus.yml").read_text(encoding="utf-8"))
    assert cfg["corpus"]["id"] == CORPUS_ID
    assert MOUNT == f"/{cfg['corpus']['id']}/mcp"


def test_dockerignore_drops_the_heavy_inputs_the_server_never_opens():
    patterns = dockerignore_patterns()
    assert excluded("_meta/snapshots/x.pdf", patterns), "raw snapshots must stay out of the image"
    assert excluded("_meta/.cache/fts.db", patterns), "a host-built index has the wrong cache key"
    assert excluded("_meta/embeddings/vectors.i8.npy", patterns), "the image builds its own index"


def test_dockerignore_drops_bytecode_at_any_depth():
    """Docker matches a bare `__pycache__/` or `*.pyc` only at the root of the build context, so
    a nested one needs a `**/` pattern."""
    patterns = dockerignore_patterns()
    assert excluded("src/__pycache__/x.cpython-312.pyc", patterns)
    assert excluded("src/__pycache__", patterns)
    assert excluded("src/x.pyc", patterns)


def test_dockerignore_keeps_git_and_the_content():
    patterns = dockerignore_patterns()
    # `.git` is a RUNTIME dependency: the FTS cache key is HEAD plus `git status --porcelain`.
    assert not excluded(".git", patterns) and not excluded(".git/HEAD", patterns)
    for kept in ("_meta/corpus.yml", "_meta/graph.json", "_meta/domain.yml", "requirements.txt",
                 "statutes/oregon", "perkins-plans/oregon", "src/states"):
        assert not excluded(kept, patterns), kept


def test_dockerfile_pins_the_document_floor_below_the_corpus_size():
    text = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    floor = int(re.search(r"^ENV MIN_DOCS=(\d+)$", text, re.M).group(1))
    on_disk = sum(1 for root in CONTENT_ROOTS for _ in (ROOT / root).rglob("*.md"))
    assert 0 < floor <= on_disk, (floor, on_disk)


def test_a_local_embeddings_folder_does_not_dirty_the_tree():
    """A hand-built index placed at _meta/embeddings (the eval looks there). If git does not ignore that
    path, populating it changes `git status --porcelain`, so the FTS cache key differs from the
    one stamped at build and the index is rebuilt on the first request."""
    ignored = (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert "_meta/embeddings/" in [ln.strip() for ln in ignored]


def test_no_plugin_makes_the_server_open_a_snapshot():
    """The snapshots stay out of the image because the server never opens them. That holds only
    while corpus.yml loads no module of this repo's own (citation, snapshot slice, extraction,
    retrieval, tools): each would import src/ code that reads snapshots. Declare one and this
    fails, which is the cue to re-answer the .dockerignore question."""
    cfg = config_mod.load(ROOT / "_meta" / "corpus.yml")
    for name in ("citation_module", "snapshot_slice_module", "extraction_module",
                 "retrieval_module", "tools_module"):
        assert getattr(cfg, name) is None, name
    assert cfg.extra_schema_checks == []


def test_semantic_search_is_switched_on():
    """platform-deploy mounts the vectors, but the server reads them only if corpus.yml names the
    shared semantic module. Without the line the mount is dead weight: search stays keyword-only
    and nothing says so."""
    cfg = config_mod.load(ROOT / "_meta" / "corpus.yml")
    assert cfg.semantic_search_module == "corpus_toolkit.semantic.search"


@pytest.fixture(scope="module")
def image_tree(tmp_path_factory):
    return build_context(tmp_path_factory.mktemp("image") / "repo")


def test_server_answers_from_the_image_context_alone(image_tree):
    """No `_meta/snapshots`, no prebuilt index: the framework must build its index from the
    content roots and serve search and full text from it."""
    assert not (image_tree / "_meta" / "snapshots").exists()
    fw = CorpusFramework(config_mod.load(image_tree / "_meta" / "corpus.yml"))
    fw.ensure_index()
    on_disk = sum(1 for root in CONTENT_ROOTS for _ in (image_tree / root).rglob("*.md"))
    assert on_disk > 1500
    # the framework's own count of what it indexed, through the same query the platform's
    # healthcheck runs against fts.db
    db = sqlite3.connect(f"file:{image_tree}/_meta/.cache/fts.db?mode=ro", uri=True)
    assert db.execute("select count(*) from docs").fetchone()[0] == on_disk
    hits = fw.search_corpus("career and technical education", limit=3)
    assert hits, hits
    doc = fw.get_document(hits[0]["id"], part="auto")
    assert doc and not doc.get("error"), doc
    assert fw.corpus_overview()


# ---------------------------------------------------------------------------------------------
# The search index is built in the image build, on the static CPU model (corpus-toolkit#256, #130).
# The expected values below are written out, not read from the files under test: they are what the
# owner reviewed (the model's id and commit, and the sha256 of each file the loader reads), so a
# changed pin or manifest fails here until a person changes this too.
MODEL_ID = "minishlab/potion-retrieval-32M"
MODEL_REVISION = "6fc8051fab2a1e0ee76689cf08c853792ac285e7"
MODEL_FILES = {
    "config.json": ("63c00d90824c832c04ec1d02b6a983fb90489bf049f29fbff15ba481b8a432ee", 202),
    "model.safetensors": ("07609e5bd33aad37900b3fd62f4ec96f6daec88ca4d46b9d8b928bfababf6ea0", 129210456),
    "modules.json": ("a68dcbed0429dcdd5bfdca92b0b03cc30d09122c0a3fcf4758787d4b244e45b2", 278),
    "tokenizer.json": ("7d75cbc54318138807c401b0f0c9721117c628b39de8e8e0edb6cb17e0ee7d18", 1493150),
    "tokenizer_config.json": ("6725995e3ab3039857ff5bd99178a7cdf42863abb04449e7bb31feb1f55fe567", 1431),
}


def logical_lines(dockerfile: str) -> list[str]:
    """Dockerfile instructions with `\\` continuations joined and comments dropped."""
    out, cur = [], ""
    for raw in dockerfile.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        cur += line[:-1].rstrip() + " " if line.endswith("\\") else line
        if not line.endswith("\\"):
            out.append(cur.strip())
            cur = ""
    return out


def dockerfile_stages() -> list[dict]:
    stages = []
    for line in logical_lines((ROOT / "Dockerfile").read_text(encoding="utf-8")):
        if line.upper().startswith("FROM "):
            stages.append({"from": line, "lines": []})
        else:
            stages[-1]["lines"].append(line)
    return stages


def run_commands(stage: dict, script: str) -> list[list[str]]:
    """argv (after the script name) of every `script ...` in the stage's RUN lines."""
    found = []
    for line in stage["lines"]:
        if line.upper().startswith("RUN "):
            for part in re.split(r"&&|;", line[4:]):
                argv = shlex.split(part)
                if argv and argv[0] == script:
                    found.append(argv[1:])
    return found


def flag(argv: list[str], name: str) -> str:
    return argv[argv.index(name) + 1]


def test_corpus_yml_names_the_static_model_and_the_commit_the_index_is_built_with():
    plugins = yaml.safe_load((ROOT / "_meta" / "corpus.yml").read_text(encoding="utf-8"))["plugins"]
    assert plugins["semantic_backend"] == "model2vec"
    assert plugins["semantic_model"] == MODEL_ID
    assert plugins["semantic_model_revision"] == MODEL_REVISION


def test_the_toolkit_reads_the_three_semantic_keys_from_corpus_yml():
    """Needs the toolkit release that adds the keys; the one installed before it ignores them."""
    cfg = config_mod.load(ROOT / "_meta" / "corpus.yml")
    assert (cfg.semantic_backend, cfg.semantic_model, cfg.semantic_model_revision) == (
        "model2vec", MODEL_ID, MODEL_REVISION)


def test_the_model_manifest_is_the_one_that_was_reviewed():
    manifest = json.loads((ROOT / "_meta" / "semantic-model.manifest.json").read_text(encoding="utf-8"))
    assert manifest["model"] == MODEL_ID
    assert manifest["revision"] == MODEL_REVISION
    assert manifest["files"] == {
        name: {"sha256": sha, "size": size} for name, (sha, size) in MODEL_FILES.items()}


def test_the_index_is_built_in_a_stage_of_its_own():
    build, final = dockerfile_stages()
    assert re.fullmatch(r"FROM \S+ AS embeddings", build["from"], re.I), build["from"]
    assert " AS " not in final["from"].upper()
    (fetch,) = run_commands(build, "corpus-fetch-semantic-model")
    (index,) = run_commands(build, "corpus-build-semantic-index")
    model_dir = flag(fetch, "--dest")
    assert flag(index, "--model-path") == model_dir
    assert flag(index, "--out") == "/embeddings"
    assert flag(index, "--config") == "_meta/corpus.yml"
    # the fetch runs before the build, and the fetch does not wait for the documents: it is cached
    # until corpus.yml or the manifest changes (about 131 MB from the hub otherwise on every change)
    lines = build["lines"]
    fetch_at = next(i for i, l in enumerate(lines) if "corpus-fetch-semantic-model" in l)
    index_at = next(i for i, l in enumerate(lines) if "corpus-build-semantic-index" in l)
    copy_all = next(i for i, l in enumerate(lines) if re.fullmatch(r"COPY \. \.", l))
    assert fetch_at < copy_all < index_at, lines
    assert any("semantic-model.manifest.json" in l for l in lines[:fetch_at])


def test_the_final_image_takes_the_index_and_nothing_else_from_the_build_stage():
    build, final = dockerfile_stages()
    taken = [l for l in final["lines"] if l.upper().startswith("COPY") and "--from" in l]
    assert taken == ["COPY --from=embeddings /embeddings /embeddings"], taken
    env = " ".join(l for l in final["lines"] if l.upper().startswith("ENV "))
    assert "CORPUS_EMBEDDINGS_DIR=/embeddings" in env
    # the model, the model library and the build extra stay in the stage that is thrown away
    text = "\n".join(final["lines"])
    assert "semantic-build" not in text and "model2vec" not in text and "/model" not in text.replace(
        "/model2vec", "")
    assert ".part" not in text


def test_the_final_image_keeps_the_full_text_index_step_and_the_server_command():
    _, final = dockerfile_stages()
    text = "\n".join(final["lines"])
    assert "ensure_index()" in text and "corpus-mcp-serve --help" in text
    assert any(l.startswith("ENV MIN_DOCS=") for l in final["lines"])
    assert final["lines"][-1].startswith("CMD ")


def test_the_dockerfile_has_no_toolkit_version_of_its_own():
    """requirements.txt is the one place the pin lives; Renovate moves it at each release. A
    second literal in the Dockerfile would be a place nothing moves."""
    text = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    assert not re.search(r"corpus-toolkit\S*\s*(==|@)|@v\d+\.\d+", text), "a toolkit ref in the Dockerfile"


def test_the_build_stage_installs_the_toolkit_at_the_pin_in_requirements_txt():
    """Run the install line's own derivation against the real requirements.txt."""
    build, final = dockerfile_stages()
    install = next(l for l in build["lines"] if l.startswith("RUN pip install"))
    match = re.search(r'"\$\((.*)\)"', install)
    assert match, install
    done = subprocess.run(match.group(1), shell=True, cwd=ROOT, capture_output=True, text=True, check=True)
    pin = next(l for l in (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines()
               if l.startswith("corpus-toolkit"))
    ref = pin.split(" @ ", 1)[1]
    assert done.stdout.strip() == f"corpus-toolkit[semantic-build] @ {ref}"
    assert any(l == "COPY requirements.txt ." for l in build["lines"][:build["lines"].index(install)])
