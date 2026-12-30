#!/usr/bin/env python3
"""Manual network probe for public NTP endpoints from a GitHub Actions runner.

This checks DNS + UDP/123 + basic NTP response validity. It does not claim
metrological accuracy or prove that every future runner/network path will work.
"""
import datetime as dt
import json
import socket
import struct
import time

NTP_EPOCH = 2_208_988_800
TIMEOUT_SECONDS = 3.0
SOURCES = {
    "NIST ITS": ["time.nist.gov"],
    "NPL UTC(NPL)": [
        "ntp1.npl.co.uk", "ntp2.npl.co.uk", "ntp3.npl.co.uk",
        "ntp4.npl.co.uk", "ntp5.npl.co.uk",
    ],
    "PTB UTC(PTB)": [
        "ptbtime1.ptb.de", "ptbtime2.ptb.de",
        "ptbtime3.ptb.de", "ptbtime4.ptb.de",
    ],
    "NTP Pool": ["pool.ntp.org"],
}

def ntp_timestamp_to_iso(raw):
    seconds, fraction = struct.unpack("!II", raw)
    if seconds == 0 and fraction == 0:
        raise ValueError("zero NTP timestamp")
    unix_seconds = seconds - NTP_EPOCH + fraction / 2**32
    value = dt.datetime.fromtimestamp(unix_seconds, tz=dt.timezone.utc)
    return value.isoformat(timespec="microseconds").replace("+00:00", "Z")

def probe(host):
    result = {"host": host, "port": 123, "transport": "UDP"}
    try:
        addresses = socket.getaddrinfo(host, 123, socket.AF_INET, socket.SOCK_DGRAM)
        if not addresses:
            raise OSError("DNS returned no IPv4 address")
        family, socktype, proto, _, sockaddr = addresses[0]
        result["resolved_ip"] = sockaddr[0]

        packet = bytearray(48)
        packet[0] = 0x23  # LI=0, VN=4, Mode=3 (client)
        now = time.time() + NTP_EPOCH
        sec = int(now)
        frac = int((now - sec) * 2**32)
        request_tx = struct.pack("!II", sec, frac)
        packet[40:48] = request_tx

        start = time.monotonic()
        with socket.socket(family, socktype, proto) as sock:
            sock.settimeout(TIMEOUT_SECONDS)
            sock.sendto(packet, sockaddr)
            response, peer = sock.recvfrom(512)
        rtt_ms = (time.monotonic() - start) * 1000

        if len(response) < 48:
            raise ValueError(f"short NTP response: {len(response)} bytes")
        li_vn_mode = response[0]
        mode = li_vn_mode & 0x07
        stratum = response[1]
        if mode != 4:
            raise ValueError(f"unexpected NTP mode: {mode}")
        if stratum < 1 or stratum > 15:
            raise ValueError(f"unsynchronized/invalid stratum: {stratum}")
        if response[24:32] != request_tx:
            raise ValueError("originate timestamp does not match request")
        source_time = ntp_timestamp_to_iso(response[40:48])

        result.update({
            "status": "ok",
            "peer_ip": peer[0],
            "stratum": stratum,
            "leap_indicator": li_vn_mode >> 6,
            "server_transmit_time_utc": source_time,
            "round_trip_ms": round(rtt_ms, 3),
        })
    except Exception as exc:
        result.update({"status": "failed", "error": f"{type(exc).__name__}: {exc}"})
    return result

def main():
    results = []
    for group, hosts in SOURCES.items():
        for host in hosts:
            item = probe(host)
            item["source_group"] = group
            results.append(item)
            print(json.dumps(item, sort_keys=True))
            # Be conservative with public time servers.
            time.sleep(1.0)

    ok = sum(item["status"] == "ok" for item in results)
    failed = len(results) - ok
    summary = [
        "# Time-source connectivity probe",
        "",
        f"- Successful NTP responses: **{ok}/{len(results)}**",
        f"- Failed probes: **{failed}**",
        "",
        "| Source group | Host | Result | Details |",
        "|---|---|---|---|",
    ]
    for item in results:
        detail = (
            f"stratum {item['stratum']}, RTT {item['round_trip_ms']} ms, "
            f"UTC {item['server_transmit_time_utc']}"
            if item["status"] == "ok" else item.get("error", "unknown error")
        )
        summary.append(
            f"| {item['source_group']} | {item['host']} | "
            f"{item['status']} | {detail} |"
        )
    summary += [
        "",
        "> This is a point-in-time network test from this GitHub-hosted runner. "
        "A pass does not guarantee permanent availability or a stated time accuracy.",
    ]
    summary_text = "\n".join(summary) + "\n"
    summary_path = __import__("os").environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        with open(summary_path, "a", encoding="utf-8") as handle:
            handle.write(summary_text)
    print(summary_text)
    return 0 if ok > 0 else 1

if __name__ == "__main__":
    raise SystemExit(main())
