---
name: bug-fix
description: Fixes a bug by first making it happen in a test, then finding its cause and making the smallest change that removes it. Use when the user reports an error, a crash or a wrong result in code.
---

# Fix a bug

1. Read the report. Write down in one sentence what happens and what should happen instead. If the report does not say how to make the bug happen, ask for the steps, the input or the error message.
2. Make the bug happen before you change code. Write a test that fails because of the bug, or a short command that shows it. Run it and keep its output.
3. Find the cause, not only the place where the error appears. Follow the wrong value back to where it is made. Read the code around it and the tests that cover it.
4. Make the smallest change that removes the cause. Keep the style of the code around it. Do not clean up or add features in the same change.
5. Run the test from step 2: it must pass now. Then run the other tests of the part that you changed.
6. Report:
   - the cause, in one or two sentences;
   - what you changed, with the file and the line;
   - the test that shows the fix, and the tests that you ran, with their result.

If a test still fails, show its output as it is and say what you do not know yet.
