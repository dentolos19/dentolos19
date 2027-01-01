# Git

## Commits

Follow [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/) even if older repo history does not.

- **Subject**: `<type>(<scope>): <description>` (optional scope; imperative, lowercase start, no trailing period), such as `docs: add README.md` or `feat(auth): support passkeys`.
- **Types**: `feat` (new features), `fix` (bug fixes), `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`, `revert`.
- **Breaking Changes**: Add `!` before `:` (such as `feat(api)!: remove v1 endpoints`), plus a `BREAKING CHANGE: <description>` footer when migration or impact needs explanation.
- **Body**: Add one or two short plain-language paragraphs when the subject alone is not enough; never hard-wrap (keep each paragraph on one line).

## Branches

Follow [Conventional Branch](https://conventionalbranch.org/) with extra types.

- **Format**: `<type>/<description>` in lowercase, numbers, and single hyphens (dots only in versions), including issue numbers when present (such as `feature/add-login-page` or `fix/issue-25-header-overlap`).
- **Types**: `feature`, `fix`, `security`, `hotfix`, `prepare` (release prep, such as `prepare/v1.2.0`), `chore`.
- **Trunk**: Keep `main` without a prefix.

## Issues

- Use Title Case titles describing the feature or bug.
- Keep descriptions approachable, wrap code names in backticks, and reference issues/PRs in parentheses like `(#25)`.

### Feature Template

```markdown
## Summary

<One or two short sentences on what is needed and why.>

## Requirements

- <Clear, testable outcome or constraint.>
```

### Bug Template

```markdown
## Summary

<One or two short sentences on what is broken and its impact.>

## Reproduction Steps

1. <Step to trigger the issue.>

## Expected Behavior

<What should happen.>

## Actual Behavior

<What happens instead, including any relevant error or `code_name`.>
```

## Pull Requests

- Use Title Case titles describing the feature or fix (such as `Case Region Improvements` or `Agentic Integration`).
- Keep descriptions approachable; start change bullets with past-tense verbs (`Added`, `Fixed`, `Updated`), wrap code names in backticks, and reference issues like `(#25)`.
- Include `### Breaking Changes` only when breaking changes exist.

### Template

```markdown
## Summary

<One or two short sentences on what changed and why.>

Closes #<number>

## What's Changed

- Added <feature or change> with `code_name` (#25)
- Fixed <bug or behavior> (#26)
- Updated <component or config> (#27)

### Breaking Changes

- <What broke and how to migrate.>
```

## Releases

- **Tags and Titles**: Tag `release/vX.Y.Z` and title `Release X.Y.Z`; rolling prereleases (`release/preview`, `release/dev`) and milestones (`submission`, `iteration/<name>`) sit alongside them.
- **Notes**: Optional intro line above `## 🎉 What's Changed`; past-tense bullets (`Added`, `Fixed`, `Updated`) with backticked code names and `(#25)` refs; include `### ⚠️ Breaking Changes` only when applicable; end with the full comparison link.

### Template

```markdown
<Optional intro line, such as thanks to contributors or a warning for big updates.>

## 🎉 What's Changed

- Added <feature or change> with `code_name` (#25)
- Fixed <bug or behavior> (#26)
- Updated <component or config> (#27)

### ⚠️ Breaking Changes

- <What broke and how to migrate.>

**Full Changelog**: https://github.com/<owner>/<repo>/compare/release/vOLD...release/vNEW
```

## GitHub

- **About**: One short, direct sentence on the product or purpose.
- **Homepage**: Verified public project URL (such as its deployed custom domain).
- **Topics**: Lowercase, single-word topics only:
  - Include languages, major frameworks, platforms, concise domain terms, and `concept` for [concept projects](projects.md#projects).
  - Remove stale, misspelled, redundant (`web`), incidental (`css`), or unused framework topics.
- **Security**: Enable secret scanning and push protection where eligible, and add `.github/SECURITY.md` (`# Security Policy`) covering private email reporting and supported versions.
- **Archived Repositories**: Unarchive, edit, and re-archive to change settings; GitHub disables push protection on archive, so secret scanning alone is expected.

For GitHub Actions workflows, see [Configuration](configuration.md#github-actions).
