---
name: code-review
description: Reviews a change (a diff, a branch or a set of files) for bugs, security problems and missing tests, and reports each finding with its place and a concrete failure. Use when the user asks to review, check or look over code.
---

# Review a change

1. Find what changed: the diff that the user gives, or `git diff` against the branch that the change goes into. Read the whole changed functions, not only the changed lines.
2. Look for these, in this order:
   - **Correctness:** wrong conditions, missed cases (empty, none, zero, very large, wrong type), errors that are swallowed, state that two callers share.
   - **Security:** input that reaches a shell, SQL, a file path or HTML without a check; secrets in code or logs; a missing check of rights.
   - **Data:** changes that lose or corrupt stored data; migrations that cannot be undone.
   - **Tests:** a changed behavior without a test; a test that also passes without the change.
   - **Simplicity:** code that repeats a helper that exists already; an abstraction that only one caller uses.
3. Keep only the findings that you can show. For each one give:
   - the file and the line;
   - the defect, in one sentence;
   - a concrete input or state, and the wrong result that it gives.
4. Put the most severe finding first. Say "no findings" when there are none; do not invent small ones to fill the list.
5. Do not change the code unless the user asks for it.
