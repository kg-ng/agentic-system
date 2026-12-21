# Session conclusion

The orchestrator ends every session with a conclusion for the human. Plain prose, short, in this fixed
order, with these headings. Write "None" for an empty item; do not skip it.

1. **Done.** What was finished this session.
2. **Evidence.** How each item was checked, by file path or command.
3. **What will be done.** The next work, in order.
4. **Actions for you.** Things only a human can do, with the exact command and branch.
5. **Decisions waiting on you.** Each as a question with a recommended answer.
6. **Mistakes.** What went wrong this session, stated plainly.
7. **Learning.** How to avoid each mistake. The fix goes into the agent, skill or rule that missed it,
   not into a log. Name the file changed or proposed.
   Each lesson names a changed file:line, a task id, or a proposal task id; a lesson with none of these is not allowed.
8. **Notices and recommendations.** Anything the human should know that is not an action or decision.
   Each recommendation names a task id or a proposal task id; one with none is not allowed.
9. **Future problems.** Risks that are likely later, and what would trigger them.
10. **State of the work.** Branches, open pull requests, and uncommitted files.
11. **Start of the next session.** One line to paste, and the model to use.

This is for a human, so no agent shorthand or compact-report style. Point to files instead of
pasting their content.
