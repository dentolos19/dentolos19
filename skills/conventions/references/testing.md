# Testing

Write tests that catch real bugs. A few that catch real regressions are worth more than hundreds that restate the code.

Every test must protect behavior, a rule the system depends on, or an explicit contract. A change to configuration, copy, styling, or internals should only break a test when it breaks one of those.

## Before Writing a Test

- What realistic bug would make it fail?
- Would an intentional, correct change also make it fail?
- Does another test already cover this?
- Does it run the code it claims to check?

Skip the test when it would not catch a real bug.

## Writing Tests

- **Real Code**: Call the actual function, endpoint, command, or component, and check what comes out: returned data, saved state, side effects, denied access, or errors.
- **One Behavior**: Check one behavior per test, and name the test after the expected outcome.
- **Edges and Failures**: Cover limits, invalid input, unauthorized access, and duplicate operations, not only the normal path.
- **Known Answers**: Compare against a known result instead of repeating the code's own formula.
- **Few Mocks**: Mock only external services and system boundaries, never the code being tested.
- **Small Setup**: Create only the data the test needs.
- **Same Result Every Time**: Control time, randomness, and external services, and do not depend on test order.
- **Configuration**: Read configurable values from their source instead of hard-coding them. Set them inside the test when checking a calculation or threshold.

## What Not to Test

- Configuration values or reference data against a copy of themselves.
- Internal structure, method names, or source text.
- Markup, CSS classes, and exact wording.
- Values returned by a mock.
- What the language, framework, or a dependency already guarantees.

Test these only when they are a contract, such as an API schema, a database constraint, or an accessibility requirement.

## Tests That Cannot Fail

Make sure a test fails when the behavior is wrong. Watch for:

- Expected errors that are caught without failing when no error happens.
- Assertions inside branches, loops, or callbacks that may never run.
- Lookups with invalid identifiers that always come back empty.
- Assertions on constants, or assertion functions used incorrectly.

## Reviewing Existing Tests

- Remove tests that protect nothing, rewrite brittle ones, and merge duplicates.
- Keep unit, integration, and end-to-end tests that catch different failures.
- Never remove or weaken a test because it fails. Find the cause first.
- Confirm that no meaningful coverage was lost, and report what was removed and why.

## Running Tests

- Use disposable databases and environments, and never run destructive tests against production data.
- Do not leave skipped, commented-out, or undiscovered tests behind.
