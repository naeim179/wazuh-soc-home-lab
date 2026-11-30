# Lab setup

Use an isolated Linux Docker host and a Windows VM on the same private lab network. Use a host-only or isolated virtual adapter for the agent connection. The Linux host needs temporary internet access to download packages and images, and the Windows VM needs the Windows installer. For the Wazuh Docker host, the upstream guidance specifies at least four cores, 8 GB of RAM and 50 GB of storage. Budget additional memory for Windows. Docker Compose 2.24.4 or later is required for the provided override.

```mermaid
flowchart LR
  E[Windows Security log] --> A[Wazuh agent]
  A -->|TCP 1514| M[Wazuh manager]
  M --> I[Wazuh indexer]
  I --> D[Dashboard on Linux localhost 8443]
```

## 1. Start the Wazuh server

Run these commands on Linux. Adjust the first path to your checkout and replace the example IPv4 address with the Linux host's private lab interface address. Keep the stack on a trusted lab machine. The upstream Compose credentials are for lab setup. Follow Wazuh's password guidance for any shared deployment.

```bash
lab_repo="$HOME/wazuh-soc-home-lab"
export WAZUH_LAB_HOST_IP=192.168.56.10
sudo sysctl -w vm.max_map_count=262144
git clone --depth 1 --branch v4.14.11 https://github.com/wazuh/wazuh-docker.git
cd wazuh-docker/single-node
docker compose -f generate-indexer-certs.yml run --rm generator
docker compose -f docker-compose.yml -f "$lab_repo/config/compose.lab.yml" config --quiet
docker compose -f docker-compose.yml -f "$lab_repo/config/compose.lab.yml" up -d
docker compose -f docker-compose.yml -f "$lab_repo/config/compose.lab.yml" ps
```

From the Linux host, open `https://127.0.0.1:8443` after startup. Check the lab certificate and use the initial dashboard credentials in the [upstream setup guide](https://documentation.wazuh.com/current/deployment-options/docker/wazuh-container.html). The override binds the dashboard only to loopback. It makes agent enrollment and transport available only on the private interface and keeps the indexer and manager API on the Compose network.

## 2. Enroll a Windows VM

Download the 4.14.11 Windows MSI from [Wazuh's Windows documentation](https://documentation.wazuh.com/current/installation-guide/wazuh-agent/wazuh-agent-package-windows.html). In the dashboard, use **Agents management → Summary → Deploy new agent**. Choose Windows, enter the same private Linux IP, and set an agent name such as `WIN-LAB-01`. Run the generated install and service start commands from an elevated PowerShell prompt. Wait for the agent to show **Active**.

If the agent stays disconnected, check connectivity to TCP 1514 and 1515, the manager address, the agent service, and the agent log. The default Windows installation stores the agent log under `C:\Program Files (x86)\ossec-agent\ossec.log`.

## 3. Check Security event collection

In the Windows agent's `ossec.conf`, look for this existing block under `<ossec_config>`. Add it only if Security collection is absent, then restart `WazuhSvc` from elevated PowerShell.

```xml
<localfile>
  <location>Security</location>
  <log_format>eventchannel</log_format>
</localfile>
```

In Windows, check **Advanced Audit Policy Configuration → Logon/Logoff → Audit Logon**. Confirm failure auditing is enabled. Enable success auditing in the lab if you also want to collect Event 4624 for the follow-up comparison. If working with a managed machine, use a dedicated lab VM so you control its audit policy.

Continue with the [investigation exercise](INVESTIGATION.md).

## Shut down

From the upstream `single-node` directory, run `docker compose -f docker-compose.yml -f "$lab_repo/config/compose.lab.yml" down`. This stops the lab while keeping its volumes. Export and redact the evidence you want to retain.

[Wazuh password configuration](https://documentation.wazuh.com/current/deployment-options/docker/changing-default-password.html) · [Windows event-channel configuration](https://documentation.wazuh.com/current/user-manual/reference/ossec-conf/localfile.html)
