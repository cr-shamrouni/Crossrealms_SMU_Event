---
kind: runbook
trust: internal
---
Repeated failed VPN logins. Count the distinct source addresses and the distinct accounts targeted. Many addresses against one account is credential stuffing. One address against many accounts is password spraying. Check whether any attempt succeeded, because that single fact changes the severity completely. Lock the account only after confirming the user is not simply failing their own password.
