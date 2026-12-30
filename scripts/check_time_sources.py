#!/usr/bin/env python3
"""Probe free public NTP endpoints from the actual GitHub Actions runner.

This performs DNS + UDP/123 + basic NTP packet checks. It is a reachability
test, not a metrological calibration or an SLA/accuracy guarantee.
"""
import datetime as dt
import json
import os
import socket
import struct
import time

NTP_EPOCH = 2_208_988_800
TIMEOUT_SECONDS = 4.0
# Sources with distinct leap-second behavior must remain separately classified.
SOURCES = [
    {"group":"NIST ITS", "operator":"NIST", "scale":"UTC(NIST)", "leap_policy":"step/LI", "hosts":["time.nist.gov"]},
    {"group":"NPL", "operator":"NPL", "scale":"UTC(NPL)", "leap_policy":"step/LI", "hosts":[f"ntp{i}.npl.co.uk" for i in range(1,6)]},
    {"group":"PTB", "operator":"PTB", "scale":"UTC(PTB)", "leap_policy":"step/LI", "hosts":[f"ptbtime{i}.ptb.de" for i in range(1,5)]},
    {"group":"Cloudflare", "operator":"Cloudflare", "scale":"UTC (provider service)", "leap_policy":"no leap smear", "hosts":["time.cloudflare.com"]},
    {"group":"Google Public NTP", "operator":"Google", "scale":"Google atomic-clock service", "leap_policy":"leap smear", "hosts":["time.google.com","time1.google.com","time2.google.com","time3.google.com","time4.google.com"]},
    {"group":"Meta Public NTP", "operator":"Meta", "scale":"provider time service", "leap_policy":"leap smear (documented ~18h)", "hosts":["time.facebook.com","time1.facebook.com","time2.facebook.com","time3.facebook.com","time4.facebook.com","time5.facebook.com"]},
    {"group":"NTP Pool", "operator":"distributed operators", "scale":"varies by selected pool member", "leap_policy":"varies; pool guidance", "hosts":["pool.ntp.org"]},
]

def ntp_to_iso(raw):
    sec, frac = struct.unpack("!II", raw)
    if sec == 0 and frac == 0:
        raise ValueError("zero NTP timestamp")
    stamp = sec - NTP_EPOCH + frac / 2**32
    return dt.datetime.fromtimestamp(stamp, tz=dt.timezone.utc).isoformat(timespec="microseconds").replace("+00:00","Z")

def probe(host):
    result={"host":host,"port":123,"transport":"UDP"}
    try:
        addresses=socket.getaddrinfo(host,123,socket.AF_INET,socket.SOCK_DGRAM)
        if not addresses:
            raise OSError("DNS returned no IPv4 address")
        family,socktype,proto,_,sockaddr=addresses[0]
        result["resolved_ip"]=sockaddr[0]
        packet=bytearray(48)
        packet[0]=0x23  # LI=0, VN=4, client mode
        now=time.time()+NTP_EPOCH
        whole=int(now)
        tx=struct.pack("!II",whole,int((now-whole)*2**32))
        packet[40:48]=tx
        start=time.monotonic()
        with socket.socket(family,socktype,proto) as sock:
            sock.settimeout(TIMEOUT_SECONDS)
            sock.sendto(packet,sockaddr)
            response,peer=sock.recvfrom(512)
        rtt=(time.monotonic()-start)*1000
        if len(response)<48:
            raise ValueError(f"short response: {len(response)} bytes")
        mode=response[0]&7
        stratum=response[1]
        if mode!=4:
            raise ValueError(f"unexpected NTP mode {mode}")
        if not 1<=stratum<=15:
            raise ValueError(f"unsynchronized/invalid stratum {stratum}")
        if response[24:32]!=tx:
            raise ValueError("originate timestamp mismatch")
        result.update({"status":"ok","peer_ip":peer[0],"stratum":stratum,
            "leap_indicator":response[0]>>6,
            "server_transmit_time_utc":ntp_to_iso(response[40:48]),
            "round_trip_ms":round(rtt,3)})
    except Exception as exc:
        result.update({"status":"failed","error":f"{type(exc).__name__}: {exc}"})
    return result

def main():
    results=[]
    for source in SOURCES:
        for host in source["hosts"]:
            item=probe(host)
            item.update({k:source[k] for k in ("group","operator","scale","leap_policy")})
            results.append(item)
            print(json.dumps(item,sort_keys=True))
            time.sleep(1.0)  # conservative cadence for public services

    ok=sum(x["status"]=="ok" for x in results)
    lines=["# Free public NTP connectivity probe","",
      f"- Successful NTP replies: **{ok}/{len(results)}**",
      f"- Failed probes: **{len(results)-ok}**","",
      "| Provider | Endpoint | Status | Leap policy | Details |",
      "|---|---|---|---|---|"]
    for x in results:
        detail=(f"stratum {x['stratum']}; RTT {x['round_trip_ms']} ms; "
                f"server time {x['server_transmit_time_utc']}"
                if x["status"]=="ok" else x.get("error","unknown"))
        lines.append(f"| {x['group']} | {x['host']} | {x['status']} | {x['leap_policy']} | {detail} |")
    lines += ["","> Reachability only: this does not prove UTC traceability, accuracy, independence, SLA, or future availability.",
      "> Google and Meta use leap smearing. Keep those samples tagged and do not combine them naively with non-smearing sources."]
    summary="\n".join(lines)+"\n"
    print(summary)
    path=os.environ.get("GITHUB_STEP_SUMMARY")
    if path:
        with open(path,"a",encoding="utf-8") as f: f.write(summary)
    return 0 if ok else 1

if __name__=="__main__":
    raise SystemExit(main())
