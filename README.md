# Wazuh SOC Home Lab

A defensive lab for investigating Windows sign-in failures. The workflow connects Windows Security events to Wazuh alerts and records the evidence behind a triage decision.

| Start here | What you will do |
| --- | --- |
| [Lab setup](docs/LAB_SETUP.md) | Run Wazuh 4.14.11 on a Linux Docker host and enroll a Windows VM |
| [Windows logon investigation](docs/INVESTIGATION.md) | Follow an event from Windows Event Viewer into Wazuh and evaluate the sign-in activity |
| [Synthetic Windows events](samples/windows-security.jsonl) | Practice on fictional records using Python 3.11 or later |
| [Worked case report](reports/01-windows-logon-failures.md) | Check the reasoning and expected observations for the sample |
| [Arabic study guide](STUDY_GUIDE_AR.md) | Work through the evidence before reading the report |

## Try the offline exercise

```sh
python3 tools/logon_timeline.py samples/windows-security.jsonl
```

On Windows, substitute `py -3` for `python3`. The script reads line-delimited JSON containing Windows Security events, either directly as `{"win": {...}}` or wrapped under the Wazuh alert's `data` key. It extracts 4624 and 4625 events and sorts them by UTC time. It does not send data over the network.

The sample and worked report contain simulated evidence. For a live run, record the Windows event record ID, the matching Wazuh alert ID, timestamps, and your assessment. The end-to-end reproduction checklist is in the investigation guide.

## Primary references

- [Wazuh single-node Docker deployment](https://documentation.wazuh.com/current/deployment-options/docker/wazuh-container.html)
- [Wazuh Windows agent installation](https://documentation.wazuh.com/current/installation-guide/wazuh-agent/wazuh-agent-package-windows.html)
- [Wazuh Windows Security rules at 4.14.11](https://github.com/wazuh/wazuh/blob/v4.14.11/ruleset/rules/0580-win-security_rules.xml)
- [Microsoft Event 4625](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4625)
- [Microsoft Event 4624](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4624)
