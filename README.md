# maintainer-triage

A tiny, dependency-free tool that tells an open-source maintainer what
needs attention first in a GitHub repository.

It fetches the open issues and pull requests and groups them into:

- **Needs a first response** — nobody has commented yet
- **Unlabeled** — no labels, so they are hard to route
- **Stale** — no activity for N days (default 30)

## Usage

Requires Python 3.10+. No dependencies.

```bash
python3 maintainer_triage.py owner/repo
python3 maintainer_triage.py owner/repo --stale-days 14
```

Works unauthenticated for public repositories. Set `GITHUB_TOKEN` to
raise the API rate limit or to read private repositories:

```bash
GITHUB_TOKEN=ghp_... python3 maintainer_triage.py owner/repo
```

Output is Markdown, so it drops straight into a weekly maintainer note
or a scheduled CI job summary.

## Example

```markdown
# Maintainer triage: octocat/hello-world

3 open item(s) total.

## Needs a first response (1)

- [issue #12] Crash on startup (https://github.com/octocat/hello-world/issues/12)
```

## Tests

```bash
python3 -m unittest discover -s tests
```

## License

MIT
