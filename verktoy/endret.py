#!/usr/bin/env python3
"""Når ble hver side SIST REELT endret? (28.12.2026)

Guidene bygges på nytt hver uke, og da får alle ny dato selv om vinene er de samme (28.12: 50 av 64
sider var bare ny dato). Søkemotorene skal bare få høre om ekte endringer, ellers slutter de å stole
på `lastmod` og IndexNow. Fingeravtrykket regnes derfor UTEN oppdateringsdatoene. Tilstanden ligger i
`verktoy/endret.json`: {sti: [fingeravtrykk, dato]}, skrives av bygg.py, og er uavhengig av git-historikk
(ukesjobben kloner bare siste commit).

    python3 verktoy/endret.py --meld     # nettadressene som er reelt endret i siste commit (for indexnow.sh)
"""
import datetime as dt, hashlib, json, re, subprocess, sys
from pathlib import Path

ROT = Path(__file__).resolve().parent.parent
FIL = ROT / "verktoy" / "endret.json"
DOM = "https://vingpt.no"
MND = "januar|februar|mars|april|mai|juni|juli|august|september|oktober|november|desember|" \
      "januari|februari|maj|juni|juli|augusti|december|" \
      "January|February|March|May|June|July|August|October|December"


def vask(html):
    """Siden uten dateModified og uten datoen i «Sist oppdatert …»-linja."""
    html = re.sub(r'("dateModified":\s*")\d{4}-\d\d-\d\d', r"\1", html)
    return re.sub(rf"((?:[Oo]ppdatert|[Uu]ppdaterade?|[Uu]pdated) (?:den )?)\d{{1,2}}\.? (?:{MND}) \d{{4}}", r"\1", html)


def avtrykk(html):
    return hashlib.sha256(vask(html).encode()).hexdigest()[:16]


def les(tekst=None):
    try:
        return json.loads(FIL.read_text() if tekst is None else tekst)
    except (OSError, ValueError):
        return {}


def oppdater(stier, i_dag=None, rot=ROT, gammel=None):
    """{sti: [avtrykk, dato]}: uendret innhold beholder datoen sin, nytt eller endret får dagens."""
    i_dag = i_dag or dt.date.today().isoformat()
    gammel = les() if gammel is None else gammel
    ut = {}
    for sti in stier:
        a = avtrykk((rot / sti / "index.html").read_text(encoding="utf-8"))
        ut[sti] = gammel[sti] if gammel.get(sti, [None])[0] == a else [a, i_dag]
    return ut


def skriv(t):
    FIL.write_text(json.dumps(t, ensure_ascii=False, indent=0, sort_keys=True) + "\n")


def endrede(ny, gammel):
    """Stier med nytt avtrykk."""
    return [s for s in sorted(ny) if ny[s][0] != gammel.get(s, [None])[0]]


if __name__ == "__main__":
    if sys.argv[1:] != ["--meld"]:
        sys.exit(__doc__)
    r = subprocess.run(["git", "-C", str(ROT), "show", "HEAD~1:verktoy/endret.json"], capture_output=True, text=True)
    if r.returncode == 0:
        print("\n".join(f"{DOM}/{s}" for s in endrede(les(), les(r.stdout))))
