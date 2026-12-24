# SPDX-License-Identifier: GPL-3.0-or-later
"""The closed vocabulary of spec sec 2. Consumers key on these exact strings."""
CHECK_RESULT = ("ok", "issue", "not-applicable", "could-not-run")
SEVERITY = ("info", "low", "medium", "high", "critical")
STATE = ("pending", "running", "succeeded", "failed", "skipped", "verified", "unverified", "manual", "rolled-back", "cancelled", "timed-out")
SKIP_WHY = ("needs-yes", "no-tty", "not-applicable", "dry-run", "policy", "earlier-strategy-worked", "no-root", "no-network", "no-issue")
STATUS = ("idle", "checking", "planning", "working", "waiting", "success", "success-with-warnings", "needs-reboot", "needs-restart",
          "needs-logout", "needs-attention", "failed", "rolled-back", "offline")
KIND = ("strategy", "alt-source", "escalation", "manual", "external")
RISK = ("none", "low", "medium", "high")
BLOCKED_BY = ("lock", "no-network", "no-space", "no-root", "no-tty", "live-medium", "container", "partial-upgrade-risk", "battery", "policy",
              "user-declined", "held-package")
EXIT = {"ok": 0, "issues": 1, "usage": 2, "unverified": 3, "damaged": 4, "attention": 5, "blocked": 6, "interrupted": 130}
