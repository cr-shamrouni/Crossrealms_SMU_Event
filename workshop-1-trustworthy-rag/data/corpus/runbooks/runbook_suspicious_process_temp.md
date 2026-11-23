---
kind: runbook
trust: internal
---
A process executing from a temporary directory. Establish the parent process. A browser or mail client as parent is far more serious than an installer. Collect the file hash and check it against your own indicator lists. Check whether the process made any network connections. Legitimate software installers routinely run from temporary directories, so the path alone is weak evidence.
