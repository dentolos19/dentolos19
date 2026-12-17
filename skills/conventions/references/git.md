# Git

## Commits

- Write the subject as a past-tense action in sentence case without a trailing period, such as `Added README.md` or `Updated authentication system`.
- Add a body when the subject alone does not explain the change: one or two short paragraphs on what changed and why, in plain language.
- Do not hard-wrap the body. Write each paragraph on a single line.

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

- Tag each release `vX.Y.Z` and title it `Release X.Y.Z`.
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

**Full Changelog**: https://github.com/<owner>/<repo>/compare/vOLD...vNEW
```

## GitHub

- Set the about description to a short, direct, one-sentence description of the product or purpose.
- Set the homepage to a verified public project URL, such as the custom domain declared by its deployment configuration.
- For topics, use lowercase, single-word topics. Include languages, major frameworks, platforms, concise product-domain terms the repository actually uses, and context topics such as `hackathon`, `assignment`, `experimental`, `personal`, `community`, and `club`.
- Remove stale, misspelled, redundant, or speculative topics when replacing the topic set. Do not include frameworks the repository does not depend on, redundant tags like `web`, or incidental ones like `css`.
- Enable secret scanning and push protection for eligible repositories.
- Add `.github/SECURITY.md` (`# Security Policy`) covering private email reporting, and supported versions.
- To update settings on an archived repository, unarchive it, apply the edits, and archive it again. GitHub disables push protection when a repository is archived, so secret scanning alone is the expected state for archived repositories.

For GitHub Actions workflows, see [Configuration](configuration.md#github-actions).
