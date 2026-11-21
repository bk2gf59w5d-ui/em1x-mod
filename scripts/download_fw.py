# -*- coding: utf-8 -*-
"""Download official OM/Olympus camera firmware via the fcache.do XML API.

Usage:
    python download_fw.py E134            # E-M1X latest
    python download_fw.py E139 E125       # multiple cameras

Camera codes: E134=E-M1X, E139=E-M1 III, E125=E-M1 II, E137=E-M5 III, ...
"""
import html
import os
import re
import sys
import time
import urllib.request

API = "https://fw01.om-digitalsolutions.net/ww_inform/fcache.do"


def demand_xml(code: str) -> bytes:
    return f"""<?xml version="1.0"?>
<firmware_demand>
<revision>0001</revision>
<mac_address>00-00-00-00-80-D6</mac_address>
<time>{time.strftime("%Y%m%d%H%M%S")}</time>
<language>ENU</language>
<application>FWUT</application>
<type>0000</type>
<version>00005000</version>
<os>WIN</os>
<country_code>0001</country_code>
<hardwares>
<firmup_mode>0</firmup_mode>
<hardware_info>
<hard_code>OLY{code}000000000</hard_code>
<firmware_version>00001000</firmware_version>
<serial_no>V5PF30000</serial_no>
<default_languages>
<code>JPN</code><code>ENU</code><code>DEU</code><code>FRA</code><code>ESP</code>
<code>CHS</code><code>CHT</code><code>KOR</code><code>PTG</code><code>ITA</code>
<code>RUS</code><code>CSY</code><code>NLD</code><code>SVE</code><code>DAN</code>
<code>NOR</code><code>FIN</code><code>HRV</code><code>SLV</code><code>HUN</code>
<code>PLK</code><code>ELL</code><code>SKY</code><code>TRK</code><code>LVI</code>
<code>ETI</code><code>LTH</code><code>UKR</code><code>SRB</code><code>THA</code>
<code>BGR</code><code>IND</code><code>MSL</code><code>ROM</code>
</default_languages>
</hardware_info>
</hardwares>
</firmware_demand>""".encode("utf-8")


def query(code: str) -> dict:
    req = urllib.request.Request(
        API,
        data=demand_xml(code),
        headers={"Content-Type": "text/xml; Charset=UTF-8", "User-Agent": "Olympus"},
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        resp = r.read().decode("utf-8", "ignore")
    return dict(re.findall(r"<(\w+)>([^<]+)</\1>", resp))


def main(codes):
    for code in codes:
        info = query(code)
        url = html.unescape(info.get("url", ""))
        name = info.get("file_name")
        size = info.get("file_size")
        model = info.get("model_name")
        print(f"{code}: {model} {name} ({size} bytes)")
        if not url or not name:
            print("  no download url returned; skipped")
            continue
        req = urllib.request.Request(url, headers={"User-Agent": "Olympus"})
        with urllib.request.urlopen(req, timeout=120) as r, open(name, "wb") as f:
            while True:
                chunk = r.read(1 << 20)
                if not chunk:
                    break
                f.write(chunk)
        got = os.path.getsize(name)
        ok = "OK" if str(got) == size else f"MISMATCH (expected {size})"
        print(f"  saved {name} ({got} bytes) {ok}")
        time.sleep(1)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    main([c.upper() for c in sys.argv[1:]])
