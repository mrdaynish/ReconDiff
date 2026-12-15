"""Compare explicit TCP observations in two saved Nmap XML reports."""
import argparse
import ipaddress
from pathlib import Path
from xml.etree import ElementTree as ET

from report import publish


def read_scan(path):
    data = path.read_bytes()
    if len(data) > 16_000_000 or b"\x00" in data or b"<!ENTITY" in data.upper():
        raise ValueError("Expected small XML without entity declarations or NUL bytes")
    root = ET.fromstring(data)
    if root.tag != "nmaprun":
        raise ValueError("Expected an Nmap XML report")
    coverage = [item.get("services", "") for item in root.findall("scaninfo")
                if item.get("protocol") == "tcp"]
    ports = set()
    for part in filter(None, ",".join(coverage).split(",")):
        first, _, last = part.partition("-")
        low, high = int(first), int(last or first)
        if not 0 <= low <= high <= 65535:
            raise ValueError("Invalid TCP range")
        ports.update(range(low, high + 1))
    hosts = {}
    for host in root.findall("host"):
        addresses = [str(ipaddress.ip_address(a.attrib["addr"]))
                     for a in host.findall("address") if a.get("addrtype") in ("ipv4", "ipv6")]
        if len(addresses) != 1 or addresses[0] in hosts:
            raise ValueError("Each host needs one unique IP address")
        observations = {}
        for port in host.findall("ports/port[@protocol='tcp']"):
            number = int(port.attrib["portid"])
            if not 0 <= number <= 65535 or number in observations:
                raise ValueError("Invalid or duplicate TCP port")
            service = port.find("service")
            detail = tuple(service.get(k, "") for k in ("name", "product", "version")) if service is not None else ()
            state = port.find("state")
            observations[number] = (state.attrib["state"] if state is not None else "unknown", detail)
        hosts[addresses[0]] = observations
    return hosts, ports, root.get("startstr", root.get("start", "time unknown"))


def classify(old, new, number, before, after):
    if old is None:
        return "Baseline gap" if before and number not in before else "Baseline unclear"
    if new is None:
        return "Not retested" if after and number not in after else "Retest unclear"
    left, right = old[0], new[0]
    if (left, right) == ("closed", "open"):
        return "Newly open"
    if (left, right) == ("open", "closed"):
        return "Now closed"
    if left != right:
        return "State changed"
    if old[1] != new[1]:
        return "Service detail changed"
    return "Unchanged"


def describe(item):
    if item is None:
        return "No explicit row"
    return " ".join(filter(None, [item[0], *item[1]]))


def compare(baseline, retest):
    old, before, _ = baseline
    new, after, _ = retest
    for address in sorted(old.keys() | new.keys()):
        if address not in old or address not in new:
            yield [address, "—", "Present" if address in old else "Absent",
                   "Present" if address in new else "Absent", "Review host identity"]
            continue
        for port in sorted(old[address].keys() | new[address].keys()):
            a, b = old[address].get(port), new[address].get(port)
            yield [address, str(port), describe(a), describe(b), classify(a, b, port, before, after)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["compare"])
    parser.add_argument("baseline", type=Path)
    parser.add_argument("retest", type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    try:
        first, second = read_scan(args.baseline), read_scan(args.retest)
        publish("ReconDiff", first[2] + " → " + second[2],
                ["Host", "TCP", "Baseline", "Retest", "Assessment"],
                list(compare(first, second)), args.report, [args.baseline, args.retest])
    except (OSError, KeyError, ValueError, ET.ParseError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
