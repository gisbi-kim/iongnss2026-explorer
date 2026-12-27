"""Rebuild the ION GNSS+ 2026 proceedings index from public bibliographic data."""
import argparse
from collections import Counter
from html import unescape
import json
from pathlib import Path

import requests

VOLUME = ("Proceedings of the 39th International Technical Meeting of the Satellite Division "
          "of the Institute of Navigation (ION GNSS+ 2026)")
PROGRAMME = "https://www.ion.org/gnss/program.cfm"
# Transcribed from the on-site programme, pp. 14 and 16–27, and the session pages.
# Each tuple contains the session name, September day, room, session ID, and
# first page -> presentation start (Orlando time), ALT (alternate), or OD (on demand).
SESSIONS = {
    "A1a": ("Navigation and Positioning Using AI", 16, "Windsong 1-2", 2069,
            "1=08:57 19=09:20 29=09:43 35=OD"),
    "A1b": ("Indoor Navigation", 16, "Windsong 1-2", 2073,
            "50=10:40 63=11:03 76=11:48"),
    "B1": ("Applications Using Communication Technologies, Opportunistic Signals, or Collaborative Positioning", 16, "Windsong 11-12", 2076,
            "258=ALT 276=09:43 290=OD"),
    "C1": ("Navigation Resilience to Interference and Cyber-Attacks 1", 16, "Windsong 9-10", 2085,
            "658=08:35 672=10:40 684=ALT 693=ALT 708=ALT"),
    "E1": ("Cislunar, Lunar, and Martian Positioning, Navigation, and Timing 1", 16, "Windsong 7-8", 2055,
            "1733=08:35 1750=08:57 1763=09:20 1774=09:43 1800=10:40 1815=11:03 1827=11:26 1839=11:48 1856=ALT 1871=OD 1885=OD"),
    "F1": ("Next-Generation GNSS: Signals, Architectures, and Receiver Processing Advances", 16, "Palm", 2062,
            "2472=ALT 2481=08:57 2494=09:20 2525=09:43 2594=10:40 2608=11:03 2616=11:26 2633=11:48 2643=OD 2655=OD 2668=08:35"),
    "G1": ("LEO-Based PNT and Integrated Communication and Navigation (Signal Design) 1", 16, "Windsong 5-6", 2135,
            "3386=08:35 3401=08:57 3412=09:20 3426=09:43 3437=10:40 3455=11:03 3469=11:26 3479=11:48 3492=OD"),
    "B2": ("Aviation, Aeronautics, and Uncrewed Aerial Applications", 16, "Windsong 11-12", 2077,
            "304=14:12 319=16:00 335=16:23 350=16:46 364=17:08 377=ALT 391=ALT"),
    "C2": ("Navigation Resilience to Interference and Cyber-Attacks 2", 16, "Windsong 9-10", 2130,
            "719=13:50 736=14:12 751=14:35 763=14:58"),
    "D2a": ("GNSS Integrity in Aviation: ARAIM, GBAS, SBAS and Their New Advancements", 16, "Windsong 5-6", 2050,
            "985=13:50 995=14:12 1010=ALT 1036=14:58 1047=OD 1057=OD"),
    "D2b": ("Joint Comm/Nav Signal Design and Constellation Design: Applications in 5G/6G, LEO, and Opportunistic PNT (System Design)", 16, "Windsong 5-6", 2053,
            "1075=16:00 1090=16:23 1103=16:46 1118=17:08 1130=ALT"),
    "E2a": ("Cislunar, Lunar, and Martian Positioning, Navigation, and Timing 2", 16, "Windsong 7-8", 2132,
            "1900=13:50 1914=14:12 1925=14:35 1940=14:58 1955=ALT 1971=OD"),
    "E2b": ("Novel Paradigms in Navigation", 16, "Windsong 7-8", 2056,
            "1982=16:00 2000=16:23 2017=16:46 2030=17:08 2042=ALT"),
    "F2": ("Data-Driven and Learning-Based Methods for Satellite Navigation and PNT Systems", 16, "Windsong 1-2", 2065,
            "2678=13:50 2693=14:12 2711=14:35 2723=14:58 2738=16:00 2753=16:23 2768=16:46 2783=17:08 2797=OD 2812=OD 2826=OD 2841=OD"),
    "G2a": ("40th Anniversary Track: STUDENT SESSION", 16, "Palm", 2090,
            "3503=13:27 3519=13:50 3535=14:12 3549=14:35 3564=14:58"),
    "G2b": ("Resilient and Secure PNT Against Interference and Emerging Threats 1", 16, "Palm", 2127,
            "3580=16:00 3593=16:23 3605=16:46 3618=17:08 3625=OD 3636=OD"),
    "A3": ("Latest Advancement from GNSS Receiver and Localization Algorithm Manufacturers (10-Minute Presentations)", 17, "Windsong 1-2", 2072,
            "90=08:57 100=11:26"),
    "B3": ("AI and Machine Learning for GNSS Signal Processing, Error Modeling, and Threat Detection", 17, "Windsong 7-8", 2078,
            "400=08:57 431=11:03"),
    "C3": ("Fielding Alternative Technologies in GNSS-Denied Environments 1", 17, "Windsong 9-10", 2131,
            "774=09:20 786=10:40 798=11:03 812=11:48"),
    "D3": ("Precise Positioning and its Integrity: Architecture and Algorithm Design", 17, "Windsong 5-6", 2051,
            "1145=08:35 1160=08:57 1173=09:20 1188=09:43 1201=10:40 1216=11:03 1231=11:26 1246=11:48 1256=OD 1266=ALT"),
    "F3": ("Resilient and Secure PNT Against Interference and Emerging Threats 2", 17, "Windsong 11-12", 2136,
            "2852=08:35 2863=08:57 2878=09:20 2893=09:43 2912=10:40 2920=11:03 2931=11:26 2941=11:48 2949=ALT 2964=ALT 2977=ALT 2990=OD"),
    "A4": ("High Accuracy Positioning and Correction for Mass Market Devices", 17, "Windsong 1-2", 2075,
            "107=16:46 118=OD"),
    "C4": ("Fielding Alternative Technologies in GNSS-Denied Environments 2", 17, "Windsong 9-10", 2083,
            "827=13:50 840=14:35 857=16:23 872=16:46 881=17:08 894=ALT 908=OD 923=OD"),
    "D4": ("Multi-Sensor PNT Optimization: Algorithms for Efficiency and Trustworthy", 17, "Windsong 5-6", 2052,
            "1277=13:50 1305=14:12 1318=14:35 1332=14:58 1341=16:00 1355=16:23 1361=16:46 1374=17:08 1388=OD 1401=OD 1417=OD 1428=OD"),
    "E4": ("Remote Sensing, Timing, Space and Scientific Applications", 17, "Windsong 11-12", 2059,
            "2055=13:50 2070=14:12 2081=14:35 2094=14:58 2105=16:00 2117=16:23 2132=16:46 2149=17:08 2164=OD"),
    "F4": ("Resilient and Secure PNT Against Interference and Emerging Threats 3", 17, "Windsong 7-8", 2063,
            "3001=13:50 3016=14:12 3031=14:35 3046=14:58 3057=16:00 3072=16:23 3087=16:46 3098=17:08 3114=OD 3129=OD 3145=OD"),
    "A5": ("Future Augmentation Systems, Correction Services, and Integrity", 18, "Windsong 1-2", 2087,
            "132=08:57 142=09:20 161=09:43 176=11:48 189=OD"),
    "B5a": ("GNSS Modernization and Market Trends: From Aviation, Railway, and Maritime to Urban Air Mobility and Autonomous Systems", 18, "Windsong 7-8", 2081,
            "453=08:35 474=08:57 484=09:20 501=09:43"),
    "B5b": ("Safety Assurance of AI-Enhanced PNT Systems for Autonomous Platforms", 18, "Windsong 7-8", 2086,
            "415=ALT 517=10:40 532=11:03 543=11:26 558=ALT"),
    "C5": ("Precise, Secure Timing and Time Transfer", 18, "Windsong 9-10", 2084,
            "938=09:20 950=ALT 965=11:26 976=ALT"),
    "D5": ("Atmospheric Modeling and Mitigation with GNSS and LEO-PNT Systems", 18, "Windsong 5-6", 2060,
            "1441=08:35 1457=08:57 1472=09:20 1485=09:43 1500=10:40 1512=11:03 1524=11:26 1539=11:48 1553=ALT 1574=ALT 1602=OD 1610=OD"),
    "E5": ("Beyond GNSS: LEO-Based and Terrestrial Signals of Opportunity for PNT 1", 18, "Windsong 11-12", 2061,
            "2177=08:35 2184=08:57 2205=09:20 2220=09:43 2231=10:40 2239=11:03 2252=11:26 2265=11:48 2278=ALT 2293=ALT"),
    "A6": ("Navigation in Challenging Environment with Mass Market Devices, Smartphones, and Wearables", 18, "Windsong 1-2", 2074,
            "201=13:50 216=14:12 229=14:35 236=15:25 251=OD 446=ALT"),
    "B6": ("High-Precision GNSS Positioning with Integrity", 18, "Windsong 9-10", 2082,
            "573=13:50 588=14:12 601=14:35 614=14:58 631=16:10 646=OD"),
    "D6": ("Advanced Receiver Design for GNSS: New Architectures, and Multipath Mitigation", 18, "Windsong 11-12", 2054,
            "1622=13:50 1637=14:12 1651=14:35 1666=14:58 1680=15:25 1695=15:48 1710=16:10 1718=16:33"),
    "E6": ("Beyond GNSS: LEO-Based and Terrestrial Signals of Opportunity for PNT 2", 18, "Windsong 5-6", 2134,
            "2306=13:50 2321=14:12 2331=14:35 2346=14:58 2355=15:25 2370=15:48 2384=16:10 2399=16:33 2414=ALT 2427=ALT 2442=ALT 2457=OD"),
    "F6a": ("Open-Source Data and Tools for PNT Research and Development", 18, "Windsong 7-8", 2068,
            "3161=13:50 3186=14:12 3201=14:35 3213=14:58 3229=ALT 3243=ALT 3252=ALT 3266=OD 3277=OD 3290=OD"),
    "F6b": ("LEO-Based PNT and Integrated Communication and Navigation (Signal Design) 2", 18, "Windsong 7-8", 2064,
            "3302=15:25 3317=15:48 3332=16:10 3342=16:33 3357=ALT 3372=ALT"),
}


def clean(text):
    return " ".join(unescape(text).split())


def metadata():
    params = {
        "filter": "prefix:10.33012,from-pub-date:2026-09-01,until-pub-date:2026-12-31",
        "rows": 700, "select": "DOI,title,author,container-title,page,published,event"
    }
    response = requests.get("https://api.crossref.org/works", params=params, timeout=90)
    response.raise_for_status()
    data = response.json()["message"]
    assert data["total-results"] == len(data["items"])
    return data["items"]


def build(items):
    slots = {}
    for code, (name, day, room, session_id, entries) in SESSIONS.items():
        for token in entries.split():
            start, kind = token.split("=")
            assert int(start) not in slots
            slots[int(start)] = (code, name, day, room, session_id, kind)
    records = []
    previous = 0
    used = set()
    main = [x for x in items if VOLUME in x.get("container-title", [])]
    for x in sorted(main, key=lambda r: int(r["page"].split("-")[0])):
        first, last = map(int, x["page"].split("-"))
        assert first == previous + 1 and last >= first
        previous = last
        code, name, day, room, session_id, kind = slots.pop(first)
        names = [clean(" ".join(a.get(k,"") for k in ("given","family","suffix"))) for a in x["author"]]
        category = {"ALT": "Alternate", "OD": "On demand"}.get(kind, "In person")
        record = dict(id=x["DOI"].split(".")[-1], title=clean(x["title"][0]), authors=names,
                      code=code, session=name, type=category, presentation=f"pp. {first}–{last}",
                      doi=x["DOI"], url=f"https://www.ion.org/gnss/sessions.cfm?sessionID={session_id}")
        if kind != "OD":
            record.update(date=f"2026-09-{day:02}", room=room)
        if kind not in ("ALT","OD"):
            assert (code,kind) not in used
            used.add((code,kind))
            record["time"] = kind
        records.append(record)
    assert not slots and previous == 3647
    assert len(records) == len({r["id"] for r in records}) == len({r["title"] for r in records}) == 262
    assert sum(len(r["authors"]) for r in records) == 1218
    assert Counter(r["type"] for r in records) == {"In person":190, "Alternate":34, "On demand":38}
    return records


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--metadata", type=Path, help="Optional Crossref items array")
    args = parser.parse_args()
    result = build(json.loads(args.metadata.read_bytes()) if args.metadata else metadata())
    Path(__file__).with_name("data.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2)+"\n", encoding="utf-8", newline="\n")
    print(len(result), "papers in", len(SESSIONS), "sessions")
