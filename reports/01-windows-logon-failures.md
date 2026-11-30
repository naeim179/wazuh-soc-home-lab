# Case 01 — Windows logon failures

- **Evidence source** · [Synthetic Windows records](../samples/windows-security.jsonl)
- **Triage decision** · Authorized exercise for the console sequence, with a separate network failure pending validation.
- **Context** · The scenario operator confirmed a planned local sign-in test on WIN-LAB-01 for `soclab-observer` at 09:00 UTC on 30 November 2026.

| Time UTC | Host | Record / Event | Account | Evidence |
| --- | --- | --- | --- | --- |
| 09:00:12 | WIN-LAB-01 | 740 / 4625 | `soclab-observer` | Type 2 with incorrect-password substatus. Source IP is absent. |
| 09:00:26 | WIN-LAB-01 | 741 / 4625 | `soclab-observer` | Same host, account, logon type, and substatus. |
| 09:00:31 | WIN-LAB-02 | 910 / 4625 | `lab-service` | Type 3 with source `192.0.2.25`, a documentation IP in this simulation. |
| 09:00:40 | WIN-LAB-01 | 742 / 4624 | `soclab-observer` | A successful type 2 logon on the test host for the same account. |

The two console failures and later success match the authorized test window. That context supports closing those events. The success occurred 14 seconds after the last console failure. Timing alone would leave the identity of the person behind the attempt unresolved.

Investigate the separate network failure using the service owner's account of the expected activity, source-host records, and any later sign-ins for `lab-service`. The nearby console success supplies no evidence that this separate account signed in successfully.

## Live run evidence

For your run, add the manager version, alert ID and rule ID, and attach a redacted screenshot from each end of the pipeline. Record the outcome you observed and which evidence supports it. The source fixture contains no Wazuh alert IDs because these are simulated Windows records.
