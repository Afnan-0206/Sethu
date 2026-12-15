# First real-user pilot

Use a supervised session on an authorized private network with approved learning material. Ask volunteers whether the right resource arrived in time. Keep raw observations private until they agree to publication.

## Before the session

1. Stop SETHU and run `python -m scripts.backup create var/library var/pilot-backup.tar.gz`, then `python -m scripts.backup verify var/pilot-backup.tar.gz`. The archive excludes the rotating operator token. Store it privately. Test recovery into a new directory with `python -m scripts.backup restore var/pilot-backup.tar.gz var/restore-check`. Never restore over a live library. Verify source rights, attribution, length and expected SHA-256. Keep demo files separate.
2. Build the Release engine and browser bundle, run the project checks, and record the commit ID. Run `python -m scripts.pilot_preflight --host PRIVATE_INTERFACE_IPV4` from Ubuntu. Fix failed checks. This command does not start a server.
3. Inspect the Ubuntu and Windows interface addresses. WSL2 networking can block phone access to the guest. Record the private route and any narrow forwarding rule. Avoid public and guest networks.
4. Start `python -m backend serve --lan-address PRIVATE_INTERFACE_IPV4`. Open `http://PRIVATE_INTERFACE_IPV4:8787/api/v1/health` from a physical phone. Check the version and database status.
5. Open a cached file from the phone. Interrupt upstream internet through an authorized test while keeping local Wi-Fi active. Open it again. Restore upstream access and request an approved uncached resource.

## Record the evidence

Record the device, browser, network route, time, commit, content license, resource ID, file size, outcome and any error. Record upstream and local bytes before and after. Keep feedback free of unnecessary personal information. Label simulated, loopback and physical-device results separately.

## End the session

Stop the server, remove any temporary forwarding rule and check that the port is closed from the phone. Back up the library and record failures. The preflight checks local readiness and interface binding. Only the physical-device step establishes phone access.

LAN mode disables operator HTTP controls. Catalog changes use the CLI while the server is stopped. The current service uses plain HTTP on the selected private network. Power-cut durability remains unverified.
