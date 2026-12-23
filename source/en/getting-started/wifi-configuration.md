# Wi-Fi Configuration

This page describes how to use the `wifi_setup` command. Features:

- **AP mode**: turn the X5 into a selectable 2.4 GHz or 5 GHz Wi-Fi hotspot, operating one band at a time (not simultaneous dual-band), and assign addresses to clients via DHCP;
- **Client (STA) mode**: scan visible Wi-Fi, connect to a router, and obtain an address via DHCP;
- View current interface, connection, and saved-configuration status;
- Disable Wi-Fi;
- Optionally save the current configuration and auto-restore it at device boot.

```{warning}
Switching AP/STA or disabling Wi-Fi interrupts the current `wlan0` connection, including SSH over that interface. For first-time configuration and recovery, use wired-Ethernet SSH, or `1.8V` DEBUG_UART if necessary. Before wiring the debug console, power off the board and disconnect the USB-UART adapter from the computer. Connect only TX/RX/GND, not VCC; check logic levels and prevent back-feeding. See [Hardware Connection and Safety](hardware-and-safety.md#uart).
```

(wifi-factory-hotspot)=
## Factory Hotspot and Quick Connection

On first boot, the device initializes and enables the hotspot below. Later boots use the saved Wi-Fi settings.

| Item | Factory hotspot configuration |
|---|---|
| Hotspot name (SSID) | `RoboBaton-4P` |
| Band and channel | 5 GHz, channel `36` (`AP_CHANNEL=36`), 20 MHz, non-DFS |
| Security | WPA2-PSK / CCMP; use the hotspot password supplied with the device, not an open hotspot |
| Board address | `192.168.5.1/24` |
| Client DHCP pool | `192.168.5.2–192.168.5.254` |
| DHCP lease | `12` hours, renewed automatically by the client; not a connection-duration limit |

1. Wait for the device and wireless service to become ready, select `RoboBaton-4P` on a 5 GHz-capable computer or phone, and enter the supplied hotspot password. If the client lacks support or local regulations restrict use, run `wifi_setup` through wired Ethernet or the debug console and manually select a permitted band and channel; there is no automatic fallback to 2.4 GHz.
2. Obtain an address automatically and confirm it belongs to the subnet above. A “no Internet” notice does not establish failure of the local connection.
3. Open `http://192.168.5.1/` directly to view sensors or control recording on the board. Normal use needs no prior SSH login or manual application start. The page has no authentication: use only a trusted isolated network and do not expose it to the Internet. See the {ref}`First Power-On browser entry <first-boot-web>` for functions.

Without existing Wi-Fi settings, the system uses the factory hotspot above. Normal reboots preserve AP/STA, the selected AP band/channel, and disabled choices. Reflashing system restores image defaults, including 5 GHz channel `36`, even when userdata is retained; old `/userdata/wifi` settings are not restored. Failed factory-hotspot startup never produces an open hotspot. Use `wifi_setup` for routine changes; do not format userdata or delete recordings.

Wi-Fi and USB networking can coexist; their default subnets are `192.168.5.0/24` and `192.168.7.0/24`. Wi-Fi AP advertises its own address as gateway/DNS; USB advertises neither. AP does not automatically provide NAT or Internet sharing. Custom subnets must avoid overlap between these interfaces and the client's existing networks. Both currently use a `12`-hour lease: successful automatic renewal permits continued use, without a forced disconnect at that time. If renewal fails until expiry, the client must stop using the leased address.

## 1. Prerequisites

- Log into the X5 as `root`;
- The X5 recognizes the on-board Wi-Fi interface, default interface name `wlan0`;
- Use `wifi_setup` and the Wi-Fi tools supplied with the matching system;
- Saving or changing settings requires a writable system partition and configuration managed by trusted root;
- Wi-Fi configuration does not require userdata to be mounted;
- Do not use another tool to manage wireless connections concurrently or share wireless/client services with other interfaces. Disabling Wi-Fi leaves the matching USB NIC's DHCP available.

## 2. Command Entry

The system includes `wifi_setup` and boot restore; normal use requires no additional script upload or installation. Check the command, boot entry, and configuration write permission on the device, then view help:

```bash
command -v wifi_setup
test -x /etc/init.d/S99wifi_setup
test -w /etc
wifi_setup --help
```

## 3. Start Interactive Configuration

An interactive terminal must be preserved, so `ssh -t` is recommended:

```bash
X5_IP='BOARD_IP'  # replace BOARD_IP with the actual board address
ssh -t root@${X5_IP} "wifi_setup"
```

Alternatively, log into the device first and then run:

```bash
X5_IP='BOARD_IP'  # replace BOARD_IP with the actual board address
ssh root@${X5_IP}
wifi_setup
```

Main menu:

```text
1) AP mode: turn the board into a hotspot
2) Client mode: scan and connect to a router WiFi
3) View status
4) Disable WiFi (stop services and turn off wlan0)
5) Exit
```

## 4. Configure AP Hotspot

Enter `1` in the main menu. The following are **manual AP creation** defaults, not the factory hotspot configuration above; the interactive flow does not automatically reuse the factory SSID or password. The script asks in sequence:

| Parameter | Manual configuration default | Description |
|---|---|---|
| AP SSID | `RoboBaton-X5` | The hotspot name clients see when scanning. |
| AP password | empty | Empty creates an open hotspot; a WPA2 password must be 8–63 characters and requires confirmation. |
| AP band | `5` | Enter `2.4` or `5`, then select a channel in that band; only one band is active at a time. |
| AP channel | `36` for 5 GHz; `1` for 2.4 GHz | 2.4 GHz permits `1–13`; 5 GHz permits only `36`, `40`, `44`, `48`, `149`, `153`, `157`, `161`, `165`. |
| AP IP | `192.168.5.1` | Always uses a `/24` mask. |
| DHCP start address | `192.168.5.2` | Assigned to Wi-Fi clients. |
| DHCP end address | `192.168.5.254` | Assigned to Wi-Fi clients. |

Press Enter to accept the default value in brackets. Except for isolated debug environments, an open hotspot with an empty password is not recommended.

AP and STA both use country code `CN`. 5 GHz supports only the listed 20 MHz, non-DFS channels, not DFS or 40/80 MHz. Channels `36–48` are indoor-only where required by applicable regulations. Use channels permitted by the device and local regulations. An unavailable channel or failed AP startup reports an error, without automatically changing channel or falling back to another band; reconfigure manually through an independent wired/console connection.

Saved configuration uses `AP_CHANNEL` for AP band/channel: `1–13` means 2.4 GHz, and the listed 5 GHz channels mean 5 GHz. Normal reboot restores the saved channel without automatically switching bands.

On successful startup the terminal shows something like:

```text
AP started: SSID=RoboBaton-X5, channel=36, IP=192.168.5.1, DHCP=192.168.5.2-192.168.5.254
```

After a client joins the hotspot, confirm it received an address in the `192.168.5.0/24` subnet and test the board AP address:

```bash
ping 192.168.5.1
```

```{note}
AP mode only configures the local hotspot, board address, and DHCP; it does not configure NAT, IP forwarding, or upstream Internet sharing. A client joining the hotspot does not mean it can reach the Internet through the X5.
```

## 5. Configure Client (STA) Mode

Enter `2` in the main menu, then:

1. Wait for a numbered list of currently visible SSIDs;
2. Enter the target Wi-Fi number;
3. Enter the password without displaying it; leave it empty for an open network;
4. Wait for connection and DHCP address acquisition, then check the displayed `wlan0` address.

In the SSID selection prompt:

- Enter a number to select a network;
- Enter `r` to rescan;
- Enter `q` to exit.

The interactive menu only allows selecting scanned, visible SSIDs; hidden SSIDs are outside the current interactive flow.

After connecting, check:

```bash
wifi_setup --status
ip -4 addr show dev wlan0
iw dev wlan0 link
ip route
```

The script prints a warning when association succeeds but DHCP fails. In that case check the router DHCP, address pool, and access control first; do not assume the network is usable merely because `iw ... link` shows association.

## 6. Boot Auto-Restore

After AP or STA startup succeeds, the script asks:

```text
Save/update the current WiFi configuration as boot autostart? [y/N]
```

After successful configuration, the mode, password, and other connection settings are saved to `/etc/4p/wifi/current.conf`; the choice above separately controls boot restore. Settings survive normal reboots, but reflashing system restores image defaults without restoring old userdata configuration.

`wifi_setup --boot` follows the saved boot-restore choice. Disabled restore leaves the interface unchanged; enabled restore with missing configuration reports an error without creating an open default hotspot. Repeating it after successful restore in the same boot does not reset the connection, but successful restore does not establish ongoing connection health. This tool provides no background reconnection or separate DHCP renewal service.

The first boot uses the factory hotspot with restore enabled; later boots retain saved choices instead of resetting them. To stop Wi-Fi now and disable restore on future boots, run `wifi_setup`, select “Disable WiFi,” and answer `y` to the boot-autostart question. Running only `--stop` / `--disable` does not disable restore on the next boot.

Wi-Fi configuration is accessible only to root, but passwords are still stored in plaintext on the device. Do not upload, share, or commit `/etc/4p/wifi/current.conf`, `/run/4p-wifi/hostapd.conf`, `/run/4p-wifi/wpa_supplicant.conf`, or the factory password template.

Manually verify the saved configuration:

```bash
wifi_setup --apply-saved
wifi_setup --status
```

## 7. Common Commands

```bash
# Enter the interactive menu
wifi_setup

# Apply the saved configuration
wifi_setup --apply-saved

# View interface, connection, saved configuration, and boot-autostart status
wifi_setup --status

# Disable current Wi-Fi and turn off wlan0; retain next-boot restore
wifi_setup --stop
wifi_setup --disable

# Show help
wifi_setup --help
```

After choosing "Disable Wi-Fi" in the interactive menu, it also asks whether to disable the boot autostart managed by this script. Running `--stop` or `--disable` directly only stops the current runtime state; it does not delete the saved configuration nor automatically modify the boot-autostart setting.

## 8. Files and Logs

| Path | Content |
|---|---|
| `/usr/bin/wifi_setup` | Wi-Fi configuration program. |
| `/etc/init.d/S99wifi_setup` | Dedicated boot-restore entry. |
| `/etc/default/4p-wifi-ap` | Protected factory AP template, root:root, `600`; contains a password and must not be shared publicly. |
| `/etc/4p/wifi/autostart.enabled` | System-partition boot-enable marker, permissions `600`. |
| `/etc/4p/wifi/current.conf` | Saved mode and credentials, permissions `600`. |
| `/run/4p-wifi/hostapd.conf` | AP runtime configuration, cleared on reboot. |
| `/run/4p-wifi/wpa_supplicant.conf` | STA runtime configuration, cleared on reboot. |
| `/run/4p-wifi/logs/hostapd.log` | AP startup log for this boot. |
| `/run/4p-wifi/logs/dnsmasq.log` | DHCP service log for this boot. |
| `/run/4p-wifi/logs/wpa_supplicant.log` | STA connection log for this boot. |
| `/run/4p-wifi/boot.log` | Auto-restore log for this boot. |

Runtime configuration and logs are cleared on reboot; old userdata logs are not deleted automatically. Read logs for troubleshooting, but redact SSIDs, passwords, IPs, and other site network information from a copy before sharing it externally. Keep the original logs.

## 9. Troubleshooting

### Missing Command Prompt

The script checks all AP/STA dependencies at startup. A `missing command` prompt means the current system does not include the complete Wi-Fi user-space tools; do not overwrite system commands from unknown sources — record the missing commands and system version and contact product support.

### STA Scans No SSID

Check:

```bash
ip link show wlan0
iw dev wlan0 info
iw dev wlan0 scan
```

Confirm antenna, distance, router broadcast, and band compatibility. The current interactive flow cannot manually enter a hidden SSID.

### STA Authentication Failure

Re-run the script and confirm SSID, password, and signal; check:

```bash
cat /run/4p-wifi/logs/wpa_supplicant.log
```

### STA Associated but No IP

Check:

```bash
iw dev wlan0 link
ip -4 addr show dev wlan0
ip route
```

Confirm router DHCP is enabled and the address pool is not exhausted. The script does not auto-configure a static address after DHCP failure.

### AP Cannot Start or Clients Get No Address

Check:

```bash
wifi_setup --status
cat /run/4p-wifi/logs/hostapd.log
cat /run/4p-wifi/logs/dnsmasq.log
```

Confirm the channel is permitted for the selected band: `1–13` for 2.4 GHz, or only `36`, `40`, `44`, `48`, `149`, `153`, `157`, `161`, `165` for 5 GHz. Also check the channels actually permitted by the device, country code `CN`, and applicable indoor restrictions. 5 GHz uses 20 MHz, non-DFS, without automatic fallback; manually select a permitted channel or band through wired Ethernet/the console. Confirm client band support, keep the AP IP and DHCP addresses in the same `/24` subnet, and avoid conflicts with other board interfaces or the current network.

### Factory Hotspot Is Not Visible After Power-On

Through wired Ethernet or the debug console, run `wifi_setup --status` and inspect `/etc/4p/wifi` and this boot's logs. The factory default is 5 GHz channel `36`: confirm client support and local regulatory permission. If unsupported, configure 2.4 GHz manually; there is no automatic fallback. Normal reboot does not overwrite saved choices; the device may be in STA mode, use a different SSID/band/channel, or have boot restore disabled. Reflashing system restores image defaults without reading old userdata configuration. Use the interactive menu to configure AP and boot restore explicitly. Do not delete recordings or share templates, credentials, or password-bearing logs. Diagnose antenna and connection issues using the AP troubleshooting above.

### Wi-Fi Not Restored After Boot

Check:

```bash
ls -l /etc/4p/wifi/autostart.enabled /etc/4p/wifi/current.conf
cat /run/4p-wifi/boot.log
wifi_setup --status
```

No `boot.log` is normal when restore is disabled. Check that the saved configuration, boot-restore choice, and current connection agree; use `wifi_setup` to select boot restore again. A disconnected static Ethernet port should not obstruct Wi-Fi through its IPv4 routes. This behavior does not change Ethernet addresses, gateway, or metric and does not handle upstream failures or IPv6 routing problems.

### Stop Wi-Fi

Log in through wired Ethernet or the `1.8V` DEBUG_UART and run:

```bash
wifi_setup --disable
```

This command disables current `wlan0` without changing wired network configuration or disabling next-boot restore.
