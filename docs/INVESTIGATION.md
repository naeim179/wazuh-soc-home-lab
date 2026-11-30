# Investigate Windows logon failures

## 1. Record what you expect

Use a dedicated local standard account on your Windows lab VM. Record its username, host and the UTC start time. Check the account lockout policy before testing. At the console, manually enter an incorrect password once, or a second time if the policy leaves sufficient room. Then enter the correct password. Use the password sign-in option if the VM offers a PIN by default.

## 2. Find the original event

Open **Event Viewer → Windows Logs → Security → Filter Current Log** and filter for `4625,4624`. Match the test event by time and target username. Open the XML details and record:

| Field | What it tells you |
| --- | --- |
| Event ID | 4625 is a failed logon. 4624 is a successful logon. |
| EventRecordID and SystemTime | Identify the record on the host and its UTC timestamp. |
| Computer, TargetDomainName and TargetUserName | Identify the affected host and account. |
| LogonType | Type 2 is interactive. Type 3 is network. Type 10 is remote interactive. |
| Status and SubStatus on the failure | Help explain the rejection. `0xC000006D` is a generic logon failure, and substatus `0xC000006A` indicates an incorrect password. |
| IpAddress, when populated | Gives source context. A local record may contain a placeholder such as `-`. |

## 3. Find and match the Wazuh alert

In the Wazuh dashboard, open **Threat Hunting** and select a time range that includes your test. Try this search in the alert view:

```text
agent.name:"WIN-LAB-01" AND data.win.system.eventID:"4625"
```

Open the alert and compare `data.win.system.eventRecordID`, `data.win.system.systemTime`, `data.win.system.computer`, and `data.win.eventdata.targetUserName` with Event Viewer. Save the alert ID and rule ID you actually observed. The bundled 4.14.11 rule `60122` can classify a Windows audit-failure Event 4625. Report the rule shown by your manager if it differs. Raw Windows events and indexed Wazuh alerts have different coverage, so use Event Viewer for the 4624 check when it is absent from the alert view.

If Event Viewer has 4625 and Wazuh does not, check the agent status, Security collection config, dashboard time range, and agent clock. To locate a break between manager and dashboard, check recent entries in `/var/ossec/logs/alerts/alerts.json` inside the manager container. If Windows itself has no event, start with audit policy and the selected sign-in method.

## 4. Make a triage decision

Compare events for the same host, target domain, account and logon type. A known console test followed by the expected success supports closing the exercise as authorized activity. Repeated failures with an unrecognized source or a later success from an unexpected session warrant further investigation. Confirm the activity with the user and available endpoint or identity telemetry before deciding on containment.

## 5. Save your evidence

- Capture the Windows event details and the matching Wazuh alert.
- Record **UTC time, event record ID, alert ID, rule ID, logon type, status, and verdict** in your report.
- Label the test as authorized and record the reason that supports your classification.
- Before publishing, redact real names, addresses, account identifiers and credentials from screenshots and exports.
- Keep the original and alert contents together for your review. Use the [sample report](../reports/01-windows-logon-failures.md) as a structure for writing your own findings.
