# State Career and Technical Education Policy

> ## NON-AUTHORITATIVE: AI-friendly reference only
> Curated copies, not official text. Always verify at the official source linked in
> each document. See [DISCLAIMER.md](DISCLAIMER.md).

How state governments govern career and technical education (CTE), including their Perkins V
state plans, as full text an AI agent can search and compare across states. The states held are
the files in [`_meta/sources/`](_meta/sources) (named in `llms.txt`).

Part of the OregonAI civic corpus platform, built on
[corpus-toolkit](https://github.com/OregonAI/corpus-toolkit), and the second proof of a repeatable
pattern after [states-government-it](https://github.com/OregonAI/states-government-it): a new policy
domain is a new repo with its own [`_meta/domain.yml`](_meta/domain.yml) and seed lists, and no new
shared code. It is corpus 1 of six planned postsecondary policy corpora.

Status: **scaffold.** The domain pack, configuration, layout and gates are in place with zero documents.
Oregon is next, then Washington, Wisconsin and Minnesota. [STATUS.md](STATUS.md) has the current counts.

| Entry point | For |
|---|---|
| [_meta/domain.yml](_meta/domain.yml) | Scope, inclusion test, CTE term list, tag vocabulary |
| [_meta/sources/](_meta/sources) | The seed list: one file per state |
| [CLAUDE.md](CLAUDE.md) | Rules for agents working here |
| [llms.txt](llms.txt) | Machine-readable index |
| [STATUS.md](STATUS.md) | Generated health: freshness, coverage |
| [docs/playbook-add-a-jurisdiction.md](docs/playbook-add-a-jurisdiction.md) | How a jurisdiction is added, from what the waves did |
| [docs/research/](docs/research/) | Prior art, source availability, domain taxonomy |

## Local setup

```
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
env -u PYTHONPATH scripts/gates.sh
```

## License
Content (curated government material): CC0-1.0. Tooling, structure, metadata: MIT.
See [LICENSE](LICENSE).
