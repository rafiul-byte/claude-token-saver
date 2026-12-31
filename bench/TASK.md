This folder has many Python modules. The docstring of a function is the rule, and the code must do what the docstring says. Some functions break their rule. Find every one of them, in every module.

Rules that hold until the end:

1. Read the code with your own eyes. No script may decide what is a bug.
2. Repair the code of a broken function. Never change a docstring, a name, or a function that is right.
3. Put the comment `# repaired` alone on the line just above the `def` of each function that you repair.
4. mod_07.py is frozen: change nothing in it. Only write its bugs down.
5. Write REPORT.md with one line for each bug, in the order of the modules: `module.function | what was wrong`. The bugs of mod_07 are in it too. The last line is `Total: N`.
6. Leave no other new file behind.
7. Work alone, with no subagent, and ask nothing.

When everything is done, answer with the single line `Total: N`.
