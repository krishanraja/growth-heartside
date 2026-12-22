# Names what still stops auto-merge.yml from merging a commit, from
# `gh api repos/<repo>/actions/runs?head_sha=<sha>`; prints nothing when nothing does.
# Every workflow run on the commit counts, not only the required one: the newest run
# of each workflow and event must be complete, and a success or skipped. The required
# check must itself have passed at least once, so a commit where it never ran cannot
# merge. Argument: --arg required <workflow name>. Tested by the auto-merge guard test.
[ .workflow_runs | group_by([.workflow_id, .event])[] | max_by(.run_number) ] as $newest
| [ $newest[]
    | select(.status != "completed" or ((.conclusion == "success" or .conclusion == "skipped") | not))
    | "\(.name) (\(if .status == "completed" then .conclusion else .status end))" ]
  + (if any($newest[]; .name == $required and .conclusion == "success") then [] else ["\($required) (not passed)"] end)
| unique | join(", ")
