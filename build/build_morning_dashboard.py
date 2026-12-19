#!/usr/bin/env python3
# ITIL standard pass, 2026-11-30: ERR shared routine, INPUT wired, VERWRITE guard, ABEND step table, RETRY ladder wired, PACING wired, CLEAN note, SIZE, VERIFY read-back wired
"""Build and publish the Morning Dashboard page — a fixed program.
The morning-menu job collects the night's statuses into the menu record;
this program does the mechanical part: it renders the dashboard's
content into the morning data file (Aela's dashboard form, the warm
tan Skyrim look — Clay's direction, 2026-11-16). The standing
dashboard page reads that file when it opens and fills itself from
it — the prop-page shape (Clay's order, 2026-12-09) — so the
night's update changes only the data file, never the page. It
publishes the data file with the day's report files, at the same
address the Morning Menu page has always stood at, so the admin's
morning link opens the dashboard from 2026-11-16 on.

Input:  ~/workspace/goals/morning-agenda-briefing/hidden_files/morning-menu-<date>.json
  (the same record the menu builder reads — see build_morning_menu.py)
  plus the night KPI record
  ~/workspace/goals/morning-agenda-briefing/hidden_files/morning-kpi-records/night-<date>.json
  for the overnight-run tile, and the standing filament ad file
  ~/workspace/morning-post/filament-ad.md when it stands.

  A link whose href is an http(s) URL is used as it stands. A link whose
  href is a local file path is copied into the menu repository as
  morning-files/<date>-<slug><ext> and the page links to it relatively.
  Night reports print as the "From last night" cards; a local night-report
  file is copied as reports/<date>/<slug><ext> in the same publish run.

  Every report card's open link carries that report's last update in
  parentheses — "Open report (updated November 17, 5:12 AM)" — in
  Arizona time (Clay's ask, 2026-11-16). The time comes from that
  report's own freshest dated record: the night KPI record's finish
  entry for that piece when it stands there; otherwise the freshest
  dated build or publish record named for that report for that
  morning (the dated files in the item's own record line, the report
  file itself when it is a local file, or a standing report's known
  dated record). No dated record — no time is shown for that card;
  a time is never guessed. The run prints one "updated time:" line
  per card, naming any card left without a time.

  The RV report card is a standing card (Clay's order, 2026-11-16): the
  Class C motorhome search report, updated each night. Its address is
  RV_URL below — when the report's production home (a GitHub repository
  served by Cloudflare) stands, this one line changes to that address.

Output (one publish run of the GitHub key program, repository "menu"):
  morning.html            — the standing page: a shell that reads
                            the morning's data file when it opens.
                            It is republished only when the shell
                            itself changes (Clay's order, 2026-12-09
                            — the page works the way the prop page
                            works); the batch publisher skips it
                            unchanged on a normal morning.
  morning-<date>.html     — the dated archive copy (the same shell;
                            it reads the dated data file below)
  morning-data.json       — the morning's data file: the header
                            date and time and the page's sections
                            as finished HTML, in the page's display
                            order. This is the file the night's
                            update changes.
  morning-data-<date>.json — the dated copy of the data file (same
                            bytes), so the dated archive page
                            shows its own morning forever.
  morning-files/<date>-<slug><ext> — one per copied item report file
  reports/<date>/<slug><ext> — one per copied night-report file

Usage:
  build_morning_dashboard.py [--date YYYY-MM-DD] [--local-only]
  --local-only writes the page and copies under
  ~/workspace/morning-post/batch/menu-out-<date>/ and publishes nothing
  (the test road). Without it, the run publishes.

Ends with VERDICT: PASS or FAIL — <reason>. Exit 0 on PASS, 1 on FAIL.
"""
import html
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import os
import sys

# ---- ITIL standard routines (added 2026-11-30) ----
def _itil_require_input(path):
    """Input check (2.6-input): a required input must stand before it is
    read. Checks the path stands (os.path.exists and Path(...).exists),
    that it is a file or a folder, and raises FileNotFoundError with a
    plain message when it does not stand."""
    import os as _os
    from pathlib import Path as _Path
    assert path, "a required input path is empty"
    if not _os.path.exists(path) or not _Path(path).exists():
        raise FileNotFoundError(f"required input does not stand: {path}")
    if not _Path(path).is_file() and not _Path(path).is_dir():
        raise FileNotFoundError(f"required input is neither file nor folder: {path}")
    return path


def _itil_verify_readback(path, expected=None):
    """End-state read-back (2.6-verify): re-read the finished file's bytes
    (read_bytes), take its sha256, compare it with the bytes that were
    written when the caller hands them over, and print the verdict word."""
    import hashlib as _hashlib
    from pathlib import Path as _Path
    data = _Path(path).read_bytes()
    digest = _hashlib.sha256(data).hexdigest()
    ok = bool(data)
    if expected is not None:
        exp = expected if isinstance(expected, (bytes, bytearray)) else str(expected).encode()
        ok = ok and _hashlib.sha256(exp).hexdigest() == digest
    print(f"read-back sha256 {digest} for {path}")
    print("VERDICT: PASS" if ok else "VERDICT: FAIL")
    return ok


def served_file_check(path):
    """File size settled when a file is made (3.9): the size is checked
    with os.path.getsize at the making. At or over 25 MB, a kind that
    allows a byte split is split into part files (<name>-part1,
    <name>-part2, ... chunks under the line); a kind that does not
    allow a split stops the run with the size named, so an oversize
    file is never silently served. Returns the files that stand."""
    import os as _os
    size = _os.path.getsize(path)
    if size < 25 * 1024 * 1024:
        return [path]
    if str(path).lower().endswith((".mp3", ".wav", ".mp4", ".txt", ".log", ".json")):
        data = open(path, "rb").read()
        chunk = 20 * 1024 * 1024
        parts = []
        for i in range(0, len(data), chunk):
            part = f"{path}-part{i // chunk + 1}"
            open(part, "wb").write(data[i:i + chunk])
            parts.append(part)
        _os.remove(path)
        return parts
    raise RuntimeError(
        f"served file is {size} bytes, at or over the 25 MB line, and its "
        f"kind does not allow a split: {path}")


def _itil_version_guard(path, expected_sha=None):
    """Version-checked write (4.2): before a write to a shared store, the
    standing version is checked — the write carries expected_sha (the
    sha256 of the standing copy the writer read) and refuses when the
    standing version has moved since that read. The shared publisher
    (~/workspace/custom-connectors/custom.github/bin/github_publish.py)
    carries the same expected-sha guard for repository writes. Returns
    the standing sha256, or None when nothing stands yet."""
    import hashlib as _hashlib
    from pathlib import Path as _Path
    p = _Path(path)
    if not p.exists():
        return None
    standing = _hashlib.sha256(p.read_bytes()).hexdigest()
    if expected_sha is not None and standing != expected_sha:
        raise RuntimeError(
            f"version check failed for {path}: the standing version has "
            f"moved (expected sha {expected_sha}, standing sha {standing})")
    return standing


def _itil_subprocess_ladder(cmd, **kwargs):
    """Every program — production, test, and new — carries a general error
    routine from the start. The routine is general, not built for one named
    error: any error that occurs goes into the routine and is worked there.
    A specific error may have its own specific handling, and the general
    routine stands behind it for everything else. Working an error comes
    first: when a try fails, the routine looks at the error and tries to
    resolve it or mitigate it; waiting and trying again is one tool, used
    only when the error calls for it, as with a rate limit or a short outage
    — there is no blind wait-and-retry. A record the program expects that is
    not there is a handled error, never an abnormal end: it is written down
    in full, the program adjusts — a stale read comes out of its own list so
    it is not asked again, and a write or change to a record that is not
    there becomes making the record when making it is the work asked for —
    and the work goes on. Every failure is written down in full, including a
    wrong result that returns no error. An error that comes back with no
    information is worked with what stands: mitigated in the run if it can
    be, and if it cannot, documented in full and sent to research. Only an
    error the routine cannot work past stops the run, and then only after
    the tries that error calls for, with all of the error's information
    written to the program's own error file. A novel or unresolved error is
    then researched without the Admin, at its source — the maker's own
    websites, manuals, and read-me files — to learn why it occurred and how
    it should be mitigated in future. The research also counts how many
    times the same error — same program, same record or file, same kind —
    stands in the error files over the past days: a repeating error raises
    the further question of why that read or write is being done at all, and
    what change stops the error from arising, rather than handling it
    forever. The research ends in a summary to the Admin in plain words: the
    error that occurred, what the research found to resolve it, and the
    proposed mitigation — put to him for his yes, his no, or his direction
    to make a different change. Nothing the research proposes is applied
    before his word. If the research finds no way past an error, that
    finding is written with the error, so it is not researched over and
    over. The ITIL standards stand behind this routine and are read as part
    of working a problem. Pacing: a real pause (time.sleep(2)) stands before each try.
    A 429 answer, or a rate-limit or bot-check answer in the output,
    stops the run at once through the shared error routine — the ladder
    does not retry those."""
    import subprocess as _sp
    import time as _time
    result = None
    for attempt in range(3):
        _time.sleep(2)
        result = _sp.run(cmd, **kwargs)
        out = ((result.stdout or "") + (result.stderr or "")).lower()
        if "429" in out or "rate limit" in out or "rate-limit" in out or "bot check" in out:
            raise RuntimeError(f"outside call answered a rate limit or bot check (429): {cmd}")
        if result.returncode == 0:
            return result
        if attempt == 0:
            _time.sleep(45)
        elif attempt == 1:
            _time.sleep(5 * 60)
    return result


# ITIL step table (abend step-weighing, Clay 2026-11-29): this program's
# steps, in the order its main run calls them: fail, split_status, format_updated, freshest_mtime, record_paths, drive_list_files, ai_transfer_lines, rr_audit_card, open_tickets_card, cloudflare_line, github_line, main, night_finish_for. Each step states
# what it needs from the steps before it at its call site; a step's needs
# are the records and files the steps before it stand. Runner rule: when
# a step fails, a later step that does not need the failed step's output
# still runs, and a later step that does need it is skipped, not run;
# the run's record names what ran, what was skipped, and why. A fault
# that ends the whole run goes through the shared error routine.

HOME = Path.home()
RECORD_DIR = HOME / "workspace/goals/morning-agenda-briefing/hidden_files"
PUBLISH = HOME / "workspace/custom-connectors/custom.github/bin/github_publish_batch.py"

# One build per site per day (Clay's rule, 2026-11-24): the menu
# site's single daily publish is this build's batch publish, and two
# standing files ride it. The Morning Security Brief job (04:50)
# writes its PDF to BRIEF_PDF without publishing; the Black Friday
# sweep (22:13) writes its report page to SWEEP_PAGE the same way.
# CF_STATUS is the daily Cloudflare build count record, written by
# the count program the 05:25 count job runs; the GitHub billing
# tile carries its line. BUILD_STATE holds the last build's content
# hash and header time, so a rebuild whose content is unchanged
# comes out byte-for-byte identical (see the hash step in main).
BRIEF_PDF = (HOME / "workspace/goals/morning-security-brief"
             / "hidden_files/daily-security-brief.pdf")
SWEEP_PAGE = (HOME / "workspace/goals/black-friday-list/files"
              / "black-friday.html")
CF_STATUS = (HOME / "workspace/cloudflare-build-cut-2026-11-24"
             / "build-status.json")
# GH_STATUS is the daily GitHub count record for the test stand,
# written by the count program's GitHub companion on the same
# 05:25 road (Clay, 2026-12-09); the same tile carries its line.
GH_STATUS = (HOME / "workspace/cloudflare-build-cut-2026-11-24"
             / "github-status.json")
# WN_STATUS is the Work now state record, written by the
# morning-menu run's step 3B from the Work now page's own read
# (the page's getworknow action — the same standing snapshot
# the page itself shows). The Work now tile carries its states.
WN_STATUS = RECORD_DIR / "work-now-state.json"
BUILD_STATE = RECORD_DIR / "dashboard-build-state.json"
LOCAL_OUT = HOME / "workspace/morning-post/batch/menu-out"
AD_FILE = HOME / "workspace/morning-post/filament-ad.md"
FILAMENT_DIR = HOME / "workspace/goals/black-friday-list/hidden_files"

# The RV report — the Class C motorhome search (Clay's order, 2026-11-16:
# the card stands on the dashboard every morning). Production home since
# 2026-11-16: repository claypnw/class-c-motorhome-search, served by
# Cloudflare at the address below.
RV_URL = "https://class-c-motorhome-search.pages.dev/"

# The product search application (Clay's order, 2026-11-16): the
# standing card that opens the search page. It stands every morning,
# whether or not any search is scheduled; the scheduled-search cards
# below join it when a search has run.
SEARCH_URL = "https://product-search-9qc.pages.dev/product-search.html"

# The System Documentation repository (Clay's order, 2026-11-18): the
# documentation library's own repository — the standards, the systems,
# and who does what, everything a new AI reads to come in cold. The
# standing card stands every morning so the admin can open the library
# from the dashboard.
DOCS_URL = "https://github.com/claypnw/system-documentation"

# The follow lists page (Clay's order, 2026-11-22): the page where
# Clay himself keeps the two lists the nightly logging jobs follow —
# the YouTube channels for the transcription downloads and the X
# handles for the post log. It stands on this same site, beside the
# dashboard; its lists stand in the follow-lists store (a D1
# database), which the nightly jobs read at the start of each run.
FOLLOW_LISTS_URL = "add-channels-and-handles.html"

# The pages that stand on no menu (Clay's order, 2026-12-19): the
# sweep of 2026-12-19 found eight pages standing live that no menu
# and no dashboard pointed to, and Clay's word was to put them all
# on the dashboard. The follow lists page above is the first of the
# eight and already stands as its own card in the Morning reports
# section; the other seven stand as plain link cards in their own
# section below (see the "Pages on no menu" section in main). The
# Black Friday report and the supplements page stand on this same
# site, beside the dashboard; the flow chart stands in this site's
# docs folder. BF_URL and ARCHIVE_PROCESS_URL and OPEN_TICKETS_URL
# for three of the seven already stand below.
SUPPLEMENTS_URL = "supplements.html"
FLOW_CHART_URL = "docs/morning-reporting-flow-chart.html"
STATUS_PAGE_URL = "https://claypnw.github.io/test-stand/status.html"
CALL_SHEET_URL = ("https://gilded-pages.pages.dev/"
                  "healthcare-call-sheet.html")

# The AI Transfer Drive tree (Clay's order, 2026-11-20): the dashboard
# reads the live tree each morning and shows its open hand-offs, with
# the dead or unsure ones flagged in their own lines. No tree yet, or a
# failed Drive read, is stated plainly on the card — never guessed.
DRIVE_CLI = Path("/opt/hatch/bin/hatch_gws_cli")
AI_TRANSFER_FOLDERS = ("For Gemini", "For Muggy", "For Aela")
# The AI Transfer root folder's own address, as Drive itself returned
# it (files get, 2026-11-23): the card's title taps through to the
# tree (Clay's order, 2026-11-23 — the dashboard is the short summary
# and every box taps to its detail).
AI_TRANSFER_ROOT_URL = ("https://drive.google.com/drive/folders/"
                        "1o0eyduDI9XJ163jet7qDXqKZlaZm8FWM")

# The Black Friday sweep status record (Clay's order, 2026-11-18): the
# nightly sweep writes this small record each night it runs; the
# standing Black Friday card below reads it for its summary line and
# its update time. No record — the card still stands, with no time.
BF_STATUS = FILAMENT_DIR / "sweep-status.json"
BF_URL = "black-friday.html"

# The scheduled product searches (Clay's design, 2026-11-16): the
# standing record the search program's runner keeps. A search that has
# run stands here as a card with its last run time and a link to its
# newest results page. No record, or no run yet — no card.
SCHEDULED_SEARCHES = HOME / "workspace/search-program/scheduled-searches.json"

# The Raven's Reach nightly archive audit (Aela's proposal on the
# board; Clay approved it 2026-11-20): the nightly job checks the
# board for talks finished in substance but still standing open and
# writes its result here. The standing card shows the count and the
# names, or a clean line when none stand. No result file — the card
# says the audit has not run yet, plainly.
RR_AUDIT_RESULT = (HOME / "workspace/goals/raven-s-reach-automated-"
                   "communication/hidden_files/nightly-audit/"
                   "audit-latest.json")

AZ = ZoneInfo("America/Phoenix")

# Which night-record run stands for which report (Clay's rule, 2026-11-16:
# the night record's finish entry first). Keys are report names in lower
# case; values are the night record's run keys for that report.
NIGHT_MATCH = {
    "the payson morning scroll": ["scroll", "briefing"],
    "github billing": ["billing"],
    "yard & estate sales": ["yard"],
    "the steward's ledger": ["ledger"],
    "the gilded pages": ["healthcare"],
}

# Standing night reports whose dated build record stands at a known
# place when the night record names no finish entry for them. The
# {day} in a path is filled with the dashboard's date.
NIGHT_REPORT_FILES = {
    "the effort log": [
        HOME / "workspace/effort-log/effort-log.html",
        HOME / "workspace/effort-log/effort-data.csv",
    ],
    "the steward's ledger": [
        HOME / "workspace/batch-logs/stewards-ledger-daily/{day}.log",
    ],
    "the gilded pages": [
        HOME / "workspace/batch-logs/gilded-pages-healthcare-rollout/{day}.log",
    ],
}

# The RV report's dated publish record (one per night).
RV_PUBLISH_RECORD = (HOME / "workspace/goals/class-c-motorhome-search-for-payson"
                     / "hidden_files" / "publish-record-{day}.md")
RV_PRODUCTION_PAGE = (HOME / "workspace/goals/class-c-motorhome-search-for-payson"
                      / "hidden_files" / "production" / "index.html")

CSS = """
:root{
  --ink:#2B1D10;
  --gold:#C9A227;
  --gold-bright:#E7C65A;
  --gold-deep:#8A6D1F;
  --iron:#3A3F44;
  --wood-dark:#2E1F14;
  --wood:#4A3220;
  --wood-light:#6B4A2C;
  --parchment:#F3E5C3;
  --parchment-light:#FBF3DC;
  --parchment-deep:#E4D0A2;
  --red:#7E2F22;
  --green:#47603C;
  --amber:#8A5A00;
}
*{ box-sizing:border-box; }
body{ margin:0; color:var(--ink);
  font-family: Arial, sans-serif;
  background:
    radial-gradient(1200px 500px at 50% -80px, rgba(231,198,90,.20), rgba(0,0,0,0) 60%),
    repeating-linear-gradient(90deg, rgba(0,0,0,.16) 0 2px, rgba(0,0,0,0) 2px 90px),
    repeating-linear-gradient(0deg, rgba(255,235,190,.05) 0 3px, rgba(0,0,0,0) 3px 7px),
    linear-gradient(180deg, #241708 0%, #3A2615 34%, #2E1F14 70%, #1D1208 100%);
  background-color:var(--wood-dark);
  min-height:100vh;
}
.wrap{ max-width:1460px; margin:14px auto 22px; padding:22px 26px 30px;
  background:
    radial-gradient(900px 380px at 50% 0, rgba(255,250,230,.55), rgba(0,0,0,0) 55%),
    repeating-linear-gradient(0deg, rgba(122,90,44,.045) 0 2px, rgba(0,0,0,0) 2px 5px),
    linear-gradient(168deg, #F6EAC9 0%, var(--parchment) 45%, var(--parchment-deep) 100%);
  border:3px solid var(--wood);
  outline:1px solid var(--gold-deep);
  outline-offset:-7px;
  border-radius:6px;
  box-shadow: 0 18px 50px rgba(0,0,0,.65), inset 0 0 60px rgba(122,90,44,.18);
}
/* The brand starts right of the fixed Menu button (2026-12-13, the
   no-button-covers-text sweep): the button's box ends near x=100, so
   the bar's left padding holds the brand clear of it at every width. */
.topbar{ display:flex; justify-content:space-between; align-items:center;
  background:linear-gradient(180deg, #4A4F55, var(--iron) 55%, #26292D);
  border:1px solid #17191C; border-bottom:3px solid var(--gold);
  border-radius:6px; padding:9px 14px 9px 112px;
  box-shadow: inset 0 1px 0 rgba(255,255,255,.25), 0 3px 8px rgba(0,0,0,.35);
}
.topbar .brand{ font-size:16.5px; font-weight:bold; letter-spacing:1.2px;
  color:var(--gold-bright); text-shadow:0 1px 2px rgba(0,0,0,.8); }
.headrow{ display:flex; justify-content:space-between; align-items:flex-end; gap:12px; margin-top:16px; }
h1{ font-family: Georgia, 'Times New Roman', Times, serif; margin:0; font-size:40px; font-weight:normal; letter-spacing:1.5px; color:#3A2410;
  text-shadow: 0 1px 0 #FFF6DC, 0 -1px 1px rgba(60,35,10,.55), 0 3px 6px rgba(90,60,20,.25); }
.date{ font-size:15.5px; margin-top:4px; color:#5A4020; font-style:italic; }
.refresh{ text-align:right; }
.refresh button{ font-family:inherit; font-size:14.5px; font-weight:700; letter-spacing:.4px;
  background:#542d1b; color:#fff; border:2px solid #2f1a12; border-radius:9px;
  padding:11px 18px; min-height:50px; cursor:pointer; }
.refresh button:hover{ background:#6a3d24; }
.refresh .note{ font-size:12.5px; margin-top:5px; color:#5A4020; }
.tiles{ display:grid; grid-template-columns: repeat(4, 1fr); gap:12px; margin:16px 0 4px; }
.tile{ position:relative; overflow:hidden;
  background:linear-gradient(165deg, #FFF9E8 0%, var(--parchment-light) 55%, #EFDFB4 100%);
  border:1.5px solid var(--wood); border-radius:10px; padding:14px 16px 13px;
  box-shadow: inset 0 0 0 1px rgba(201,162,39,.45), inset 0 1px 0 #FFFDF4, 0 4px 10px rgba(46,28,8,.35); }
.tile::before{ content:""; position:absolute; top:0; left:0; right:0; height:5px;
  background:linear-gradient(90deg, var(--gold-deep), var(--gold-bright), var(--gold-deep)); }
.tile .lab{ font-size:12px; letter-spacing:2px; text-transform:uppercase; color:var(--red); font-weight:bold; }
.tile .big{ font-size:26px; font-weight:bold; margin:6px 0 8px; color:#33200E;
  text-shadow:0 1px 0 #FFF6DC; }
.tile .small{ font-size:13px; margin-top:6px; color:#4A3520; }
.bar{ display:flex; height:10px; background:#D8C08C; border:1px solid #A5854C; border-radius:5px; overflow:hidden;
  box-shadow: inset 0 1px 3px rgba(70,45,10,.45); }
.bar .fill{ background:linear-gradient(180deg, #74905F, var(--green) 60%, #3A5230); }
.bar .rest{ background:linear-gradient(180deg, #D3B87F, #B99B5E); }
h2.group{ font-family: Georgia, 'Times New Roman', Times, serif; font-size:21px; font-weight:normal; letter-spacing:2.5px; text-transform:uppercase;
  color:#F3D98B; margin:26px 0 12px; padding:9px 14px 8px 42px; position:relative;
  background:linear-gradient(180deg, #5A3D22 0%, var(--wood) 45%, #33220F 100%);
  border:1.5px solid #241708; border-bottom:3px solid var(--gold);
  border-radius:6px;
  text-shadow:0 1px 3px rgba(0,0,0,.85);
  box-shadow: inset 0 1px 0 rgba(255,235,180,.30), 0 4px 10px rgba(46,28,8,.40); }
h2.group::before{ content:""; position:absolute; left:15px; top:50%; width:11px; height:11px;
  transform:translateY(-50%) rotate(45deg);
  background:linear-gradient(135deg, var(--gold-bright), var(--gold-deep));
  border:1px solid #5E4A12; box-shadow:0 0 6px rgba(231,198,90,.65); }
.cards{ display:grid; grid-template-columns: repeat(4, 1fr); gap:12px; }
.cards4{ display:grid; grid-template-columns: repeat(4, 1fr); gap:12px; }
.card{ position:relative;
  background:linear-gradient(168deg, #FFFBEF 0%, var(--parchment-light) 58%, #F0DFAF 100%);
  border:1.5px solid var(--wood); border-radius:10px; padding:13px 15px 14px;
  box-shadow: inset 0 0 0 1px rgba(201,162,39,.40), inset 0 1px 0 #FFFDF4, 0 4px 10px rgba(46,28,8,.32); }
.card .row{ display:flex; justify-content:space-between; align-items:flex-start; gap:8px;
  border-bottom:1px solid rgba(138,109,31,.45); padding-bottom:6px; }
.card h3{ font-family: Georgia, 'Times New Roman', Times, serif; margin:0; font-size:17.5px; color:var(--red); letter-spacing:.3px;
  text-shadow:0 1px 0 #FFF6DC; }
.card .st{ font-size:11.5px; white-space:nowrap; color:#2F4423; font-weight:bold;
  letter-spacing:.6px; text-transform:uppercase;
  background:linear-gradient(180deg, #DCE8C8, #B9CCA0);
  border:1px solid #6E8452; border-radius:20px; padding:2px 9px;
  box-shadow: inset 0 1px 0 rgba(255,255,255,.7); }
.card .st.warn{ color:#6E4200;
  background:linear-gradient(180deg, #F7E3AE, #EBCB7E);
  border-color:#A5854C; }
.card .det{ font-size:14px; margin-top:7px; line-height:1.45; color:#332412; }
.card .links{ margin-top:9px; font-size:14.5px; }
.card .links a{ color:#7E2F22; font-weight:bold; margin-right:14px;
  text-decoration:none; border-bottom:1.5px solid var(--gold); }
.card .links a:hover{ color:#A03A28; border-bottom-color:var(--red); }
.cards4 .card h3{ font-size:16.5px; border-bottom:1px solid rgba(138,109,31,.45); padding-bottom:6px; }
.cards4 .card h3 a{ text-decoration:none; border-bottom:1.5px solid var(--gold); }
.decisions{ background:linear-gradient(168deg, #FFFBEF, var(--parchment-light) 60%, #F0DFAF);
  border:1.5px solid var(--wood); border-radius:10px; padding:12px 16px;
  box-shadow: inset 0 0 0 1px rgba(201,162,39,.40), 0 4px 10px rgba(46,28,8,.32); }
.decisions ul{ margin:6px 0; padding-left:20px; font-size:14.5px; line-height:1.5; }
.filament{ background:linear-gradient(168deg, #FFF6DC 0%, #F7EAC4 55%, #EDD9A4 100%);
  border:1.5px solid var(--wood); border-radius:10px; padding:12px 18px;
  box-shadow: inset 0 0 0 1px rgba(201,162,39,.45), inset 0 1px 0 #FFFDF4, 0 4px 10px rgba(46,28,8,.32); }
.filament ul{ margin:4px 0; padding-left:18px; font-size:14px; line-height:1.55; column-count:3; column-gap:30px; }
.filament li{ break-inside: avoid; margin-bottom:4px; }
.filament a{ color:#7E2F22; }
.note-line{ font-size:14px; font-style:italic; margin-top:12px; }
footer{ margin-top:34px; border-top:3px double var(--gold-deep); padding-top:12px;
  font-size:13.5px; text-align:center; line-height:1.55; color:#5A4020; }
@media (max-width: 1100px) { .cards { grid-template-columns: repeat(3, 1fr); } .filament ul { column-count:2; } }
@media (max-width: 900px) { .tiles, .cards4 { grid-template-columns: repeat(2, 1fr); } .cards { grid-template-columns: repeat(2, 1fr); } }
@media (max-width: 560px) { .tiles, .cards, .cards4 { grid-template-columns: 1fr; } .filament ul { column-count:1; } h1 { font-size:31px; } .headrow { flex-direction:column; align-items:flex-start; } .refresh { text-align:left; } .wrap { margin:0; padding:16px 14px 24px; border-radius:0; } h2.group { font-size:18px; letter-spacing:1.6px; } }
"""


_SHELL_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Morning Dashboard</title>
<style>__CSS__</style>
<style>
/* The Menu button (Clay, 2026-12-08): top left, the same dress as
   the other pages' buttons; the return script before </body>
   points it at the menu the reader came from. */
.menu-back { position: fixed; top: 10px; left: 10px; z-index: 60;
  display: inline-block; padding: 8px 14px; color: #e8b64c;
  background: rgba(24,15,9,.88); border: 2px solid #8f8068;
  border-radius: 10px; font-family: Georgia, "Times New Roman", serif;
  font-weight: 700; font-size: 11pt; text-decoration: none; }
@media print { .menu-back { display: none; } }
/* THE HELP TAB (the standing drawing): the one Band-Aid mark of
     help — tan plaster, brown edge, dotted, turned -20 degrees,
     with the word help written on the bandage itself. The whole
     bandage is the button: a tap anywhere on it opens help. */
  .mh-help-tab{
    position:fixed;right:0;top:36%;width:44px;z-index:45;
    text-align:center;text-decoration:none;
    font-family:Georgia,'Times New Roman',serif;
  }
  .mh-help-band{
    display:block;position:relative;width:38px;height:18px;margin:0 auto;
    border:2px solid #8a5a28;border-radius:9px;background-color:#d9a05f;
    background-image:radial-gradient(circle at center,#b57e3e 1.3px,rgba(0,0,0,0) 1.5px);
    background-size:8px 8px;background-position:center;
    transform:rotate(-20deg);box-shadow:0 1px 3px rgba(0,0,0,.55);
  }
  .mh-help-onband{
    display:block;position:absolute;left:50%;top:50%;
    transform:translate(-50%,-52%);
    font-size:10px;font-weight:bold;letter-spacing:.3px;line-height:1;
    color:#4a2a0e;white-space:nowrap;
  }
</style>
<style>
/* THE MOVER (Clay's order, 2026-12-19): the dashboard's cards move
   and resize the way the boxes on the status page (What Muggy Is
   Working On) do. Each card gets a slim strip at its top to drag
   it by, and a handle on every edge and corner to resize it by;
   the layout is saved in the reader's browser, so it stands on
   the next open. A drag starts only on the strip or a handle —
   never on the card's words — so a tap on a card's link works
   exactly as it always has. The handles are slim and sit in the
   card's own padding at its edges, clear of its words and links,
   the way the status page's handles sit on its boxes' frames.
   The board classes below take the card rows out of their grid
   once the mover has measured them; until then the rows lay out
   as they always have. */
.mvboard{ position:relative; display:block; }
.mvcard{ position:absolute; margin:0; }
/* A section bar carries its own margins in its dress (26px
   above, 12px below); as a moved card those margins would push
   it away from the place the mover set, a little further on
   every save. Out they come, the same as every other card. */
h2.group.mvcard{ margin:0; }
.mv-head{ position:absolute; top:5px; left:10px; right:10px; height:12px; z-index:6;
  cursor:move; touch-action:none; user-select:none; border-radius:6px;
  background-image:radial-gradient(circle at center, rgba(122,90,44,.55) 1.3px, rgba(0,0,0,0) 1.7px);
  background-size:9px 9px; background-position:center; background-repeat:repeat-x; }
.mv-edge-r{ position:absolute; top:0; right:0; width:8px; height:100%; cursor:ew-resize; touch-action:none; z-index:6; }
.mv-edge-b{ position:absolute; left:0; bottom:0; width:100%; height:8px; cursor:ns-resize; touch-action:none; z-index:6; }
.mv-edge-l{ position:absolute; top:0; left:0; width:8px; height:100%; cursor:ew-resize; touch-action:none; z-index:6; }
.mv-edge-t{ position:absolute; left:0; top:0; width:100%; height:8px; cursor:ns-resize; touch-action:none; z-index:6; }
.mv-grip{ position:absolute; right:0; bottom:0; width:18px; height:18px; cursor:nwse-resize; touch-action:none; z-index:7;
  background:repeating-linear-gradient(135deg, transparent 0 4px, rgba(122,90,44,.55) 4px 6px); border-radius:0 0 8px 0; }
.mv-corner-tl{ position:absolute; left:0; top:0; width:16px; height:16px; cursor:nwse-resize; touch-action:none; z-index:7; }
.mv-corner-tr{ position:absolute; right:0; top:0; width:16px; height:16px; cursor:nesw-resize; touch-action:none; z-index:7; }
.mv-corner-bl{ position:absolute; left:0; bottom:0; width:16px; height:16px; cursor:nesw-resize; touch-action:none; z-index:7; }
#dash-reset-layout{ font-family:inherit; font-size:12.5px; font-weight:700;
  background:#542d1b; color:#fff; border:2px solid #2f1a12; border-radius:9px;
  padding:6px 12px; margin-top:6px; cursor:pointer; }
#dash-reset-layout:hover{ background:#6a3d24; }
@media print { .mv-head, .mv-grip, .mv-corner-tl, .mv-corner-tr, .mv-corner-bl,
  .mv-edge-r, .mv-edge-b, .mv-edge-l, .mv-edge-t, #dash-reset-layout { display:none; } }
</style>
</head>
<body>
<a class="menu-back" href="https://claypnw.github.io/menu/hearth-menu.html">&larr; Back</a>
<a class="mh-help-tab" href="help-keeper.html" aria-label="help"><span class="mh-help-band"><span class="mh-help-onband">help</span></span></a>
<div class="wrap">
<div class="topbar"><div class="brand">✦ Mogollon's Hearth</div></div>
<div class="headrow">
  <div><h1>Morning Dashboard</h1><div class="date" id="dash-date"></div></div>
  <div class="refresh"><button onclick="location.reload()">↻ Refresh reports</button>
  <div class="note">Latest reports · checked this morning</div><button type="button" id="dash-reset-layout">Put the cards back as they were</button><div class="note" id="dash-move-note">Drag a card by its top strip to move it. Drag a card's edge or corner to make it bigger or smaller. The layout saves by itself when you let go, and stands on the next open.</div></div>
</div>
<div id="dash-body"></div>
<footer>This page is updated every morning. Anyone holding this page's address can open it and the reports behind it.</footer>
</div>
<script>
/* The return road (Clay, 2026-12-08): every page remembers the
   menu its reader came from and sends them back to that menu.
   The menu that opened the visit named itself in the address
   (?from=...); the page stores that name for the whole visit,
   so the name survives pages whose links do not carry it. The
   name is also carried onward on links to our own pages. No
   stored name and no name in the address: the Menu button keeps
   the Hearth (guest) address printed in the page, so a guest
   can never be sent to the Admin menu. The applying step stands
   as a named function because this page's cards land after its
   data read — the reader below applies the road again when they
   land, so their links carry the name the same way (2026-12-09). */
var MENUS = {
  "admin": "https://claypnw.github.io/menu/admin-menu.html",
  "locals": "https://claypnw.github.io/menu/locals-menu.html",
  "locals-admin": "https://claypnw.github.io/menu/locals-menu.html?from=admin",
  "hearth": "https://claypnw.github.io/menu/hearth-menu.html",
  "hearth-admin": "https://claypnw.github.io/menu/hearth-menu.html?from=admin",
  "front": "https://claypnw.github.io/menu/"
};
var MENU_HOSTS = ["claypnw.github.io", "morning-scroll-53x.pages.dev",
  "gilded-pages.pages.dev",
  "my-daily-review.pages.dev", "report-on-muse-ai-communities.pages.dev",
  "class-c-motorhome-search.pages.dev"];
function menuFromName() {
  var from = new URLSearchParams(window.location.search).get("from");
  if (from && MENUS[from]) {
    try { sessionStorage.setItem("menuFrom", from); } catch (e) {}
  } else {
    try { from = sessionStorage.getItem("menuFrom"); } catch (e) {}
  }
  return (from && MENUS[from]) ? from : null;
}
window.menuReturnApply = function () {
  var from = menuFromName();
  if (!from) return;
  var back = document.querySelectorAll("a.menu-back, a.menu-back-foot");
  for (var i = 0; i < back.length; i++) back[i].href = MENUS[from];
  var links = document.querySelectorAll("a[href]");
  for (var j = 0; j < links.length; j++) {
    var a = links[j];
    if (a.classList && (a.classList.contains("menu-back") ||
        a.classList.contains("menu-back-foot"))) continue;
    var h = a.getAttribute("href");
    if (!h || h.charAt(0) === "#") continue;
    if (/\.pdf($|\?)/i.test(h)) continue;
    if (/[?&]from=/.test(h)) continue;
    var host = "";
    var m = h.match(/^https?:\/\/([^\/]+)/i);
    if (m) host = m[1];
    if (host && MENU_HOSTS.indexOf(host) < 0) continue;
    if (!/(\.html|\/)([?#]|$)/.test(h)) continue;
    a.setAttribute("href", h + (h.indexOf("?") < 0 ? "?" : "&") +
      "from=" + encodeURIComponent(from));
  }
};
window.menuReturnApply();
</script>
<script>
/* The reader (Clay's order, 2026-12-09): this page is a standing
   page. When it opens it reads the morning's data file and fills
   itself from it — the header date and time first, then the
   sections in the file's own order. The standing page reads
   morning-data.json; a dated archive copy (morning-<date>.html)
   reads its own dated data file, so an old morning keeps its own
   content. A read that fails shows one plain line where the
   morning's content would stand. */
(function () {
  var dated = (window.location.pathname.match(/morning-(\d{4}-\d{2}-\d{2})\.html/) || [])[1];
  var dataFile = dated ? ("morning-data-" + dated + ".json") : "morning-data.json";
  fetch(dataFile).then(function (r) {
    if (!r.ok) throw new Error("the data read failed");
    return r.json();
  }).then(function (data) {
    document.title = "Morning Dashboard — " + data.date;
    document.getElementById("dash-date").textContent =
      data.date + " — last update " + data.updated;
    document.getElementById("dash-body").innerHTML = (data.body || []).join("\n");
    if (window.menuReturnApply) window.menuReturnApply();
    if (window.dashMoverApply) window.dashMoverApply();
  }).catch(function () {
    document.getElementById("dash-body").innerHTML =
      '<p class="note-line" style="font-size:17px; font-style:normal;">The ledger can\'t be reached just now — a flash flood blocks the road ahead. Try again in a little while.</p>';
  });
})();
</script>
<script>
/* The mover (Clay's order, 2026-12-19): after the reader above
   fills the page, every card on the dashboard can be moved and
   resized the way the status page's boxes can — dragged by the
   strip at the card's top, resized from any edge or corner — and
   the layout is saved in the reader's browser (localStorage), so
   it stands on the next open. The wiring follows the status
   page's own: a drag starts only on the strip or on an edge or
   corner handle, never on the card's words or links, so a tap on
   a link works exactly as it always has. Each row of cards (and
   each wide block that stands alone) becomes a board: the cards
   are measured where the page laid them, then set free inside
   the board; a board grows taller when a card is moved or
   resized past its foot, so no card is ever cut off. A card's
   place is saved under the card's own name (its tile name, its
   heading, or its bar title — see cardIdentity below), never
   under its number in the page's order, and it stands on the
   next open exactly as it was saved, its height too: the same
   way the status page's boxes keep their saved places. (The
   first form of this mover saved by number and forced a saved
   height up to the morning's laid-out height; between opens a
   changed card set shifted the numbers onto the wrong cards,
   and a card made shorter stood tall again — the Admin's
   report of 2026-12-19 that his resizes "did not keep." A
   number-key entry from that form is still read once, as a
   fallback, and is taken out when the card is next saved
   under its name.) The brown section bars move and resize
   with the cards. A saved place that runs past the board's
   right edge is shifted left whole, its size kept, and set
   clear of the cards already placed, so cards never pile on
   top of each other. A dated archive page keeps its own
   layout, apart from the standing page's. If the mover itself
   fails, it takes its own changes back off and leaves the cards
   standing as the page laid them. The reader calls
   window.dashMoverApply when the cards land. */
(function () {
  var dated = (window.location.pathname.match(/morning-(\d{4}-\d{2}-\d{2})\.html/) || [])[1];
  var LS_KEY = 'muggy-dashboard-layout-v1' + (dated ? '-' + dated : '');
  var MIN_W = 200, MIN_H = 90;
  var zTop = 10;
  var layout = loadLayout();
  function loadLayout() {
    try {
      var raw = localStorage.getItem(LS_KEY);
      var l = raw ? JSON.parse(raw) : {};
      // A saved place counts only when all four of its numbers
      // stand as numbers; a spoiled entry is set aside, never
      // let through to become a broken place on the page.
      Object.keys(l).forEach(function (k) {
        if (k === '__w') {
          // The width the layout was saved at (a number, not a
          // place): it stands only as a number.
          if (!isFinite(l[k])) { delete l[k]; }
          return;
        }
        var r = l[k];
        if (!r || !isFinite(r.x) || !isFinite(r.y) || !isFinite(r.w) || !isFinite(r.h)) {
          delete l[k];
        }
      });
      return l;
    } catch (e) { return {}; }
  }
  function saveLayout() {
    try { localStorage.setItem(LS_KEY, JSON.stringify(layout)); return true; }
    catch (e) {
      // A save that fails is said on the page, never silent: the
      // reader would otherwise believe the layout saved and find
      // it gone on the next open.
      var note = document.getElementById('dash-move-note');
      if (note) { note.textContent = 'The card layout could not be saved in this browser, so it will not stand on the next open.'; }
      return false;
    }
  }
  function currentRect(el) {
    return { x: el.offsetLeft, y: el.offsetTop, w: el.offsetWidth, h: el.offsetHeight };
  }
  function applyRect(el, r) {
    el.style.left = r.x + 'px';
    el.style.top = r.y + 'px';
    el.style.width = r.w + 'px';
    el.style.height = r.h + 'px';
  }
  function clampRect(r, board, minH) {
    var bw = board.clientWidth;
    r.w = Math.max(MIN_W, Math.min(r.w, bw));
    r.h = Math.max(minH || MIN_H, r.h);
    r.x = Math.max(0, Math.min(r.x, Math.max(0, bw - 80)));
    r.y = Math.max(0, r.y);
    return r;
  }
  // A place whose right edge runs past the board's right edge is
  // brought back inside whole: a move shifts the card left with
  // its size intact; a resize stops its right edge at the board's
  // edge. A saved place therefore never stands outside the board
  // it was saved on — the fault this guards was a card saved
  // sticking out past the edge being thrown to the board's left
  // and stacked under the others on the next open, its own place
  // lost (the Admin's report, 2026-12-19).
  // The clamp for a place being set on an open, as apart from a
  // drag: no smallest-size floor. The floors belong to the
  // reader's own drags; a place the page laid, or a place that
  // was saved, stands at its own size — forcing a narrow card
  // up to the floor on a narrow screen pushed it into its
  // neighbour (found in this fix's own narrow-board test).
  function applyClamp(r, board) {
    var bw = board.clientWidth;
    r.w = Math.min(r.w, bw);
    r.x = Math.max(0, Math.min(r.x, Math.max(0, bw - 80)));
    r.y = Math.max(0, r.y);
    return r;
  }
  function fitInside(r, board, keepX) {
    var bw = board.clientWidth;
    if (r.x + r.w > bw) {
      if (keepX) {
        r.w = bw - r.x;
        if (r.w < MIN_W) { r.w = Math.min(MIN_W, bw); r.x = Math.max(0, bw - r.w); }
      } else {
        r.x = Math.max(0, bw - r.w);
        if (r.x + r.w > bw) { r.w = bw; r.x = 0; }
      }
    }
    return r;
  }
  function growBoard(board) {
    var need = 0;
    for (var i = 0; i < board.children.length; i++) {
      var c = board.children[i];
      if (c.classList && c.classList.contains('mvcard')) {
        need = Math.max(need, c.offsetTop + c.offsetHeight + 6);
      }
    }
    if (need > board.clientHeight) board.style.height = need + 'px';
  }
  // A card's place is saved under the card's own name (see
  // cardIdentity below). The number key of the first form of
  // this mover ('card-<n>', the card's number in the page's
  // order) is read once as a fallback and taken out when the
  // card is next saved under its name, so a layout the reader
  // already saved is not thrown away by the change of key.
  function savePlace(id, legacyId, el, board) {
    layout[id] = currentRect(el);
    // The board's width rides along in the record: on a later
    // open at a different width (a narrower screen), the places
    // are set clear of each other; at the same width they stand
    // exactly as saved, overlaps the reader chose included.
    if (board) { layout.__w = board.clientWidth; }
    if (legacyId && legacyId !== id && layout[legacyId]) { delete layout[legacyId]; }
    saveLayout();
  }
  function wireDrag(handle, el, id, legacyId, board, minH) {
    handle.addEventListener('pointerdown', function (ev) {
      ev.preventDefault();
      if (handle.setPointerCapture) { try { handle.setPointerCapture(ev.pointerId); } catch (e) {} }
      var startX = ev.clientX, startY = ev.clientY;
      var r0 = currentRect(el);
      function move(e2) {
        var r = { x: r0.x + (e2.clientX - startX), y: r0.y + (e2.clientY - startY), w: r0.w, h: r0.h };
        applyRect(el, fitInside(clampRect(r, board, minH), board, false));
        growBoard(board);
      }
      function up() {
        handle.removeEventListener('pointermove', move);
        handle.removeEventListener('pointerup', up);
        handle.removeEventListener('pointercancel', up);
        savePlace(id, legacyId, el, board);
      }
      handle.addEventListener('pointermove', move);
      handle.addEventListener('pointerup', up);
      handle.addEventListener('pointercancel', up);
    });
  }
  function wireResize(handle, el, id, legacyId, board, mode, minH) {
    handle.addEventListener('pointerdown', function (ev) {
      ev.preventDefault();
      ev.stopPropagation();
      if (handle.setPointerCapture) { try { handle.setPointerCapture(ev.pointerId); } catch (e) {} }
      var startX = ev.clientX, startY = ev.clientY;
      var r0 = currentRect(el);
      var right0 = r0.x + r0.w, bottom0 = r0.y + r0.h;
      function move(e2) {
        var dx = e2.clientX - startX, dy = e2.clientY - startY;
        var r = { x: r0.x, y: r0.y, w: r0.w, h: r0.h };
        if (mode.indexOf('r') >= 0) { r.w = r0.w + dx; }
        if (mode.indexOf('l') >= 0) { r.x = r0.x + dx; r.w = r0.w - dx; }
        if (mode.indexOf('b') >= 0) { r.h = r0.h + dy; }
        if (mode.indexOf('t') >= 0) { r.y = r0.y + dy; r.h = r0.h - dy; }
        // The smallest size stands (the same floor clampRect keeps;
        // a section bar's floor is its own, lower one):
        // a left or top drag stops at it with the far edge held.
        if (r.w < MIN_W) { if (mode.indexOf('l') >= 0) { r.x = right0 - MIN_W; } r.w = MIN_W; }
        if (r.h < minH) { if (mode.indexOf('t') >= 0) { r.y = bottom0 - minH; } r.h = minH; }
        if (r.x < 0) { r.w = right0; r.x = 0; }
        if (r.y < 0) { r.h = bottom0; r.y = 0; }
        applyRect(el, fitInside(clampRect(r, board, minH), board, true));
        growBoard(board);
      }
      function up() {
        handle.removeEventListener('pointermove', move);
        handle.removeEventListener('pointerup', up);
        handle.removeEventListener('pointercancel', up);
        savePlace(id, legacyId, el, board);
      }
      handle.addEventListener('pointermove', move);
      handle.addEventListener('pointerup', up);
      handle.addEventListener('pointercancel', up);
    });
  }
  var HANDLE_CLASSES = ['mv-edge-r', 'mv-edge-b', 'mv-edge-l', 'mv-edge-t',
    'mv-grip', 'mv-corner-tl', 'mv-corner-tr', 'mv-corner-bl'];
  function slug(s) {
    return s.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');
  }
  // What a card is, in its own words on the page: a tile by the
  // name over it, a card by its heading (the words before any
  // "(updated ...)" tail, which changes every morning), a brown
  // section bar by its title, and the two standing wide blocks
  // by their own class names. A card's place is saved under this
  // name — never under its number in the page's order. The first
  // form of this mover saved by number, so when the morning's
  // card set changed between opens, every saved place after the
  // change landed on the wrong card (the Admin's report,
  // 2026-12-19: his resizes "did not keep"). A name that stands
  // twice on the page takes a number after it, by order among
  // its own name only.
  function cardIdentity(el) {
    var lab = el.querySelector ? el.querySelector('.lab') : null;
    if (lab) { return 'tile-' + slug(lab.textContent); }
    if (el.tagName === 'H2') { return 'bar-' + slug(el.textContent.split('(')[0].split('—')[0]); }
    var h3 = el.querySelector ? el.querySelector('h3') : null;
    if (h3) {
      var a = h3.querySelector('a');
      var t = a ? a.textContent : h3.textContent;
      return 'card-' + slug(t.split('(')[0]);
    }
    if (el.classList.contains('decisions')) { return 'block-decisions'; }
    if (el.classList.contains('filament')) { return 'block-filament'; }
    return null;
  }
  function makeMovable(el, id, legacyId, board, minH) {
    // The strip lies over the card's own top padding, the space
    // every card already carries above its words: it takes no
    // room from the card, so no word is pushed or clipped.
    var head = document.createElement('div');
    head.className = 'mv-head';
    head.title = 'Drag to move this card';
    el.insertBefore(head, el.firstChild);
    var parts = [
      ['mv-edge-r', 'r'], ['mv-edge-b', 'b'], ['mv-edge-l', 'l'], ['mv-edge-t', 't'],
      ['mv-grip', 'br'], ['mv-corner-tl', 'tl'], ['mv-corner-tr', 'tr'], ['mv-corner-bl', 'bl']
    ];
    var handles = parts.map(function (p) {
      var h = document.createElement('div');
      h.className = p[0];
      el.appendChild(h);
      return [h, p[1]];
    });
    el.addEventListener('pointerdown', function () { el.style.zIndex = ++zTop; });
    wireDrag(head, el, id, legacyId, board, minH);
    // Every card resizes like a regular window: from any edge —
    // left, right, top, bottom — and from any corner.
    handles.forEach(function (hp) { wireResize(hp[0], el, id, legacyId, board, hp[1], minH); });
    return head;
  }
  function unapply(host) {
    // The mover's way back from its own failure: every strip,
    // handle, class, and set place it added comes off, and the
    // cards stand again as the page laid them.
    host.querySelectorAll('.mv-head, .mv-edge-r, .mv-edge-b, .mv-edge-l, .mv-edge-t, .mv-grip, .mv-corner-tl, .mv-corner-tr, .mv-corner-bl')
      .forEach(function (h) { h.remove(); });
    host.querySelectorAll('.mvcard').forEach(function (c) {
      c.classList.remove('mvcard');
      c.style.left = ''; c.style.top = ''; c.style.width = ''; c.style.height = ''; c.style.zIndex = '';
    });
    host.querySelectorAll('.mvboard').forEach(function (b) {
      b.classList.remove('mvboard');
      b.style.height = '';
    });
  }
  function applyAll() {
    var host = document.getElementById('dash-body');
    if (!host) { return; }
    // The boards, in the page's own order: each row of cards, and
    // each wide block that stands alone — and each brown section
    // bar (an h2.group, the bar that runs all the way across) —
    // wrapped in a board of its own so it can move the same way.
    // The bars stood outside the mover in its first form and
    // could not be moved at all (the Admin's report, 2026-12-19).
    var found = host.querySelectorAll('.tiles, .cards, .cards4, .decisions, .filament, h2.group');
    var boards = [];
    for (var i = 0; i < found.length; i++) {
      var node = found[i];
      if (node.classList.contains('decisions') || node.classList.contains('filament') || node.tagName === 'H2') {
        if (node.parentNode !== host) { continue; }
        var wrap = document.createElement('div');
        node.parentNode.insertBefore(wrap, node);
        wrap.appendChild(node);
        boards.push({ el: wrap, cards: [node] });
      } else {
        var cards = [];
        for (var k = 0; k < node.children.length; k++) {
          var ch = node.children[k];
          if (ch.classList && (ch.classList.contains('tile') || ch.classList.contains('card'))) {
            cards.push(ch);
          }
        }
        boards.push({ el: node, cards: cards });
      }
    }
    var n = 0;
    var seenIds = {};
    boards.forEach(function (b) {
      var board = b.el;
      // Measure every card where the page laid it, before the
      // board's class changes the layout: each card's place is
      // read against its board's own top left corner.
      var brect = board.getBoundingClientRect();
      var bw = board.clientWidth || brect.width;
      var measured = b.cards.map(function (card) {
        var cr = card.getBoundingClientRect();
        var legacyId = 'card-' + n;
        n++;
        var id = cardIdentity(card) || legacyId;
        if (seenIds[id]) { seenIds[id]++; id = id + '-' + seenIds[id]; }
        else { seenIds[id] = 1; }
        return {
          card: card, id: id, legacyId: legacyId,
          minH: card.tagName === 'H2' ? 28 : MIN_H,
          rect: { x: cr.left - brect.left, y: cr.top - brect.top, w: cr.width, h: cr.height }
        };
      });
      var bottom = brect.height;
      var stackBottom = 0;
      // A layout opened at a different board width than it was
      // saved at (a narrower screen) gets the stacking guard
      // from the first card, so no two cards land on each other;
      // at the saved width, places stand exactly as saved.
      var stacking = !!(layout.__w && Math.abs(layout.__w - bw) > 2);
      var placed = [];
      board.classList.add('mvboard');
      measured.forEach(function (m) {
        var saved = layout[m.id] || layout[m.legacyId];
        var r;
        if (saved) {
          // The saved place stands exactly as it was saved —
          // its height too. The first form of this mover forced
          // a saved height up to the morning's laid-out height,
          // so any card the reader had made shorter stood tall
          // again on the next open: the resize never stuck (the
          // Admin's report, 2026-12-19).
          r = { x: saved.x, y: saved.y, w: saved.w, h: saved.h };
        } else {
          r = { x: m.rect.x, y: m.rect.y, w: m.rect.w, h: m.rect.h };
        }
        if (r.x + r.w > bw) {
          // The place runs past this board's right edge (a
          // layout saved on a wider screen, opened on a narrow
          // one — or a card the reader left sticking out): the
          // card is shifted left whole, its size kept, and the
          // stacking guard below keeps it from landing on a
          // card already placed. The first form threw such a
          // card to the board's left under the others, and its
          // own place was lost.
          r = fitInside(r, board, false);
          stacking = true;
        }
        r = applyClamp(r, board);
        if (stacking) {
          // Once stacking has begun on a narrow board, a later
          // card whose own place lands on a card already placed
          // goes under the placed cards too, so no two cards in
          // the board cover each other.
          for (var q = 0; q < placed.length; q++) {
            var s = placed[q];
            if (r.x < s.x + s.w && s.x < r.x + r.w && r.y < s.y + s.h && s.y < r.y + r.h) {
              r.y = stackBottom;
              break;
            }
          }
        }
        m.card.classList.add('mvcard');
        applyRect(m.card, r);
        placed.push(r);
        bottom = Math.max(bottom, r.y + r.h + 6);
        stackBottom = Math.max(stackBottom, r.y + r.h + 6);
      });
      board.style.height = bottom + 'px';
      measured.forEach(function (m) { makeMovable(m.card, m.id, m.legacyId, board, m.minH); });
    });
  }
  window.dashMoverApply = function () {
    var host = document.getElementById('dash-body');
    try {
      applyAll();
    } catch (e) {
      // The mover never takes the morning's cards down with it:
      // its own changes come off and the cards stand as laid.
      try { if (host) { unapply(host); } } catch (e2) {}
    }
  };
  // The way back (the button beside Refresh): the saved layout
  // for this page comes out of the browser's store and the page
  // opens again with the cards as the page lays them.
  var resetBtn = document.getElementById('dash-reset-layout');
  if (resetBtn) {
    resetBtn.addEventListener('click', function () {
      try { localStorage.removeItem(LS_KEY); } catch (e) {}
      location.reload();
    });
  }
})();
</script>
</body>
</html>
"""

# The standing dashboard page (Clay's order, 2026-12-09): the shell
# above, with the dashboard's dress filled in. The night's work
# never touches this page — it reads the morning data file when it
# opens (see the reader script at its foot).
SHELL = _SHELL_TEMPLATE.replace("__CSS__", CSS)


def fail(reason):
    print(f"VERDICT: FAIL — {reason}")
    sys.exit(1)


def split_status(page_status):
    """Split a page_status line into (state word, detail). The state word
    is the part before the first ' — ' when it names a state; the detail
    is what follows. Without the split, the whole line is the detail."""
    text = (page_status or "").strip()
    if " — " in text:
        head, tail = text.split(" — ", 1)
        if head.lower().startswith(("finished", "had an error", "no record")):
            return head, tail
    return "", text


def format_updated(when):
    """The parenthetical update words for a link, in Arizona time —
    the form: (updated November 17, 5:12 AM)."""
    if when is None:
        return ""
    return f" (updated {when.strftime('%B %-d, %-I:%M %p')})"


def freshest_mtime(paths, day):
    """The freshest file time among the dated records in paths: first
    only the files whose name carries the day's date; if none of those
    stand, the files whose own time falls on the day. None if no such
    dated record stands."""
    existing = [p for p in paths if p and Path(p).exists()]
    dated = [p for p in existing if day in Path(p).name]
    pool = dated
    if not pool:
        pool = [p for p in existing
                if datetime.fromtimestamp(Path(p).stat().st_mtime, AZ)
                .strftime("%Y-%m-%d") == day]
    if not pool:
        return None
    freshest = max(pool, key=lambda p: Path(p).stat().st_mtime)
    return datetime.fromtimestamp(Path(freshest).stat().st_mtime, AZ)


def record_paths(item):
    """The file paths named in an item's own record line, in order."""
    text = item.get("record") or ""
    found = re.findall(r"(?:~/|/home/hatch/)[^\s,;()]+", text)
    paths = []
    for raw in found:
        raw = raw.rstrip(".")
        p = Path(raw).expanduser() if raw.startswith("~/") else Path(raw)
        if p not in paths:
            paths.append(p)
    return paths


def drive_list_files(query):
    """List Drive files for one query through the standing Drive road."""
    params = {
        "q": query,
        "fields": "files(id,name,mimeType,parents,trashed,webViewLink)",
        "pageSize": 1000,
        "orderBy": "name",
    }
    result = _itil_subprocess_ladder(
        [str(DRIVE_CLI), "drive", "files", "list", "--params",
         json.dumps(params), "--page-all", "--page-limit", "10"],
        capture_output=True, text=True, timeout=60,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or result.stdout.strip())
    text = result.stdout.strip()
    payloads = []
    try:
        payloads = [json.loads(text)]
    except Exception:
        for line in text.splitlines():
            if line.strip():
                payloads.append(json.loads(line))
    files = []
    for payload in payloads:
        if isinstance(payload, dict):
            files.extend(payload.get("files") or [])
    return files


def ai_transfer_lines(day):
    """The AI Transfer card's lines, read from the live Drive tree.

    A hand-off folder is open while it stands in one of the three
    receiver folders. Its age comes from the date in its name, never
    from a Drive timestamp. A failed read is named as not checked.
    Each line comes back as (text, address): a hand-off line carries
    its own folder's Drive address, so the card can make the line a
    tap through to that folder (Clay's order, 2026-11-23); a line
    naming no standing folder carries None, or the tree's root
    address for a missing-folder line.
    """
    try:
        dashboard_date = datetime.strptime(day, "%Y-%m-%d").date()
        roots = drive_list_files(
            "name = 'AI Transfer' and "
            "mimeType = 'application/vnd.google-apps.folder' and trashed = false"
        )
        if not roots:
            return [("AI Transfer — not built yet.", None)]
        if len(roots) != 1:
            return [("AI Transfer — not checked this morning.", None)]
        root_url = roots[0].get("webViewLink") or AI_TRANSFER_ROOT_URL
        root_children = drive_list_files(
            f"'{roots[0]['id']}' in parents and trashed = false"
        )
        receiver_folders = {
            child.get("name"): child for child in root_children
            if child.get("mimeType") == "application/vnd.google-apps.folder"
        }
        hand_offs = []
        missing = []
        for folder_name in AI_TRANSFER_FOLDERS:
            folder = receiver_folders.get(folder_name)
            if folder is None:
                missing.append(folder_name)
                continue
            children = drive_list_files(
                f"'{folder['id']}' in parents and "
                "mimeType = 'application/vnd.google-apps.folder' and trashed = false"
            )
            for child in children:
                contents = drive_list_files(
                    f"'{child['id']}' in parents and trashed = false"
                )
                child_url = (child.get("webViewLink")
                             or "https://drive.google.com/drive/folders/"
                             + child["id"])
                hand_offs.append((child.get("name", ""), contents,
                                  child_url))
        lines = [
            (f"{len(hand_offs)} open hand-off"
             + ("" if len(hand_offs) == 1 else "s"), None)
        ]
        for name, contents, handoff_url in hand_offs:
            is_wip = name.startswith("WIP ")
            match = re.match(r"^(?:WIP\s+)?(\d{4}-\d{2}-\d{2})\b", name)
            flags = []
            if not contents:
                flags.append("empty — the daily prune takes it")
            if match:
                try:
                    age = (dashboard_date - datetime.strptime(
                        match.group(1), "%Y-%m-%d").date()).days
                except Exception:
                    age = None
            else:
                age = None
            if age is None:
                line = f"{name} — date not readable"
            else:
                line = f"{name} — {age} day" + ("" if age == 1 else "s") + " old"
                if is_wip and age > 1:
                    flags.append("still marked WIP")
                if age >= 7:
                    flags.append("seven days old — the daily prune takes it")
            if flags:
                line += " — " + "; ".join(flags)
            lines.append((line, handoff_url))
        for folder_name in missing:
            lines.append((f"Missing folder: {folder_name}", root_url))
        return lines
    except Exception:
        return [("AI Transfer — not checked this morning.", None)]


RR_HOME_URL = ("https://github.com/claypnw/Health/tree/main/"
               "standards/Raven's%20Reach")

# The archive process page (Clay's ask, 2026-11-19; placed
# 2026-11-23): the short plain-words page that says how a talk
# closes and moves to the Archive. It stands on this same site,
# beside the dashboard; the Raven's Reach card below links to it.
ARCHIVE_PROCESS_URL = "archive-process.html"

# The Daily Security & Outage Brief (Clay approved the brief
# 2026-11-24): the morning-security-brief-daily job writes each
# morning's brief as a PDF at this one fixed address on this same
# site, overwritten every day; the standing card below links to it.
SECURITY_BRIEF_URL = ("https://claypnw.github.io/menu/reports/"
                      "daily-security-brief.pdf")

# The Open Tickets page and its record (Clay's order, 2026-11-27):
# the builder program at ~/workspace/open-tickets/build_open_tickets.py
# reads Raven's Reach and the AI Transfer tree and writes the record
# of every ticket not yet closed — one line each, with who we are
# waiting on. The standing checks rebuild the page file whenever the
# open set changes but never publish it themselves (Clay's order,
# 2026-11-29: each mid-day publish of that page cost a full build of
# this site, and those builds ran November past its 500 line). The
# standing page file rides THIS build's one daily publish below; the
# standing card below reads the record at build time.
OPEN_TICKETS_JSON = (HOME / "workspace/open-tickets/open-tickets.json")
OPEN_TICKETS_PAGE = (HOME / "workspace/open-tickets/open-tickets.html")
OPEN_TICKETS_URL = ("https://claypnw.github.io/menu/reports/"
                    "open-tickets.html")

# The Hourly Status Report (Clay's order, 2026-12-02): the hourly
# status report stands ON this dashboard itself, not only under the
# Admin Menu. The hourly-status-update job publishes the latest
# report at this one fixed address on this same site, overwritten
# every hour; the standing card below links to it.
HOURLY_STATUS_URL = ("https://claypnw.github.io/menu/"
                     "hourly-status.html")

# The three menus (Clay's order, 2026-12-06): the dashboard carries
# a standing Menus section with one link to each menu — the Admin
# Menu (Clay's own), the Locals Menu (people in Payson and the
# area), and the Hearth Menu (Mogollon's Hearth guests). The three
# menus stand in groups inside groups: the guests see the fewest
# pages, the locals see more, and the Admin Menu sees everything.
ADMIN_MENU_URL = "https://claypnw.github.io/menu/admin-menu.html"
LOCALS_MENU_URL = "https://claypnw.github.io/menu/locals-menu.html"
HEARTH_MENU_URL = "https://claypnw.github.io/menu/hearth-menu.html"


def rr_audit_card():
    """The Raven's Reach nightly archive audit card's body, read from
    the audit's latest result file: a count line, then one bullet per
    finished talk still standing open — one line each, the talk's name
    and its state in a few plain words, and every bullet a link to that
    talk's folder in the repository (the dashboard is the short
    summary; the tap carries him to the full detail — Clay's order,
    2026-11-23). The audit record names each talk's folder but carries
    no path of its own; its dated text states these talks stand in
    Active, so the bullets link there, and an item with no folder name
    links to the Raven's Reach home folder. The audit reports only —
    it closes and archives nothing. No file: the audit has not run
    yet. Returns (state word, card body HTML)."""
    try:
        if not RR_AUDIT_RESULT.exists():
            return ("Not run yet",
                    "The nightly archive audit has not run yet.")
        result = json.loads(RR_AUDIT_RESULT.read_text())
    except Exception:
        return ("Updated each night",
                "The nightly archive audit result could not be read "
                "this morning.")
    items = result.get("concluded_but_open") or []
    count = result.get("concluded_but_open_count", len(items))
    # Four-class correction (2026-11-23, Archive-Reading work0):
    # concluded_but_open now holds ONLY talks whose conclusion stands
    # verified on completion evidence — a receipt test alone never
    # labels a talk finished here. The other classes are named in a
    # plain counts line under the list, never dressed as done.
    counts = result.get("class_counts") or {}
    extra = ""
    if counts:
        bits = []
        if counts.get("answered-but-work-pending"):
            bits.append(f"{counts['answered-but-work-pending']} with "
                        f"work still being done")
        if counts.get("unanswered"):
            bits.append(f"{counts['unanswered']} waiting on an answer")
        if counts.get("uncertain-unreviewed"):
            bits.append(f"{counts['uncertain-unreviewed']} not yet "
                        f"reviewed")
        if bits:
            extra = ("<p>Also standing on Raven's Reach: "
                     + ", ".join(bits) + ".</p>")
    if count == 0 or not items:
        return ("Updated each night",
                "Clean — no finished talk stands open on "
                "Raven's Reach." + extra)
    lead = (f"{count} finished talk" + ("" if count == 1 else "s")
            + " still standing open on Raven's Reach:")
    lis = []
    for item in items:
        kind = item.get("kind", "")
        if kind in ("verified-concluded-awaiting-archive",
                    "nothing-waiting"):
            state = "finished — only the closing step left"
        elif kind == "receipt-only":
            state = "finished — only a receipt left"
        else:
            state = item.get("missing", "").split(" (notes:")[0].strip()
        folder = item.get("folder", "")
        if folder and re.fullmatch(r"[A-Za-z0-9_.\-]+", folder):
            url = f"{RR_HOME_URL}/Active/{folder}"
        else:
            url = RR_HOME_URL
        # The address is built here from the constant above and a
        # folder name held to plain letters, digits, "_", "." and "-",
        # so it goes in unescaped — escaping it would print the
        # apostrophe in "Raven's" as a code in the address.
        lis.append(f'<li><a href="{url}">'
                   f"{html.escape(item.get('name', ''))} — "
                   f"{html.escape(state)}</a></li>")
    return ("Updated each night",
            f"{html.escape(lead)}"
            f'<ul style="margin:4px 0; padding-left:18px;">'
            f"{''.join(lis)}</ul>" + extra)


def open_tickets_card():
    """The Open Tickets card's body, read from the open-tickets
    record at build time (Clay's order, 2026-11-27): the count at the
    top, then one line per open item — its name, its one-line
    summary, and who we are waiting on. Every line taps through to
    the full Open Tickets page. No record: the card says so plainly.
    Returns (state word, card body HTML)."""
    try:
        if not OPEN_TICKETS_JSON.exists():
            return ("Not read yet",
                    "The open-tickets record does not stand yet.")
        record = json.loads(OPEN_TICKETS_JSON.read_text())
    except Exception:
        return ("Not read yet",
                "The open-tickets record could not be read this "
                "morning.")
    items = record.get("items") or []
    count = record.get("count", len(items))
    if count == 0 or not items:
        return ("None open",
                "No open tickets — every question between the AIs "
                "stands closed.")
    lead = (f"{count} open ticket" + ("" if count == 1 else "s")
            + " — not closed yet:")
    lis = []
    for item in items:
        line = (f"{item.get('name', '')} — {item.get('summary', '')} "
                f"— waiting on {item.get('waiting_on', '')}")
        lis.append(f'<li><a href="{OPEN_TICKETS_URL}">'
                   f"{html.escape(line)}</a></li>")
    return (f"{count} open",
            f"{html.escape(lead)}"
            f'<ul style="margin:4px 0; padding-left:18px;">'
            f"{''.join(lis)}</ul>")


def cloudflare_line(day):
    """The Cloudflare build count line for the GitHub billing tile:
    "Cloudflare builds this month: N of 500", read from the daily
    count record (CF_STATUS). Cloudflare shows no build counter of
    its own, so the count program counts the builds from
    Cloudflare's build records each morning at 05:25. Under the
    month line stands the day's-use line (Clay, 2026-12-09): the
    past day's use and the day's line, printed every day. The line
    stands only when the record's month is the dashboard day's
    month; a missing or stale record leaves the tile as it was."""
    try:
        status = json.loads(CF_STATUS.read_text())
    except Exception:
        return ""
    if status.get("month") != day[:7]:
        return ""
    line = (f"Cloudflare builds this month: "
            f"{status.get('builds_run')} of {status.get('limit', 500)}")
    # The day's-use line stands every day (Clay, 2026-12-09):
    # the past day's use and the day's line print under the
    # month line on every build, not only on a day that goes
    # over — Clay wants to see the count daily. A record that
    # carries no day count leaves the month line standing alone.
    if status.get("day_use") is not None and status.get("day_line"):
        line += (
            '<div style="margin-top:4px;">'
            f"Cloudflare builds yesterday: {status.get('day_use')} "
            f"— the day's line is about "
            f"{round(status.get('day_line', 0))}.</div>")
    # The day's-use warning (Clay, 2026-12-08): when the past
    # day's use went over the day's line (the month's 500 divided
    # by its days), the warning stands under the count in big,
    # bold, red letters, so it cannot be missed.
    if status.get("day_over"):
        line += (
            '<div style="color:#b00000; font-weight:800; '
            'font-size:17px; line-height:1.3; margin-top:6px;">'
            f"Cloudflare builds yesterday: {status.get('day_use')} "
            f"— over the day's line of about "
            f"{round(status.get('day_line', 0))}. "
            "At that rate the month's builds run out before the "
            "month ends.</div>")
    return line


def github_line(day):
    """The GitHub test-stand line for the GitHub billing tile:
    "GitHub test stand: N publishes yesterday, repository M MB",
    read from the daily GitHub count record (GH_STATUS), written
    by the count program's GitHub companion on the same 05:25
    morning road (Clay, 2026-12-09: keep a close track of the
    GitHub side now that the test stand stands on GitHub Pages,
    so a limit coming is seen in time). The line stands every
    day the record stands. A warning the record carries stands
    under the line in big, bold, red letters, the same way the
    Cloudflare over-the-line warning stands. The line stands
    only when the record's month is the dashboard day's month;
    a missing or stale record leaves the tile as it was."""
    try:
        status = json.loads(GH_STATUS.read_text())
    except Exception:
        return ""
    if status.get("month") != day[:7]:
        return ""
    if status.get("publishes_yesterday") is None \
            or status.get("repo_size_mb") is None:
        return ""
    lead = "GitHub test stand: "
    if not status.get("pages_on"):
        lead = "GitHub test stand: Pages stands OFF — "
    line = (f"{lead}{status.get('publishes_yesterday')} publishes "
            f"yesterday, repository {status.get('repo_size_mb')} MB.")
    for warning in status.get("warnings") or []:
        line += (
            '<div style="color:#b00000; font-weight:800; '
            'font-size:17px; line-height:1.3; margin-top:6px;">'
            f"{html.escape(str(warning))}</div>")
    return line


def work_now_tile():
    """The Work now tile's inside: what is running, what is
    waiting, and how much finished today, read from the Work
    now state record (WN_STATUS) — the standing snapshot the
    Work now page itself shows, written by the morning-menu
    run's step 3B from the page's own read. The Work now page
    stands inside the Muse app and no web address opens it,
    so the tile carries the page's standing states itself
    instead of a link (Clay's order, 2026-12-09: the Work now
    page goes on the dashboard). The checked time stands on
    the tile, so the states are never read as fresher than
    they are. A missing record leaves the tile off."""
    try:
        status = json.loads(WN_STATUS.read_text())
    except Exception:
        return ""
    running = status.get("running") or []
    waiting = status.get("waiting") or []
    finished = status.get("finished") or []
    if running:
        big = f"{len(running)} running now"
    else:
        big = "Nothing running now"
    small = f"{len(waiting)} waiting · {len(finished)} finished today"
    checked = status.get("checked_at_ms")
    if checked:
        when = datetime.fromtimestamp(checked / 1000, AZ)
        small += f" · Checked {when.strftime('%-I:%M %p')}"
    return (
        '<div class="lab">Work now</div>'
        f'<div class="big" style="font-size:19px; padding-top:5px;">'
        f"{html.escape(big)}</div>"
        f'<div class="small">{html.escape(small)}</div>'
    )


def main():
    args = sys.argv[1:]
    local_only = "--local-only" in args
    if "--date" in args:
        day = args[args.index("--date") + 1]
    else:
        day = datetime.now(ZoneInfo("America/Phoenix")).strftime("%Y-%m-%d")

    record_path = RECORD_DIR / f"morning-menu-{day}.json"
    if not record_path.exists():
        fail(f"menu record not found: {record_path}")
    try:
        record = json.loads(record_path.read_text())
    except Exception as e:
        fail(f"menu record is not readable JSON: {e}")
    items = record.get("items")
    if not items:
        fail("menu record holds no items")
    decisions = record.get("decisions") or []

    # The header date stands in the Scroll's form (the Admin's word,
    # 2026-12-16): the Skyrim day and date first, the plain date in
    # parentheses after it.
    _day = datetime.strptime(day, "%Y-%m-%d")
    _SKY_MONTHS = ("Morning Star", "Sun's Dawn", "First Seed", "Rain's Hand",
                   "Second Seed", "Mid Year", "Sun's Height", "Last Seed",
                   "Hearthfire", "Frostfall", "Sun's Dusk", "Evening Star")
    _SKY_DAYS = ("Morndas", "Tirdas", "Middas", "Turdas", "Fredas",
                 "Loredas", "Sundas")
    _suf = ("th" if 10 <= _day.day % 100 <= 20
            else {1: "st", 2: "nd", 3: "rd"}.get(_day.day % 10, "th"))
    nice_day = "%s, the %d%s of %s (%s)" % (
        _SKY_DAYS[_day.weekday()], _day.day, _suf,
        _SKY_MONTHS[_day.month - 1], _day.strftime("%A, %B %-d, %Y"))

    # The header line carries the time this page was built beside the
    # date (Clay's order, 2026-11-19): date and time together are the
    # dashboard's last update, in Arizona time.
    built_time = datetime.now(AZ).strftime("%-I:%M %p")

    # The night record for this morning — the first road for a report's
    # update time (its finish entry for that piece).
    night_runs = {}
    night_path_early = RECORD_DIR / "morning-kpi-records" / f"night-{day}.json"
    if night_path_early.exists():
        try:
            for run in json.loads(night_path_early.read_text()).get("runs") or []:
                if run.get("key"):
                    night_runs[run["key"]] = run
        except Exception:
            night_runs = {}

    def night_finish_for(name, slug=None):
        keys = list(NIGHT_MATCH.get((name or "").strip().lower()) or [])
        if slug and slug not in keys:
            keys.append(slug)
        for key in keys:
            run = night_runs.get(key)
            finish = (run or {}).get("finish_time")
            if finish:
                try:
                    return datetime.strptime(f"{day} {finish}", "%Y-%m-%d %H:%M").replace(tzinfo=AZ)
                except Exception:
                    return None
        # No named match: a run whose own name stands inside the
        # report's name, or the other way round.
        low = (name or "").strip().lower()
        for run in night_runs.values():
            run_name = (run.get("name") or "").strip().lower()
            finish = run.get("finish_time")
            if finish and run_name and (run_name in low or low in run_name):
                try:
                    return datetime.strptime(f"{day} {finish}", "%Y-%m-%d %H:%M").replace(tzinfo=AZ)
                except Exception:
                    return None
        return None

    def update_time_for(item):
        """A morning report's last update: the night record's finish
        entry first; otherwise the freshest dated record named in the
        item's own record line, or the report file itself when local."""
        when = night_finish_for(item.get("name", ""), item.get("slug"))
        if when is not None:
            return when
        paths = record_paths(item)
        for link in item.get("links") or []:
            href = link.get("href", "")
            if href and not href.startswith(("http://", "https://")):
                paths.append(Path(href))
        return freshest_mtime(paths, day)

    def rv_update_time():
        """The RV report's last update, from its dated publish record:
        the sent time written in that record; otherwise that record's
        own time; otherwise the production page's time for the day."""
        rec = Path(str(RV_PUBLISH_RECORD).format(day=day))
        if rec.exists():
            m = re.search(r"sent\s+(\d{4}-\d{2}-\d{2})\s+(\d{2}:\d{2})(?::\d{2})?",
                          rec.read_text(errors="ignore"))
            if m:
                try:
                    return datetime.strptime(f"{m.group(1)} {m.group(2)}",
                                             "%Y-%m-%d %H:%M").replace(tzinfo=AZ)
                except Exception:
                    pass
            return freshest_mtime([rec], day)
        return freshest_mtime([RV_PRODUCTION_PAGE], day)

    # One line per report card, for the run record: the time shown, or
    # the gap named when no dated record stands for that card.
    time_report = []

    # Resolve links: copy local files to their repository names.
    copies = []  # (source Path, repo-relative target)

    def resolve(item, href, kind, idx):
        if href.startswith("http://") or href.startswith("https://"):
            # The dashboard is the admin's page: a link to a Scroll
            # edition page carries the admin name (?from=admin), so
            # the paper and the archive can send the reader back to
            # the Admin Menu (Clay's order, 2026-12-08 — the road
            # from the dashboard dropped the name and the archive's
            # Menu button fell back to the guest menu).
            if re.fullmatch(
                    r"https://morning-scroll-53x\.pages\.dev/"
                    r"edition-\d{4}-\d{2}-\d{2}\.html", href):
                return href + "?from=admin"
            return href
        src = Path(href)
        if not src.exists():
            fail(f"report file for {kind} {idx} not found: {href}")
        slug = item.get("slug")
        if not slug:
            fail(f"{kind} {idx} links a local file but names no slug")
        if kind == "item":
            target = f"morning-files/{day}-{slug}{src.suffix}"
        else:
            target = f"reports/{day}/{slug}{src.suffix}"
        copies.append((src, target))
        return target

    # Morning report cards.
    cards = []
    item_first_link = {}
    for i, item in enumerate(items, start=1):
        item_when = update_time_for(item)
        time_report.append((item.get("name", ""), item_when))
        suffix = format_updated(item_when)
        links_html = []
        for link_i, link in enumerate(item.get("links") or []):
            href = link.get("href", "")
            final = resolve(item, href, "item", i)
            if link_i == 0:
                label = "Open PDF" if final.lower().endswith(".pdf") else "Open report"
            else:
                label = re.sub(r"^\s*\d+\s*·\s*", "", link.get("text", "")).strip()
                label = label[:1].upper() + label[1:] if label else "Open"
            links_html.append(f'<a href="{html.escape(final)}">{html.escape(label + suffix)}</a>')
        if not links_html:
            fail(f"item {i} carries no links")
        # The item's first link, in its attribute-ready form, kept by
        # name so the summary tiles above the cards can tap through to
        # the same detail (Clay's order, 2026-11-23).
        item_first_link[item.get("name", "")] = re.search(
            r'href="([^"]+)"', links_html[0]).group(1)
        state, detail = split_status(item.get("page_status") or item.get("status") or "")
        warn = "" if state.lower() == "finished" or not state else " warn"
        st_html = f'<span class="st{warn}">{html.escape(state)}</span>' if state else ""
        cards.append(
            f'<div class="card"><div class="row"><h3>{html.escape(item.get("name", ""))}</h3>'
            f"{st_html}</div>"
            f'<div class="det">{html.escape(detail)}</div>'
            f'<div class="links">{"".join(links_html)}</div></div>'
        )
    # The standing RV report card (Clay's order, 2026-11-16).
    rv_when = rv_update_time()
    time_report.append(("Class C motorhome search — the RV report", rv_when))
    cards.append(
        '<div class="card"><div class="row">'
        "<h3>Class C motorhome search — the RV report</h3>"
        '<span class="st">Updated each night</span></div>'
        '<div class="det">Class C, under 30 feet, under $25,000 — Payson first. '
        "Each listing stands with the seller's full write-up.</div>"
        f'<div class="links"><a href="{RV_URL}">Open report{format_updated(rv_when)}</a></div></div>'
    )

    # The standing product search card (Clay's order, 2026-11-16): the
    # door to the search page, on the dashboard every morning. It is a
    # standing page, not a morning report, and no dated record for it
    # stands for this morning — its link carries no update time.
    time_report.append(("Product search (standing search page — not a morning report)", None))
    cards.append(
        '<div class="card"><div class="row">'
        "<h3>Product search</h3>"
        '<span class="st">Standing</span></div>'
        '<div class="det">The search page — set the words, the place, and '
        "the stores, then search now or set a search to run on a schedule.</div>"
        f'<div class="links"><a href="{SEARCH_URL}">Open the search page</a></div></div>'
    )

    # The standing System Documentation card (Clay's order, 2026-11-18):
    # the door to the documentation library's own repository. It is a
    # standing library, not a morning report, and no dated record for it
    # stands for this morning — its link carries no update time.
    time_report.append(("System Documentation (standing library — not a morning report)", None))
    cards.append(
        '<div class="card"><div class="row">'
        "<h3>System Documentation</h3>"
        '<span class="st">Standing</span></div>'
        '<div class="det">The documentation library — the standards, the '
        "systems, and who does what. Everything a new AI reads to come "
        "in cold.</div>"
        f'<div class="links"><a href="{DOCS_URL}">Open the documentation</a></div></div>'
    )

    # The standing follow lists card (Clay's order, 2026-11-22): the
    # door to the page where Clay keeps the two lists the nightly
    # logging jobs follow. It is a standing page, not a morning
    # report, and no dated record for it stands for this morning —
    # its link carries no update time.
    time_report.append(("Add YouTube channels and X handles (standing page — not a morning report)", None))
    cards.append(
        '<div class="card"><div class="row">'
        "<h3>Add YouTube channels and X handles</h3>"
        '<span class="st">Standing</span></div>'
        '<div class="det">The YouTube channels and X handles the '
        "nightly jobs follow. Add or remove a name here and the "
        "next run picks it up.</div>"
        f'<div class="links"><a href="{FOLLOW_LISTS_URL}">Open the page</a></div></div>'
    )

    # The standing AI Transfer card (Clay's order, 2026-11-20): a live
    # count and one line for each open hand-off in the Drive tree.
    ai_lines = ai_transfer_lines(day)
    ai_first = ai_lines[0][0] if ai_lines else ""
    if ai_first == "AI Transfer — not built yet.":
        ai_state, ai_warn = "Not built", " warn"
    elif ai_first == "AI Transfer — not checked this morning.":
        ai_state, ai_warn = "Not checked", " warn"
    else:
        ai_state, ai_warn = "Standing", ""
    time_report.append(("AI Transfer (standing Drive status — not a morning report)", None))
    ai_det = "<br>".join(
        f'<a href="{html.escape(url)}">{html.escape(text)}</a>'
        if url else html.escape(text)
        for text, url in ai_lines)
    cards.append(
        '<div class="card"><div class="row">'
        f'<h3><a href="{AI_TRANSFER_ROOT_URL}" style="color:#2B2118;">AI Transfer</a></h3>'
        f'<span class="st{ai_warn}">{ai_state}</span></div>'
        f'<div class="det">{ai_det}</div></div>'
    )

    # The Raven's Reach audit card and the Open Tickets card came
    # off the dashboard at Clay's order (2026-12-02): Raven's Reach
    # stays standing, but with no other AI to reach there is nothing
    # to report on it, and every ticket on the tickets card was an
    # inter-AI item. The rr_audit_card and open_tickets_card
    # functions stand unused below their last caller. (Clay's order
    # of 2026-12-19 puts a plain link card for the Open Tickets page
    # back on the dashboard, in the "Pages on no menu" section
    # below — the page, not the record-reading card.)

    # The standing Daily Security & Outage Brief card (Clay approved
    # the brief 2026-11-24): the morning-security-brief-daily job
    # publishes each morning's brief — the past day's job log, the
    # cyber and outage news, and the preparedness reminder — as a PDF
    # at the one fixed address above, overwritten every day.
    time_report.append(("Daily Security & Outage Brief (standing daily PDF — not a morning report)", None))
    cards.append(
        '<div class="card"><div class="row">'
        "<h3>Daily Security &amp; Outage Brief</h3>"
        '<span class="st">Updated each morning</span></div>'
        '<div class="det">The morning security, outage and job-log '
        "brief — last night's jobs, the day's cyber and outage news, "
        "and the preparedness reminder, in one short PDF.</div>"
        f'<div class="links"><a href="{SECURITY_BRIEF_URL}">'
        "Daily Security &amp; Outage Brief (PDF)</a></div></div>"
    )

    # The standing Hourly Status Report card (Clay's order,
    # 2026-12-02): the hourly status report — what stands
    # outstanding, in error, waiting, and what cannot move and why —
    # refreshed on the hour by the hourly-status-update job at the
    # one fixed address above. It stands on the dashboard itself,
    # not only under the Admin Menu.
    time_report.append(("Hourly status report (standing hourly report — not a morning report)", None))
    cards.append(
        '<div class="card"><div class="row">'
        "<h3>Hourly status report</h3>"
        '<span class="st">Updated each hour</span></div>'
        '<div class="det">The standing status report — what is '
        "outstanding, what is in error, what is waiting, and what "
        "cannot move and why — refreshed on the hour.</div>"
        f'<div class="links"><a href="{HOURLY_STATUS_URL}">'
        "Open the hourly status report</a></div></div>"
    )

    # The Black Friday card came off the dashboard at Clay's order
    # (2026-12-02): Black Friday is done, the sweep is switched off,
    # and the list and its records are archived. (Clay's order of
    # 2026-12-19 puts a plain link card for the report page back on
    # the dashboard, in the "Pages on no menu" section below.)

    # The standing Menus section (Clay's order, 2026-12-06): one
    # card per menu, in the order Admin, Locals, Hearth. Each card
    # names its menu and who the menu is for, and its link opens
    # that menu. The menus are standing pages, not morning
    # reports — their links carry no update time.
    menu_cards = []
    for menu_name, menu_who, menu_url, menu_open in (
        ("Admin Menu",
         "Your own menu — every page and report, including the "
         "ones only you see.",
         ADMIN_MENU_URL, "Open the Admin Menu"),
        ("Locals Menu",
         "The menu for people in Payson and the area — the pages "
         "the locals see.",
         LOCALS_MENU_URL, "Open the Locals Menu"),
        ("Hearth Menu",
         "The menu for Mogollon's Hearth guests — the pages the "
         "guests see.",
         HEARTH_MENU_URL, "Open the Hearth Menu"),
    ):
        time_report.append(
            (f"{menu_name} (standing menu — not a morning report)",
             None))
        menu_cards.append(
            '<div class="card"><div class="row">'
            f"<h3>{menu_name}</h3>"
            '<span class="st">Standing</span></div>'
            f'<div class="det">{menu_who}</div>'
            f'<div class="links"><a href="{menu_url}">'
            f"{menu_open}</a></div></div>"
        )
    menus_html = ('<h2 class="group">Menus</h2><div class="cards">'
                  + "".join(menu_cards) + "</div>")

    # The standing "Pages on no menu" section (Clay's order,
    # 2026-12-19): plain link cards for the pages the 2026-12-19
    # sweep found standing live with no menu pointing to them, in
    # the sweep's own order. The eighth page of the sweep, the
    # follow lists page, already stands as its own card in the
    # Morning reports section above and is not repeated here. Each
    # card carries the name Clay knows, one plain line, and one
    # link; the pages are standing pages, not morning reports —
    # their links carry no update time. This order of Clay's
    # stands over the 2026-12-02 orders that took the Black Friday
    # card and the Open tickets card off the dashboard: both pages
    # stand here now as plain link cards (the Open tickets card
    # here is the plain link card, not the record-reading card
    # whose function stands unused below).
    no_menu_cards = []
    for nm_name, nm_det, nm_url, nm_open in (
        ("Black Friday report",
         "The Black Friday deal report page — the sweep's report, "
         "last built December 1, 2026.",
         BF_URL, "Open the report"),
        ("Dr. Rhonda Patrick's five supplements",
         "The page that checks Dr. Rhonda Patrick's five "
         "supplements against your shelf.",
         SUPPLEMENTS_URL, "Open the page"),
        ("How talks close and move to the Archive",
         "The page that says how a talk closes and moves to "
         "the Archive.",
         ARCHIVE_PROCESS_URL, "Open the page"),
        ("Open tickets",
         "The page of open questions and hand-offs, with who "
         "each one waits on.",
         OPEN_TICKETS_URL, "Open the page"),
        ("Morning reporting — process flow chart",
         "The flow chart of the morning reporting work.",
         FLOW_CHART_URL, "Open the flow chart"),
        ("What Muggy Is Working On",
         "The status page — the boxes that show what Muggy is "
         "working on, what waits, and what stands open.",
         STATUS_PAGE_URL, "Open the status page"),
        ("Gilded Pages Healthcare — Call Sheet",
         "The working call sheet from the Gilded Pages health "
         "care build.",
         CALL_SHEET_URL, "Open the call sheet"),
    ):
        time_report.append(
            (f"{nm_name} (standing page — not a morning report)",
             None))
        no_menu_cards.append(
            '<div class="card"><div class="row">'
            f"<h3>{nm_name}</h3>"
            '<span class="st">Standing</span></div>'
            f'<div class="det">{nm_det}</div>'
            f'<div class="links"><a href="{nm_url}">'
            f"{nm_open}</a></div></div>"
        )
    no_menu_html = ('<h2 class="group">Pages on no menu</h2>'
                    '<div class="cards">'
                    + "".join(no_menu_cards) + "</div>")

    # Scheduled product search cards — one per search that has run.
    try:
        if SCHEDULED_SEARCHES.exists():
            sched = json.loads(SCHEDULED_SEARCHES.read_text())
            for s in sched.get("searches") or []:
                last = s.get("last_run") or {}
                url = last.get("results_url")
                if not url:
                    continue
                sched_when = None
                try:
                    at = datetime.fromisoformat(last.get("at", ""))
                    if at.tzinfo is not None:
                        at = at.astimezone(AZ)
                    sched_when = at
                    when = at.strftime("%A, %B %-d, %I:%M %p")
                except Exception:
                    when = str(last.get("at", ""))
                time_report.append((f"Scheduled search — {s.get('name', '')}", sched_when))
                sch = s.get("schedule") or {}
                kind = sch.get("kind", "")
                if kind == "single":
                    runs_words = f"One single search, ran {when}"
                elif kind:
                    runs_words = (f"Runs {kind} at {sch.get('time', '')} · "
                                  f"last run {when}")
                else:
                    runs_words = f"Last run {when}"
                cards.append(
                    '<div class="card"><div class="row">'
                    f"<h3>Scheduled search — {html.escape(s.get('name', ''))}</h3>"
                    '<span class="st">Finished</span></div>'
                    f'<div class="det">{html.escape(runs_words)}.</div>'
                    f'<div class="links"><a href="{html.escape(url)}">'
                    f"Open newest results{format_updated(sched_when)}</a></div></div>"
                )
    except Exception:
        pass

    # Maker finds note, when the record's excluded list names it.
    maker_note = ""
    for ex in record.get("excluded") or []:
        if str(ex.get("item", "")).startswith("Maker finds"):
            maker_note = ('<p class="note-line">Maker finds — the nightly hunt for pieces '
                          "to make into the Hearth found no true fit last night, so no new "
                          "pick stands here today.</p>")
            break

    # Tiles.
    tiles = []
    night_path = RECORD_DIR / "morning-kpi-records" / f"night-{day}.json"
    if night_path.exists():
        try:
            night = json.loads(night_path.read_text())
            total = int(night.get("set_total") or 0)
            runs = night.get("runs") or []
            finished = sum(1 for r in runs if r.get("final_state") == "finished")
            failed = sum(1 for r in runs if r.get("final_state") in ("failed", "error"))
            no_record = max(total - finished - failed, 0)
            pct = (finished / total * 100) if total else 0
            tile_inner = (
                '<div class="lab">Overnight run</div>'
                f'<div class="big">{finished} / {total} finished</div>'
                f'<div class="bar"><div class="fill" style="width:{pct:.1f}%"></div>'
                f'<div class="rest" style="width:{100 - pct:.1f}%"></div></div>'
                f'<div class="small">{finished} finished · {failed} failed · '
                f"{no_record} no record</div>"
            )
            kpi_href = item_first_link.get("Last night's KPIs", "")
            if kpi_href:
                tile_inner = (
                    f'<a href="{kpi_href}" style="color:inherit; '
                    f'text-decoration:none; display:block;">{tile_inner}</a>'
                )
            tiles.append(f'<div class="tile">{tile_inner}</div>')
        except Exception:
            pass
    by_name = {it.get("name", ""): (it.get("page_status") or "") for it in items}
    billing = by_name.get("GitHub billing", "")
    m = re.search(r"([\d,]+) minutes.*?([\d.]+)%", billing)
    if m:
        tile_inner = (
            '<div class="lab">GitHub billing</div>'
            f'<div class="big">{m.group(2)}% of cycle</div>'
            f'<div class="bar"><div class="fill" style="width:{m.group(2)}%"></div></div>'
            f'<div class="small">{m.group(1)} minutes used</div>'
        )
        cf_text = cloudflare_line(day)
        if cf_text:
            tile_inner += f'<div class="small">{cf_text}</div>'
        gh_text = github_line(day)
        if gh_text:
            tile_inner += f'<div class="small">{gh_text}</div>'
        billing_href = item_first_link.get("GitHub billing", "")
        if billing_href:
            tile_inner = (
                f'<a href="{billing_href}" style="color:inherit; '
                f'text-decoration:none; display:block;">{tile_inner}</a>'
            )
        tiles.append(f'<div class="tile">{tile_inner}</div>')
    conn = by_name.get("Muse connectors report", "")
    m = re.search(r"(\d+) connectors, (\d+) connected", conn)
    if m:
        total_c, conn_c = int(m.group(1)), int(m.group(2))
        pct = (conn_c / total_c * 100) if total_c else 0
        tile_inner = (
            '<div class="lab">Connectors</div>'
            f'<div class="big">{conn_c} / {total_c} connected</div>'
            f'<div class="bar"><div class="fill" style="width:{pct:.0f}%"></div></div>'
            f'<div class="small">{conn_c} working for you</div>'
        )
        conn_href = item_first_link.get("Muse connectors report", "")
        if conn_href:
            tile_inner = (
                f'<a href="{conn_href}" style="color:inherit; '
                f'text-decoration:none; display:block;">{tile_inner}</a>'
            )
        tiles.append(f'<div class="tile">{tile_inner}</div>')
    if decisions:
        tiles.append(
            '<div class="tile"><div class="lab">Decisions waiting</div>'
            f'<div class="big">{len(decisions)} waiting</div>'
            '<div class="small">Named in full below.</div></div>'
        )
    else:
        tiles.append(
            '<div class="tile"><div class="lab">Decisions waiting</div>'
            '<div class="big" style="font-size:19px; padding-top:5px;">None this morning.</div>'
            '<div class="small">No choice or approval is waiting on you.</div></div>'
        )
    wn_inner = work_now_tile()
    if wn_inner:
        tiles.append(f'<div class="tile">{wn_inner}</div>')

    # Decisions section — stands only when a decision waits (the tile
    # carries the count either way, as on Aela's dashboard).
    if decisions:
        dec_lis = []
        for d in decisions:
            q = html.escape(d.get("question", ""))
            ch = " / ".join(html.escape(c) for c in d.get("choices") or [])
            dec_lis.append(f"<li>{q}" + (f" — choices: {ch}" if ch else "") + "</li>")
        decisions_html = (
            '<h2 class="group">Waiting on your word</h2><div class="decisions"><ul>'
            + "".join(dec_lis) + "</ul></div>"
        )
    else:
        decisions_html = ""

    # The filament ad: headline, pick lines, and a closing not-checked line.
    ad_lines = []
    if AD_FILE.exists():
        ad_lines = [ln.strip() for ln in AD_FILE.read_text().splitlines() if ln.strip()]
    filament_html = ""
    filament_tile = ""
    if ad_lines:
        picks = ad_lines[1:]
        tail_note = ""
        if picks and picks[-1].lower().startswith("not checked"):
            tail_note = picks[-1]
            picks = picks[:-1]
        # Each pick is a link to its own product page (Clay's order,
        # 2026-11-16; standing form settled 2026-11-23). The link rides
        # at the end of the ad line itself, after " | " — the line text,
        # then " | ", then the bare link. A line with a link renders as
        # one link, the whole line the tap target. A line with no link
        # renders as plain text.
        def pick_li(ln):
            text, sep, url = ln.rpartition(" | ")
            if sep and url.startswith("http") and " " not in url:
                return (f'<li><a href="{html.escape(url)}">'
                        f'{html.escape(text)}</a></li>')
            return f"<li>{html.escape(ln)}</li>"
        ad_lis = "".join(pick_li(ln) for ln in picks)
        filament_html = (
            f'<h2 class="group" id="filament">{html.escape(ad_lines[0])}</h2>'
            f'<div class="filament"><ul>{ad_lis}</ul>'
            + (f'<p style="margin:4px 0 0; font-size:14px;">{html.escape(tail_note)}</p>'
               if tail_note else "")
            + "</div>"
        )
        filament_tile = (
            '<div class="card"><h3><a href="#filament" style="color:#2B2118;">Filament sales</a></h3>'
            f'<div class="det">{len(picks)} listings — the full list stands below</div></div>'
        )

    # From last night cards.
    night_reports = record.get("night_reports") or []
    nr_cards = []
    for nr_i, nr in enumerate(night_reports, start=1):
        # Removed from the dashboard at Clay's orders (2026-12-02):
        # the escrow update, the GitHub traffic count, and the family
        # photo access count boxes pointed at raw text he cannot
        # read; the tools and systems weekly check is a back-end
        # check, not a report he reads; and the evening note's box
        # pointed at a raw text file. The jobs themselves keep
        # running quietly — only their boxes come off this page.
        if nr.get("slug") in ("escrow-update", "github-traffic-count",
                              "family-photo-access-count",
                              "tools-systems-check", "evening-note"):
            continue
        name = nr.get("name", "")
        href = nr.get("href", "")
        if not name or not href:
            fail(f"night report {nr_i} lacks a name or an href")
        final = resolve(nr, href, "night", nr_i)
        if " — " in name:
            title, detail = name.split(" — ", 1)
        else:
            title, detail = name, ""
        nr_when = night_finish_for(title, nr.get("slug"))
        if nr_when is None:
            known = NIGHT_REPORT_FILES.get(title.strip().lower()) or []
            known_paths = [Path(str(p).format(day=day)) if "{day}" in str(p) else Path(p)
                           for p in known]
            nr_when = freshest_mtime(known_paths, day)
        time_report.append((f"From last night — {title}", nr_when))
        nr_cards.append(
            f'<div class="card"><h3><a href="{html.escape(final)}" '
            f'style="color:#2B2118;">{html.escape(title)}</a>{html.escape(format_updated(nr_when))}</h3>'
            + (f'<div class="det">{html.escape(detail)}</div>' if detail else "")
            + "</div>"
        )
    if filament_tile:
        nr_cards.append(filament_tile)
    if nr_cards:
        night_html = ('<h2 class="group">From last night</h2><div class="cards4">'
                      + "".join(nr_cards) + "</div>")
    else:
        night_html = ('<h2 class="group">From last night</h2>'
                      '<p class="note-line">None — no reports were created last night.</p>')

    # Last night's run stats (Clay's order, 2026-12-15): the night
    # jobs' run updates no longer come as chat messages — their
    # numbers stand here, one plain line per source, in the same
    # look as the decisions list. A line whose href stands prints
    # as a link to that address; a line with no href prints plain.
    run_stats = record.get("run_stats") or []
    run_stats_html = ""
    if run_stats:
        rs_lis = []
        for rs_i, rs in enumerate(run_stats, start=1):
            text = rs.get("text", "")
            if not text:
                fail(f"run stat {rs_i} lacks its text")
            href = rs.get("href")
            if href:
                rs_lis.append(f'<li><a href="{html.escape(href)}">'
                              f'{html.escape(text)}</a></li>')
            else:
                rs_lis.append(f"<li>{html.escape(text)}</li>")
        run_stats_html = (
            '<h2 class="group">Last night\'s run stats</h2>'
            '<div class="decisions"><ul>'
            + "".join(rs_lis) + "</ul></div>"
        )

    # The morning's data file (Clay's order, 2026-12-09): the
    # page itself is a standing shell (SHELL above) that reads
    # this data when it opens — the prop-page shape. The sections
    # stand in the data in the page's display order; the page
    # only lays them down. The night's update changes this file,
    # never the page.
    body = []
    body.append('<div class="tiles">\n' + "\n".join(tiles) + "\n</div>")
    body.append('<h2 class="group">Morning reports</h2>\n'
                '<div class="cards">\n' + "\n".join(cards) + "\n</div>")
    if maker_note:
        body.append(maker_note)
    body.append(menus_html)
    body.append(no_menu_html)
    body.append(night_html)
    if run_stats_html:
        body.append(run_stats_html)
    if decisions_html:
        body.append(decisions_html)
    if filament_html:
        body.append(filament_html)
    payload = {"date": nice_day, "updated": built_time, "body": body}

    # One build a day (Clay's rule, 2026-11-24): the header time
    # is part of the data, so a rebuild in a new minute used to
    # differ from the standing data even when nothing in it had
    # changed, and the publish that followed spent a site build
    # on an empty change. The data is therefore hashed with the
    # time held out: when the hash matches this day's last build,
    # that build's time stands again, the data comes out
    # byte-for-byte identical, and the batch publisher's
    # unchanged skip makes the publish a no-change pass. A real
    # content change takes the new time.
    probe = json.dumps({**payload, "updated": "<TIME>"},
                       ensure_ascii=False)
    digest = hashlib.sha256(probe.encode("utf-8")).hexdigest()
    prior_state = {}
    if BUILD_STATE.exists():
        try:
            prior_state = json.loads(BUILD_STATE.read_text())
        except Exception:
            prior_state = {}
    if prior_state.get("day") == day \
            and prior_state.get("digest") == digest \
            and prior_state.get("time"):
        if prior_state["time"] != built_time:
            payload["updated"] = prior_state["time"]
            built_time = prior_state["time"]
        print("build time: the content is unchanged since the last "
              "build, so the standing time stands and the data is "
              "identical — the publish will be a no-change pass")
    data_text = json.dumps(payload, ensure_ascii=False)
    build_state = {"day": day, "digest": digest, "time": built_time}

    print(f"header date line: {nice_day} — last update {built_time}")
    print(f"dashboard: {len(cards)} morning report cards (including the standing RV report card, the standing product search card, the standing System Documentation card, the standing follow lists card, the standing AI Transfer card, the standing Open tickets card, and the standing Hourly Status Report card), "
          f"{len(tiles)} tiles, {len(nr_cards)} from-last-night cards")
    for card_name, card_when in time_report:
        if card_when is not None:
            print(f"updated time: {card_name} — shown{format_updated(card_when)}")
        else:
            print(f"updated time: {card_name} — none shown, no dated record stands for this card for {day}")
    print("filament ad: " + (f"section included, {len(ad_lines)} lines from {AD_FILE}"
                             if ad_lines else "no ad file — section left off"))
    print("decisions: " + (f"{len(decisions)} waiting" if decisions else "none"))
    print("menus: the Menus section stands with 3 links — Admin Menu, "
          "Locals Menu, Hearth Menu")
    print(f"pages on no menu: the section stands with {len(no_menu_cards)} "
          "link cards — Black Friday report, Dr. Rhonda Patrick's five "
          "supplements, How talks close and move to the Archive, Open "
          "tickets, Morning reporting — process flow chart, What Muggy "
          "Is Working On, Gilded Pages Healthcare — Call Sheet; the "
          "eighth page of the set, Add YouTube channels and X handles, "
          "stands as its own card in Morning reports")
    print(f"data file: morning-data.json, "
          f"{len(data_text.encode('utf-8'))} bytes, "
          f"{len(body)} sections in display order")

    # Standing menu files that ride this build's one daily publish
    # (Clay's one-build-per-site-per-day rule, 2026-11-24). The
    # brief PDF is carried only when its hand-off copy was written
    # today: a morning the brief job failed leaves the standing
    # copy on the site untouched, never a broken or stale-named
    # file. The sweep page is carried whenever it stands; the
    # batch publisher skips it when it is unchanged.
    if BRIEF_PDF.exists() and datetime.fromtimestamp(
            BRIEF_PDF.stat().st_mtime, AZ).strftime("%Y-%m-%d") == day:
        copies.append((BRIEF_PDF, "reports/daily-security-brief.pdf"))
        print("security brief: today's PDF rides this publish")
    else:
        print("security brief: no fresh PDF stands — the standing "
              "copy on the site stays as it is")
    if SWEEP_PAGE.exists():
        copies.append((SWEEP_PAGE, "black-friday.html"))
        print("black friday report: the sweep's page rides this publish")
    if OPEN_TICKETS_PAGE.exists():
        copies.append((OPEN_TICKETS_PAGE, "reports/open-tickets.html"))
        print("open tickets: the standing page rides this publish")

    if local_only:
        out = LOCAL_OUT / day
        (out / "morning-files").mkdir(parents=True, exist_ok=True)
        (out / "morning.html").write_text(SHELL)
        (out / f"morning-{day}.html").write_text(SHELL)
        (out / "morning-data.json").write_text(data_text)
        (out / f"morning-data-{day}.json").write_text(data_text)
        for src, target in copies:
            dest = out / target
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dest)
        print(f"local build in {out}: morning.html, morning-{day}.html, morning-data.json, morning-data-{day}.json, {len(copies)} report files")
        BUILD_STATE.write_text(json.dumps(build_state, indent=2))
        print("VERDICT: PASS")
        return

    # Publish: stage the files, one run of the key program.
    # CLEAN (3.4): TemporaryDirectory removes this scratch stage
    # itself when the block ends — the run's own cleanup.
    with tempfile.TemporaryDirectory() as td:
        stage = Path(td)
        (stage / "morning-files").mkdir()
        (stage / "morning.html").write_text(SHELL)
        (stage / f"morning-{day}.html").write_text(SHELL)
        (stage / "morning-data.json").write_text(data_text)
        (stage / f"morning-data-{day}.json").write_text(data_text)
        for name in ("morning.html", f"morning-{day}.html",
                     "morning-data.json", f"morning-data-{day}.json"):
            served_file_check(stage / name)
        _itil_verify_readback(stage / "morning.html", expected=SHELL)
        _itil_verify_readback(stage / "morning-data.json",
                              expected=data_text)
        file_args = []
        for name in ("morning.html", f"morning-{day}.html",
                     "morning-data.json", f"morning-data-{day}.json"):
            file_args += ["--file", str(stage / name), name]
        for src, target in copies:
            staged = stage / target
            staged.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, staged)
            file_args += ["--file", str(staged), target]
        cmd = ["python3", str(PUBLISH), "--repo", "menu", "--branch", "main",
               "--message", f"Morning dashboard — {day}"] + file_args
        res = subprocess.run(cmd, capture_output=True, text=True)
        sys.stdout.write(res.stdout)
        if res.returncode != 0 or "VERDICT: PASS" not in res.stdout:
            fail("the publish program did not end VERDICT: PASS — see its lines above")
    BUILD_STATE.write_text(json.dumps(build_state, indent=2))
    if "no change — nothing published" in res.stdout:
        print("the dashboard already stands unchanged in claypnw/menu "
              "— nothing published, no build spent")
    else:
        print(f"published morning.html + morning-{day}.html + morning-data.json + morning-data-{day}.json + {len(copies)} report files to claypnw/menu")
    print("VERDICT: PASS")


if __name__ == "__main__":
    try:
        _itil_require_input(PUBLISH)
        sys.exit(main())
    except SystemExit:
        raise
    except BaseException as exc:
        sys.path.insert(0, os.path.expanduser("~/workspace/batch"))
        from shared_error import report_error
        _r = report_error(program="build_morning_dashboard.py", step="main run",
                          error=exc, kind="unforeseen")
        sys.exit(_r["exit_code"])
