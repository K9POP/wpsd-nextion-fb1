#!/bin/bash
# Waiter + resume for the FB1/FB2 Claude session (Opus).
# Sleeps until 1 minute after the 5-hour window resets (23:50 MST / 06:50 UTC),
# then resumes session b55f1781-26cc-4185-beca-ceacc8c71e0e with the three ADD files.
# Log: fb_resume.log in the repo; JSON result: fb_claude_out2.json
set -u
export PATH="$HOME/.local/bin:$HOME/.cargo/bin:$HOME/.hermes/tools/node-26.15.1-linux-x64/bin:$PATH"
REPO=/home/zacquel/builds/github/wpsd-nextion-fb1
LOG="$REPO/fb_resume.log"
cd "$REPO" || exit 1

{
  echo "=== waiter started $(date '+%F %T %Z')"
  target=$(date -d '2026-12-28 06:51:00 UTC' +%s)
  now=$(date +%s)
  if [ "$now" -lt "$target" ]; then
    echo "=== sleeping $((target-now)) s until $(date -d "@$target" '+%F %T %Z')"
    sleep $((target-now))
  fi
  echo "=== wake $(date '+%F %T %Z')"
  python3 /home/zacquel/.hermes/skills/autonomous-ai-agents/claude-code-delegation/scripts/claude-quota.py
  timeout 5400 claude -p --resume b55f1781-26cc-4185-beca-ceacc8c71e0e "Your previous run was interrupted by a timeout before you wrote FB-REWORK-REPORT.md. Read FB-REWORK-ADD1.md, FB-REWORK-ADD2.md, FB-REWORK-ADD3.md and FB-REWORK-ADD4.md in this directory and apply them to what you built. ADD1: the per-size folders are drafts only — a follow-up pass by a smaller model will do the per-size port from your size-aware generator; keep the generator size-aware via size_cfg.py, leave the size folders as drafts and focus on the complete fb1/fb2 3.5-inch design (info audit, animation, reference-picture fidelity per ADD3), the previews + animation strips/gif (ADD2), and write FB-REWORK-REPORT.md (numbered report as the brief asks, incl. notes for the size pass). Write files only; do not run Bash, python or nxwright." --model opus --effort max --permission-mode acceptEdits --output-format json --add-dir /home/zacquel/.hermes/skills/ham-radio/mmdvm-nextion-layouts --add-dir /home/zacquel/collective-wiki/research > fb_claude_out2.json 2> fb_claude_err2.txt
  echo "EXIT=$?"
  echo "=== done $(date '+%F %T %Z')  out=$(wc -c < fb_claude_out2.json) bytes"
} >> "$LOG" 2>&1
