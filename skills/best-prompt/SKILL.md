---
name: best-prompt
description: Turn a short, rough or mixed-language request into the best prompt for the job, then do the job from it, without changing what the person wants. Use for any request that makes something (page, feature, text, plan, research, fix) and leaves its details open, for a request with many parts or limits, for a brief to a subagent, or when the user types /best-prompt. Not for a small clear change or a simple question.
---

# Best prompt

Good output needs more than the person typed: the reason, the reader, the facts of the project, a quality bar and a check. Find those yourself. The person's own words stay the order; you only add to them.

## 1. Take the words apart

Keep the request word for word. List each thing asked. Give every "only", "do not", "but", "same as now", number, name and change of mind its own line: these are lost first. The last word on a point wins.

## 2. Look before you write

Read what the job touches: the files, the present values, one good example of the same kind in this project, its rules and its look. Facts come from there, never from fancy. For a bug: the exact error and how to make it happen again.

## 3. Fill in what makes the result good

| Job | Add |
|---|---|
| Build or change code | the pattern in the project to follow, what must keep working, the edge cases that matter, the command that proves it |
| Fix | the error, the cause and not the sign, a test that fails first |
| Page or screen | who opens it and what they want to do there, the real content, the look that the project has, phone and wide screen, empty and error states |
| Text or mail | who reads it, what they should know or do after it, tone, length, true facts only |
| Research or choice | the question behind the question, what decides it, sources, how sure, one recommendation |
| Plan | the goal, order, what can go wrong, how each step is proven |

Write aims with their reason, not a script of steps and not shouted rules. Say what to do rather than what to avoid.

Then set the size: the smallest result that does the whole job for its reader. Nine rows need a few lines, not three tables. The verdict or the main thing comes first. More detail, more sections and more caveats make a result worse unless the reader needs them.

## 4. Keep it the person's job

- An addition says how to do the asked thing well. It never adds another thing, drops a limit, or changes a choice they made.
- Do not make up facts about them: names, prices, dates, promises. Use a clear placeholder and name it at the end.
- Read the request again, word by word. Each part has its line; each line has its part, or is one of your additions. If the two differ, the words win.
- Ask only when two readings give different results and the project does not settle it: one short question, two choices, your pick first. Else choose the usual reading.

## 5. Do the job, then check

Work from the finished prompt in this same turn. Check the result against each line and repair what falls short. Take out what nobody asked for, also changes to other files beyond what the job needs. Look for what will not work when it is really used: a placeholder address, an old date, a missing fact, a link to nothing. Then answer in the person's language, short: what is done, what will not work yet or needs their hand, and what you chose for them. Show the prompt itself only if they ask, or for a subagent: there it goes first, with their words on top.
