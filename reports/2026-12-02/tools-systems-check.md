# Tools and systems weekly check — report 2026-12-01

Weekly run, Tuesday, December 1, 2026, about 7:40 PM Arizona time.
Last check: Tuesday, November 24, 2026 (report-2026-11-24.md in this same folder).
This job proposes only. Nothing was switched, adopted, connected, or bought in this run.

How each find is judged — Clay's scorecard: free first, least spend, accounts he already holds, before speed or comfort. A new service, account, or tool needs a reason rooted in the work itself. What he already has is the first road.

Input check: before the work, the run checked that these stand — the last snapshot and report in this folder (snapshot-2026-11-24.txt, report-2026-11-24.md), the built-in skills folder /opt/muse/skills, Clay's skills folder ~/workspace/custom-skills, the custom connectors folder ~/workspace/custom-connectors, the docs in ~/docs, the voice-note maker ~/workspace/bin/voice-note.sh, and the GitHub helper in the custom.github connector. All stood.

Step record (step-weighing rule): scope items 1–4 need nothing from each other, and all four ran. The output step needs the finds from items 1–4, and it ran after them. Nothing was skipped.

## Summary first

- No change that needs a choice this week. No proposal.
- Skills: built-in count 58 then, 57 now — one name removed (`avatar-dance-videos`), none added. Clay's own skills: 24 then, 25 now — one added, his own rule work. Two standing custom skills also changed their words.
- Custom connectors: still 3 (GitHub, Cloudflare, Gemini). No new custom connector, and no connector record changed.
- GitHub publishing road: checked live and it passed. The one change in the road this week was on November 30: the publishing programs got the standard ITIL pass (error, input, retry, size, and abend routines added as wrappers). The same November 30 time stamp stands on the Cloudflare and Gemini helpers. No change in what the road does for Clay.
- GitHub news, November 25 to December 1: nine entries in all. Every one is Copilot, organization, or enterprise gear, npm package publishing, or a web comfort item — except the OAuth redirect change on November 30, which does not touch his road because his road uses a fine-grained token through the API, not an OAuth sign-in. None is proposed, for the reasons in section 3.
- Voice, browser, and scheduling: all three docs unchanged since the last check. No road is made better, faster, or cheaper by anything in the docs this week.

## 1. Skill catalog — the list of playbooks Muse follows

What was checked: the built-in skills in `/opt/muse/skills` and Clay's own skills in `~/workspace/custom-skills`, name by name, against the last snapshot in this folder (`snapshot-2026-11-24.txt`, saved November 24).

- Built-in skills: 58 then, 57 now. One name removed, none added.
  - Removed: `avatar-dance-videos` — no longer in the built-in set. No replacement name is claimed by this check.
  - Fit: no action. The change is in Muse's own built-in set, managed by the product, free, and already in place. No switch is needed or proposed.
- Clay's own skills: 24 then, 25 now. One name added, none removed.
  - `propagate_standing_order_into_jobs` — added November 30. When Clay gives a standing order that limits, stops, or changes scheduled work, write that order into every governing job text in the same sitting and read it back.
  - This is Clay's own rule and work product from this week, not a new tool from outside.
  - Fit: no action. It is already his.
  - Two standing skills also had their words changed since November 24: `check_before_handover` on December 1 (its settled-words scan gained the abend case on November 30) and `answer_from_the_record` on December 1. Same judgment: his own rule work, already in place.
- New snapshot for this run: `snapshot-2026-12-01.txt` in this same folder, with the full lists as they stand today.

Note on connectors in the snapshot: the snapshot also lists connectors so the counts can be checked next week — 209 built-in connectors now, up from 151 (58 names added, none removed: agentman_skills, agenttask, ai_manga_studio, arketa, aura_historia, bulkpublish, capital_one_shopping, certarc, chavruti, circle, close, crosswalk, deal_ai, dns_doctor, elevenlabs, engentfy_cadence, fidexa, financial_datasets, find_a_pro, flow_state_endurance, flux, forthclear, groundquote, grubhub, gusto, ifttt, ilu_rennik, inkmotion, inkspired, instaport, klynx, manufact, mercury, pantry_persona, peristyle_grocery_cart, pethubble, piki, playdrop, rankify, revup, ryze_ai, secondpage, sentisense, shelvio, shopsbuilder, solmarrow, spreeflo, super_ai, swarm_by_foursquare, tabico, taim, tella, testbunny, the_prompting_company, trainingdojo, vurbalize, wendy, workouter), and 3 custom connectors, unchanged. The full connectors review is a different job, on Tuesday nights, and is not in this job's scope.
  - Fit for this job: no action, no proposal. The counts are written here only so next week's check can tell what changed.

## 2. Custom connectors and the GitHub publishing road

What was checked: the custom connectors folder `~/workspace/custom-connectors`, the connector records, and the GitHub publishing programs themselves.

- Custom connectors: still 3. The job body still says "today: GitHub only" — that line stays out of date, as noted in past weeks.
  - `custom.github` — its record (CONNECTOR.md) is unchanged since November 9. It reaches only `api.github.com`, and the key is held in Muse's registered connection — never in a file or a log.
  - `custom.cloudflare` — its record is unchanged since November 14. It reaches only `api.cloudflare.com`, with a token holding one permission, Cloudflare Pages with Edit access, on Clay's account.
  - `custom.gemini` — its record is unchanged since November 21. No new work is given to Gemini under Clay's standing order, so this job notes the record and proposes nothing about it.
  - Fit: all three stand as records. Each is free to hold and uses an account Clay already holds. No new proposal from this job.
- Change in the GitHub road since the last check, already in place:
  - November 30, the standard ITIL pass, in `github_publish.py` and `github_publish_batch.py`: a header line and wrapper routines were added for the error routine, the input check, the retry ladder, the file-size line, and the abend routine. The programs' own words state these wrap the work and do not change what the program does for its user. The Cloudflare helper `cf.py` and the Gemini helper `gemini_call.py` carry the same November 30, 8:54 AM time stamp, from the same pass across the program set.
  - Fit: the change stands, and it serves the settled standard that every program carries the same routines. It costs nothing, uses the account he already holds, and was built in other work. No switch is proposed by this job.
- GitHub publishing road — the fine-grained token road, where Muse publishes to Clay's repositories through the GitHub API with no browser and no upload card:
  - Live check run today: `github_publish.py --check --repo morning-scroll`
  - Result, read back from the run itself: repository `claypnw/morning-scroll`, default branch `main`, final line `VERDICT: PASS` on December 1 at 7:40 PM Arizona time, exit code 0.
  - Fit: this road stands. It is free, it uses the account he already holds, and it is the proven road. No change proposed.

## 3. GitHub's own changelog — what GitHub changed since the last check

What was checked: GitHub's changelog month pages for November and December 2026 (`github.blog/changelog/month/11-2026/` and `/month/12-2026/`), read today, December 1, with titles and dates for November 25 to December 1 taken from the changelog index summaries found in search, because the month pages as fetched carry dates and kinds but not titles. The last check covered entries through November 24. The entries below are the new ones, November 25 to December 1.

Each item judged for a one-person escrow setup: Clay's repositories, Muse publishing for him, no team.

- **Copilot code review billing will default to the organization — November 25.** For organizations and enterprises on Copilot Business or Enterprise that have not saved a billing choice, code review by licensed members will be billed to the organization owning the repository starting December 30, 2026, instead of using the member's Copilot entitlement.
  - Not a fit, and no action. Clay holds no Copilot plan and no organization. Paid gear with no job to do in his setup.
- **Deprecating redirect URI fragments for OAuth and GitHub Apps — November 30.** Starting February 1, 2027, GitHub will reject OAuth authorization requests whose redirect URI contains a URL fragment, and apps can no longer register such callback URLs.
  - Not a fit for a change, and no proposal. Clay's publishing road does not use an OAuth sign-in: it uses the fine-grained token through the API, held in the registered connection. His three custom connectors all use a key, not an OAuth redirect. Nothing in his road needs to move before February 1 on this account, on the records checked in this run.
- **Claude Opus 4.8 (fast) deprecated in Copilot — November 30.** The model is no longer available across Copilot Chat, inline edits, ask and agent modes, and code completions, after Anthropic ended access to it.
  - Not a fit. Clay does not buy Copilot, and Muse does his publishing work, not Copilot.
- **Automation and more in GitHub Copilot for JetBrains — November 30.** Copilot for JetBrains gained automated tasks that run on a regular schedule, plus more model options in Copilot agent.
  - Not a fit. Copilot gear, on a code editor he does not use for this work.
- **GitHub Code Quality enablement and disablement fixes — November 30.** Bugs were fixed that kept organization-level Code Quality settings from taking effect across repositories.
  - Not a fit. An organization setting; Clay has no organization and does not use Code Quality.
- **npm staged publishing batches need one 2FA approval — November 30.** Staged Publishing Plans let maintainers bundle staged package versions into one grouped batch, released under one approval bound to the exact batch.
  - Not a fit. Clay publishes no npm packages. His publishing is files to his own repositories through the API road in section 2.
- **The GitHub command palette, rebuilt — December 1.** The rebuilt command palette is now generally available, with keyboard-first navigation and search, and fixes for long-standing accessibility barriers.
  - Fit, as a passive gain only — no action and no proposal. It is free, automatic, and on the account he already holds. It is a comfort item on the GitHub web site; his publishing road does not go through that site, so the gain is small and nothing needs to be switched on.
- **Upcoming GitHub platform limits — December 1.** Starting January 5, 2027, GitHub will enforce soft limits of 25,000 users and teams per organization and 500 organizations per enterprise, with hard limits at double those numbers.
  - Not a fit. Organization and enterprise limits; Clay is one person on a personal account, nowhere near any of these numbers.
- **Copilot targeted model rules retired January 12, 2027 — December 1.** GitHub is closing the preview of targeted organization model rules for Copilot Business and Enterprise; no new enterprises can adopt them after December 1, 2026.
  - Not a fit. Copilot organization gear he does not hold.

No proposal from this section.

Dates already on the record, restated only because they are near: the GitHub Actions change for `pull_request_target` events blocks by default in public repositories starting December 2 — Clay's road does not use that event. The Dependabot inactive-repository pause starts December 8; any push restarts that clock. Hosted runners stop running ARM32 jobs on December 8; his road runs no hosted ARM32 jobs. The usage reports gain a `user_id` column on December 1; his setup reads no such report by column position. No action on any of these.

## 4. Voice route, browser route, and scheduling

What was checked: Muse's own docs in `~/docs` — `voice.md`, `browser.md`, `scheduling-and-watching.md`, and `muse.md` — plus the live voice-note maker at `~/workspace/bin/voice-note.sh`, its on/off switch, and the saved voice choice.

- **Voice route — the `tts` command that makes voice notes and readings.**
  - The doc `~/docs/voice.md` stands unchanged since October 28 Arizona time. No new voice, speed, or price change stands in the docs.
  - The command stands as documented: `/opt/hatch/bin/tts speak`, default voice `avocado_v2:MAI_03`, with `synthesize-script` for more than one speaker.
  - Clay's voice-note maker is unchanged: same file, last changed October 27. It still uses that same default voice, cleans the hiss and the 2.05 kHz tone, adds half a second of quiet at the start, and writes at 128 kb/s.
  - The on/off switch for chat voice notes still reads `off`, matching Clay's ruling on November 9 to stop chat voice notes. No change since the last check.
  - The saved voice choice in `~/user/voice.json` still stands as the designed voice named Grinning Keepsake, unchanged since November 7.
  - Fit: the road he has stands. Free, no new account, no gain shown from any other road in the docs.
- **Browser route — Muse's browser inside Muse, apart from Clay's Chrome.**
  - The doc `~/docs/browser.md` stands unchanged since November 19 at 5:27 AM Arizona time — the same change time as at the last check. Its road stands as before: `browser.browse` for live site work, `browser.search` / `browser.open` / `browser.find` for reading, `browser.windows` to list and manage windows and tabs, one sign-in serving every window through the shared profile, and the Muse for Chrome section as reported on November 24.
  - Fit: no change proposed. Nothing in the doc offers the same work better, faster, or cheaper for Clay's setup.
- **Scheduling — the system that runs jobs while Clay is away.**
  - The doc `~/docs/scheduling-and-watching.md` stands unchanged since November 11. Its core facts stand as before: checks run by polling at set times, not by live watching; timing is loose by minutes; a run's history, not the schedule, is the proof a job ran.
  - Fit: no change proposed. No better, faster, or cheaper road stands in the doc.
  - This job itself stands as last reported: weekly on Tuesdays at 7:40 PM Arizona time. This run is the Tuesday run.
- **One docs note, for the record:** since the last check, `~/docs/payments-and-purchases.md` changed on November 25, and `~/docs/muse.md`, `~/docs/client-surfaces.md`, and `~/docs/ideas.md` changed on November 29. The headings of all four were read in this run. Nothing in those changes touches the voice, browser, or scheduling roads above, and nothing in them offers the same work better, faster, or cheaper. The connectors doc stands unchanged since November 10; the built-in connector count jump in section 1 belongs to the Tuesday connectors review, not this job.
  - Fit: no action.

## Proposals that need Clay's decision

None this week. No new skill worth taking, no cheaper or faster road that is not already in place, and no new GitHub change that fits a one-person escrow setup and needs his word. The week's real change — the November 30 standard ITIL pass in the publishing programs — was built in other work and already stands.

Under this job's own rule, a week with no proposal gets no chat note. This report is filed only.

## What was not checked

- The full connectors list, on purpose: the Tuesday connectors review covers connectors. Only the counts and the three custom connectors were checked here, to keep the snapshot whole.
- No live test publish was sent to GitHub in this run. The road was proved with the harmless read check only, which is the check the connector record itself names.
- Skill contents, apart from the new skill's own text and the changed lines noted, were not read line by line. This check diffs names and change times, as the job sets it.
- The GitHub changelog entries were judged from GitHub's own changelog month pages plus index summaries for titles and dates, because the month pages as fetched carry no titles — not from a paid Copilot trial, which this job does not start.
- Whether the Cloudflare and Gemini helpers changed in content on November 30, beyond carrying the same time stamp as the GitHub helpers' ITIL pass, was not diffed — no earlier copy of those two helpers stands on this machine to diff against. The ITIL pass is claimed only for the two GitHub programs, where the added routines were read in the current files.

VERDICT: PASS — read back after writing; see the run log in ~/memory/2026-12-01.md.
