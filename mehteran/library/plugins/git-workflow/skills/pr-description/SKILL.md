---
name: pr-description
description: Writes the title and description of a pull request from the commits and the diff of a branch. Use when the user asks for a pull request, a merge request or its description.
---

# Write a pull request description

1. Find the branch that the pull request goes into (usually `main`). Read `git log --oneline <base>..HEAD` and `git diff <base>...HEAD --stat`, then the diff of the important files.
2. Write the title: at most 70 characters, what the change does, in the style of the repository's earlier pull requests.
3. Write the description with these parts:
   - **What:** the change in two or three sentences, for a reviewer who has not seen the work.
   - **Why:** the problem that it solves, with the link of the issue when there is one.
   - **How to check:** the commands that run the tests, or the steps that show the new behavior.
   - **Risks:** what could break, data that changes, and what was not tested.
4. Keep it true to the diff: do not describe a change that is not in it.
5. Show the text. Create the pull request only when the user asks for it.
