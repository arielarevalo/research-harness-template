#!/bin/zsh -i

while true; do
    # Find the first task that doesn't have [COMPLETED] across all phase files
    NEXT_TASK=$(grep "^### \*\*Task" validation_plan/phase-*.md | grep -v "\[COMPLETED\]" | head -n 1 | sed 's/^[^:]*://')

    if [ -z "$NEXT_TASK" ]; then
        echo "All tasks completed! No pending tasks found in validation_plan/phase-*.md."
        break
    fi

    echo "========================================================"
    echo "Starting interactive session for: $NEXT_TASK"
    echo "========================================================"

    # Run Claude Code interactively
    # It will execute the prompt, do the work, and then wait for you.
    # You can steer it, or type /exit to finish the task and loop to the next one.
    PROMPT="$(cat master_prompt_claude_code.md)

Your current task is: $NEXT_TASK. Please execute this task. When you are finished, stop and ask me for feedback so I can steer or type /exit."

    claude --permission-mode bypassPermissions "$PROMPT"

    echo "Session exited. Moving to the next task..."
    sleep 1
done
