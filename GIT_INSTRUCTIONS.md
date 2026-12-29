# Git repository instructions

## Identity

Every commit in this repository is authored and committed by the same
identity. Set it in the repository local configuration so it overrides any
global setting:

```bash
git config user.name "OumaCavin"
git config user.email "cavin.otieno012@gmail.com"
```

Verify it with:

```bash
git config user.name
git config user.email
```

## Commit message format

Every commit message follows the conventional format:

```
<type>(<scope>): <description>
```

The description is written for a human. It states what the change does, in
the imperative mood, with no full stop at the end.

### Types

| Type | Use it for |
| --- | --- |
| `feat` | A new feature for the user |
| `fix` | A bug fix |
| `docs` | Documentation only changes |
| `style` | Formatting changes that do not affect behaviour |
| `refactor` | A change that neither fixes a bug nor adds a feature |
| `perf` | A performance improvement |
| `test` | Adding or correcting tests |
| `build` | Build system, dependencies or deployment configuration |
| `ci` | Continuous integration and deployment pipelines |
| `chore` | Maintenance that does not touch source code or tests |

### Scopes

Use the part of the codebase the change touches:

`appointments`, `contact`, `medical`, `settings`, `templates`, `static`,
`deploy`, `ci`, `docs`, `readme`, `admin`, `models`, `forms`, `tests`.

### Examples

```bash
git commit -m "feat(appointments): store booking requests in the database"
git commit -m "fix(contact): correct the WhatsApp link format"
git commit -m "docs(readme): add the deployment walkthrough"
git commit -m "ci(deploy): verify the health endpoint after each release"
git commit -m "refactor(settings): read the database from the environment"
```

### Rules

- One logical change per commit.
- The subject line stays under 72 characters.
- Never use generated text such as a message identifier, "WIP" or "Update
  files".
- Never reference a third party platform or tool in a file, identifier,
  manifest or log prefix.
- All code, comments, documentation and user facing text are in English.
- Attribute every file to Cavin Otieno.

## Publishing a release

```bash
git add -A
git commit -m "feat(appointments): store booking requests in the database"
git push origin main
```

The push triggers the CI pipeline in `.github/workflows/ci.yml`. When every
check passes, the deployment workflow publishes the new release.

## Working with a remote

```bash
git remote set-url origin https://github.com/OumaCavin/clinic.git
git remote -v
```

Never place a personal access token in the repository, in a script or in a
committed file. Store it in the credential helper, in a secret manager or as
a repository secret in GitHub Actions.
