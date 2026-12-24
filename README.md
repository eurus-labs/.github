# .github

Organization-wide defaults for [eurus-labs](https://github.com/eurus-labs).

| File | What GitHub does with it |
| ---- | ------------------------ |
| [`profile/README.md`](profile/README.md) | Shows it on the organization's profile page. |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | Links it from new issues and pull requests in every repository without its own. |
| [`SECURITY.md`](SECURITY.md) | Uses it as the security policy of every repository without its own. |
| [`.github/ISSUE_TEMPLATE/`](.github/ISSUE_TEMPLATE/) | Offers these issue forms (bug report, feature request, agent task) in every repository without its own `ISSUE_TEMPLATE` folder. |
| [`pull_request_template.md`](pull_request_template.md) | Pre-fills new pull requests in every repository without its own template. |
| [`.github/workflows/commits.yml`](.github/workflows/commits.yml) | Reusable check: Conventional Commits, no AI or tool attribution, GitHub no-reply identities. It is meant to be called at a `v1` tag, which does not exist yet, and no repository calls it today. |
| [`.github/workflows/ci.yml`](.github/workflows/ci.yml) | Checks this repository's own pull requests and reports the required `verify` check. |
| [`.github/scripts/check_layout.py`](.github/scripts/check_layout.py) | Nothing by itself: `ci.yml` runs it to check that each default file is where GitHub reads it and can be parsed. |
| [`renovate-config.json`](renovate-config.json) | Nothing: a shared Renovate preset, prepared but not in use. |

A repository's own file always wins: these defaults only fill gaps. Skills, for example, has its own
`CONTRIBUTING.md`, so the one here does not apply there.

Agent instructions are not inherited from this repository. A repository started with
`copier copy gh:eurus-labs/Template <dir>` takes later
[Template](https://github.com/eurus-labs/Template) releases with `copier update`, run by a person or an
agent and reviewed as a pull request. A repository made earlier or with "Use this template" gets no
updates. Renovate is not in use.
