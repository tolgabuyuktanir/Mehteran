---
name: changelog
description: Writes the notes of a release from the commits since the last version, grouped for the users of the software. Use when the user asks for release notes, a changelog or what changed since a version.
---

# Write release notes

1. Find the range: the last tag (`git describe --tags --abbrev=0`) up to `HEAD`, or the versions that the user names. Read `git log --no-merges --format='%h %s' <from>..<to>`.
2. Leave out commits that do not change anything for a user: formatting, tests only, and changes that a later commit in the range undoes.
3. Group the rest:
   - **New**
   - **Changed**
   - **Fixed**
   - **Security**
   - **Removed**
   Leave out an empty group.
4. Write each line for a user, not for a developer: what they can do now, or what works now. Keep the short commit hash at the end of the line.
5. Put a change that breaks something for existing users first, and say what they must do.
6. Follow the style of an existing CHANGELOG.md when the repository has one. Show the text before you write it to a file.
