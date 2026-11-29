# AI Transfer receiver correction — candidate 1.0

Status: exact candidate and isolated tests saved/read back. Execution tests NOT RUN here. Production unchanged.

Problem: the standing dashboard builder expects For Maggie although the verified live receiver folder ID 13krrA2DPTQ60KBiJ0DMWXPiANdsJJivD is named For Aela. This produces a false missing-folder warning.

Baseline: build/build_morning_dashboard.py, blob 33f9fbc7d6ec92cd7b280f9569e236fc5492601e.
Candidate: build/candidates/build_morning_dashboard_ai_transfer_1_0_2026_11_28.py, blob c4803f37be7c2465eb96a5de46053b6469548dd4.
Only content change: AI_TRANSFER_FOLDERS = ("For Gemini", "For Muggy", "For Maggie") becomes AI_TRANSFER_FOLDERS = ("For Gemini", "For Muggy", "For Aela"). Reversing that single substitution restores the full baseline exactly. All card layout, links, counting, age rules, missing-folder checks and read-error handling remain unchanged.

Tests: build/candidates/test_ai_transfer_receiver_1_0_2026_11_28.py, blob d6a464193b7d7304639aecae1494a833cb98984d. Six isolated tests cover reproducing the old bug, the actual current folder set, a genuinely absent receiver, handoff count/link, failed reads not reported as zero, and exact change isolation. They extract only the two relevant constants and function with Python's AST; no Drive calls, network, build or local file writes are made. They check both exact Git source blob identities before execution.

Run in the existing cloud checkout, never on Clay's PC:
python3 -B build/candidates/test_ai_transfer_receiver_1_0_2026_11_28.py

Expected result: six tests PASS. Then build through the existing tested dashboard road using a fresh live Drive read, verify the resulting AI Transfer card against the same source inventory, and promote the exact tested one-line change through normal change control. Return source/deployment and served read-back. Keep this candidate unreleased until those checks pass. If production has changed before testing, stop and reconcile; do not overwrite newer source.

Rollback: restore the exact baseline tuple through the same road; this would restore the known false warning, so record its reason. No folder is renamed, created or deleted by this repair. No credentials, new connection, cost, permission grant or owner decision is needed for the existing authorized build/release route.
