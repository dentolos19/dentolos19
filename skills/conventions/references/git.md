# Git

## Commits

Follow [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/), even when the older history in one of my repositories does not.

- Write the subject as `<type>(<scope>): <description>`, such as `docs: add README.md` or `feat(auth): support passkeys`. The scope is optional and names the part of the codebase that changed.
- Use `feat` for new features and `fix` for bug fixes. Otherwise, use `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`, or `revert`.
- Write the description as an imperative action, starting in lowercase and without a trailing period.
- Mark breaking changes with `!` before the colon, such as `feat(api)!: remove v1 endpoints`. Add a `BREAKING CHANGE: <description>` footer when the subject does not explain what broke or how to migrate.
- Add a body when the subject alone does not explain the change: one or two short paragraphs on what changed and why, in plain language.
- Do not hard-wrap the body. Write each paragraph on a single line.

## Branches

Follow [Conventional Branch](https://conventionalbranch.org/) when creating a branch, with additional types.

- Name it `<type>/<description>`, such as `feature/add-login-page` or `fix/issue-25-header-overlap`. Include the issue number when there is one.
- Use `feature` for new features, `fix` for bug fixes, `security` for security fixes, `hotfix` for other urgent fixes, `prepare` for preparing a release (`prepare/v1.2.0`), and `chore` for everything else.
- Use only lowercase letters, numbers, and single hyphens between words. Use dots only in version numbers.
- Keep `main` as the trunk branch, without a prefix.

## Issues

- Write issue titles in Title Case describing the feature or bug.
- Keep descriptions approachable rather than overly technical.
- Wrap code names in backticks and reference related issues or PRs in parentheses like `(#25)`.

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

- Write PR titles in Title Case as a feature or a fix, like `Case Region Improvements` or `Agentic Integration`.
- Keep descriptions approachable rather than overly technical.
- Start each change bullet with a past-tense verb (`Added`, `Fixed`, `Updated`), wrap code names in backticks, and reference issues in parentheses like `(#25)`.
- Include `### Breaking Changes` only when there are breaking changes.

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

- Tag each release `release/vX.Y.Z` and title it `Release X.Y.Z`. Rolling prerelease tags (`release/preview`, `release/dev`) and milestone tags (`submission`, `iteration/<name>`) sit alongside versioned release tags.
- Add an optional intro line above `## 🎉 What's Changed` to thank contributors or warn about a big update.
- Start each bullet with a past-tense verb (`Added`, `Fixed`, `Updated`), wrap code names in backticks, and reference issue or PR numbers in parentheses like `(#25)`.
- Include `### ⚠️ Breaking Changes` only when there are breaking changes.
- Close with the full comparison link.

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

- Set the about description to a short, direct, one-sentence description of the product or purpose.
- Set the homepage to a verified public project URL, such as the custom domain declared by its deployment configuration.
- For topics, use lowercase, single-word topics. Include languages, major frameworks, platforms, and concise product-domain terms. Add `concept` to [concept projects](projects.md#projects).
- Remove stale, misspelled, redundant, or speculative topics when replacing the topic set. Do not include frameworks the repository does not depend on, redundant tags like `web`, or incidental ones like `css`.
- Enable secret scanning and push protection for eligible repositories.
- Add `.github/SECURITY.md` (`# Security Policy`) covering private email reporting, and supported versions.
- To update settings on an archived repository, unarchive it, apply the edits, and archive it again. GitHub disables push protection when a repository is archived, so secret scanning alone is the expected state for archived repositories.

For GitHub Actions workflows, see [Configuration](configuration.md#github-actions).
