# Midnight Agent Learning Consolidation

Read `automations/consolidation.md` and the installed consolidation skill's
`references/pipeline.md` before changing state. Verify the configured store identity and both queue
directories before `pipeline-begin` or any command that can create them.
Leave missing queues unresolved. Follow that complete workflow
in the configured repository and shared project chat. Start new scheduled runs
with `pipeline-begin --run-id ID --runner midnight --goal-mode scheduled`; save
the required `pipeline-goal-attempt` marker before creating a new native Goal.
