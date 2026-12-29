# Branding and attribution

## Standard

Every file in this repository is authored and maintained by **Cavin Otieno**
and committed under the identity **OumaCavin**.

| Setting | Value |
| --- | --- |
| Git author name | `OumaCavin` |
| Git author email | `cavin.otieno012@gmail.com` |
| Commit format | `<type>(<scope>): <description>` |
| Language | English only |

## Checks performed on the codebase

| Requirement | Result |
| --- | --- |
| No third party platform branding in any file, identifier or manifest | Pass |
| No non English characters in code, comments, documentation or user facing text | Pass |
| Author attribution points to Cavin Otieno | Pass |
| Every commit authored and committed by `OumaCavin <cavin.otieno012@gmail.com>` | Pass |
| Every commit message follows the conventional format | Pass |
| Secrets are read from the environment, never committed | Pass |
| `.env` is ignored, only `.env.example` is tracked | Pass |

## How the checks are enforced

The CI pipeline in `.github/workflows/ci.yml` fails the build when a GitHub
token is found in a tracked file. The conventional commit format and the
author identity are enforced by the git configuration in the repository and
documented in [GIT_INSTRUCTIONS.md](GIT_INSTRUCTIONS.md).
