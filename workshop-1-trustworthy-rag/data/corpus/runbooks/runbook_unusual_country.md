---
kind: runbook
trust: internal
---
Login from an unusual country. First establish whether the login succeeded or failed. A failed login from anywhere is noise. If it succeeded, check whether multi-factor authentication was satisfied. Check for a second login from the user's usual country in a short window. Confirm with the user's manager before disabling the account. Travel and VPN exit nodes are the most common benign explanations and should be ruled out first.
