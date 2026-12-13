# Pi Reader firmware and OTA spec (DRAFT, not committed)

Target: Pico 2 W (RP2350), MicroPython v1.29.0, 800x480 1-bit panel, SD at /sd.
The case is closed. OTA is the only update path forever. No USB, REPL, flash or SD removal.
A rule here is a MUST or MUST NOT. Each has a reason (Why) and a check (Check).
Check status: "exists" means in the repo now. "new" means it must be built before the rule counts as enforced.
No em dashes. No real hostnames, IPs or tokens in code or docs. Sizes in prose are MB.

Terms. Core = boot.py, update.py, setup_ap.py, tlsclient.py, the root certs. Feature = everything else.
Stash = the 32768 byte (0.032 MB) save buffer used by tlsclient._save.
Largest free block = the biggest single allocation that succeeds after gc.collect().

## 1. Memory

1.1 MUST record HEAP_BYTES in docs/CONVENTIONS.md. It is the value of gc.mem_free()+gc.mem_alloc() at the top of boot.py on the real device, read from a gateway report (rule 6), not guessed.
Why: every sim and budget below is meaningless without the real number.
Check: new. The gate (3.1) reads HEAP_BYTES from CONVENTIONS.md and refuses to run if it is missing. First measurement ships as a core release that only posts the number.

1.2 MUST keep a per-module permanent RAM budget table in docs/CONVENTIONS.md (module, MB held after import and after first screen). Starting rows, to be replaced by measured values:
boot+update+tlsclient+setup_ap code and globals: measured. main: measured. Stash: 0.032 MB. Panel buffer (main.PAGE): 0.048 MB. Portrait scratch: 0.048 MB.
Why: v3 grew permanent use by about 0.1 MB with no one counting.
Check: new. tools/ram_budget.py runs the unix-port sim (3.2), walks every screen, and prints bytes held per module by gc.mem_alloc() deltas. It fails if any module exceeds its row, or if the total held plus the install needs (1.6) exceeds HEAP_BYTES minus 0.060 MB headroom.

1.3 MUST NOT hold a permanent buffer (module global, class attribute, list kept across calls) of 0.004 MB (4096 bytes) or more unless it is on the allowlist in CONVENTIONS.md (Stash, panel buffer, portrait scratch). Everything else is allocated per use and dropped.
Why: v3 setup_ap kept _bufs (portrait plus 48000 byte buffer) forever.
Check: new. tools/check_buffers.py: AST scan for module-level or global-assigned bytearray, bytes(N), memoryview and framebuf with size >= 4096 or non-literal size; fail unless the name is allowlisted. The ram_budget run (1.2) catches the ones the scan misses.

1.4 MUST NOT cache allocations in setup_ap, home, update or tlsclient between screens. Screen helpers take the buffer from the caller (main owns the panel buffer and passes it in) or free it before returning.
Why: only main knows when the book view needs the memory back.
Check: new. Same scan as 1.3 plus a sim assertion: after each setup screen returns, gc.mem_alloc() is back to within 0.002 MB of before it was called.

1.5 MUST reserve the stash and every other install buffer once, early, and reuse them for every file in an install.
Reserve point: update.prepare(), not boot.py. It frees buffers, runs gc.collect(), then tlsclient.reserve() holds bytearray(32768). tlsclient._save MUST take the stash from tlsclient and MUST NOT allocate its own.
Why: fragmentation. The stash was allocated per file after headers, when the heap was already cut up.
Check: exists partly (stash is allocated in _save now, which is the bug). New: unit test asserts _save contains no bytearray( call and uses the reserved object, and the sim asserts that id(stash) is the same for every file in a two-file install.

1.6 MUST, before any OTA download (check for updates, install, recovery), free everything not needed for the update, collect, then reserve, in this order, before the TLS connection opens. The 32 KB stash is never reserved at boot. update.prepare() frees buffers, runs gc.collect(), then reserves it. Sync books and Check for updates call prepare() and tlsclient.drop() in finally. Reading must never run with the stash held.
a. Drop setup screen buffers, open book page data, decoded page, caches, cover bitmaps, sync leftovers and any partial result lists. main exposes one function free_for_update() that sets every one of them to None.
b. gc.collect() twice.
c. Assert largest free block >= STASH + TLS_MIN, where TLS_MIN is the measured peak TLS allocation (two 16 KB records plus handshake, measured on the sim and on device via report). If it fails, do not connect: show code M1 (rule 6) and return to the menu.
d. Allocate or confirm the stash and any hash and copy blocks (4096 bytes) now. Reuse them for every file.
e. Only then open the socket.
Why: Björn's rule. The install must not depend on what the last screen left behind.
Check: new. The sim (3.2) logs the largest free block at step c and the gate fails if it is below the threshold, below the value recorded for the previous good release minus 0.008 MB, or if the step order is violated (instrumented with a call log).

1.7 MUST call gc.collect() before every allocation of 0.008 MB (8192 bytes) or more, and before every TLS connect.
Why: MicroPython does not defrag; collection is the only way to merge free runs.
Check: new. AST check that every bytearray(N) with N >= 8192 or non-literal N is directly preceded by gc.collect() in the same block.

1.8 MUST record the largest free block in every CI sim run and every device report (post at boot and at install start). The gate keeps a history file; a drop of more than 0.008 MB between releases needs a written reason in the change.
Why: a slow leak in free space is only visible as a trend.
Check: new. tools/gate.py writes gate/history.json; the publish refusal in 3.5 reads it.

## 2. Updater independence

2.1 MUST keep the install path (boot.py recovery, update.install, tlsclient, hash and copy, certs) free of imports from feature modules (main, home, link, epd, sdcard, setup_ap except where setup_ap is core). The install path MUST NOT import main in any form. On the Pico main.py runs as __main__. Setup screens that need drawing helpers receive them as arguments.
Why: setup_ap imported a second copy of main (about 0.05 MB gone, plus a second panel state).
Check: exists partly (CONVENTIONS says never import main). New: AST check forbids "import main" and "from main" anywhere in firmware/, and forbids core modules importing feature modules.

2.2 MUST change core files only in a release marked core, which is separate from feature releases, has only core changes, has its own review, and passes the full gate (3). A feature release MUST NOT contain a core file (the manifest has core false and the installer already refuses them). When a feature release is built, tools/publish.py includes core files from the last core release unchanged, by hash.
Why: the installer must not change under a feature. v3 changed setup_ap, a core file, inside a feature change.
Check: partly exists (CORE and NEVER in update.py, _protected in gateway/cli.py). New: publish compares the hashes of core files against the last core release and refuses on a difference unless --core is given. Today --core is accepted and does nothing; it MUST be made to mean this.
Note: current practice publishes every release as a full release with core files. Keep that, but gate the hash equality.

2.3 MUST give boot.py a self-contained recovery path with no import of update.py, setup_ap.py, main or any feature module. Allowed imports: os, sys, gc, time, json, machine, network, socket, ssl, hashlib, binascii. boot.py carries its own small request signing (HMAC-SHA256 built from hashlib.sha256, as update._hmac_sha256 does; no hmac module), its own manifest verify, its own download-hash-copy loop.
Why: if update.py is broken or fat, recovery still works.
Check: new. The gate (3) runs a recovery scenario: break update.py (syntax error), break setup_ap import, then boot on the sim and require the recovery path to fetch and install the last known-good release.

2.4 MUST run recovery before main.py loads and with the heap nearly empty: boot.py's first action is the 1.5 reserve, then the trigger check, then recovery, and only then any other import. Triggers: (a) three boots in a row without a healthy mark (2.6), (b) a marker file /sd/recover on the card, (c) Home held at power on for 5 seconds.
Why: v3 left no heap at install time; recovery must start from an empty heap.
Check: new. The sim measures the largest free block at recovery start and requires it >= 0.080 MB (value to be fixed once 1.1 is measured). Boot test per trigger.
Open choice for Björn: which triggers to keep (see section 10).

2.5 MUST implement rollback in boot.py, not update.py. Boot counts boots in /sd/update/trial.json, restores /sd/update/prev files on the third boot without a healthy mark, and does so without importing update.py.
Why: today update.boot() is called under try/except pass, so a broken update.py silently disables rollback.
Check: new. Gate scenario: install a candidate whose main raises at import; require the device to roll back after three boots on the sim and require the previous version string.

2.6 MUST write the healthy mark only when main reaches its first idle poll with buttons armed, not only when the cover closes (today only /sd/slept commits a trial).
Why: a closed case means the user may not sleep the device after an update; the commit condition must be reachable and prove the loop runs.
Check: new. Gate scenario: after an install, the button script reaches idle and the mark appears.

2.7 MUST keep the previous release on the SD card (/sd/update/prev) until the next successful install commits. An install MUST NOT start unless /sd has at least 2x the manifest size free.
Why: rollback needs the old files.
Check: partly exists (prev copy). New: free-space check in install and a sim test with a full card.

## 3. Pre-publish gate

3.1 MUST NOT publish until a gate record exists for exactly this candidate. The record is gate/<candidate_tree_hash>.json with: tree hash of the candidate firmware dir, tree hash of FROM (the release on the device), version numbers, HEAP_BYTES, largest free block at each step, test list with pass or fail, tool versions, timestamp.
Why: reviews passed code against its own spec, never against what the device runs.
Check: new. tools/gate.py produces it. tools/publish.py recomputes the candidate tree hash and exits non-zero if the record is missing, failed, or stale.

3.2 MUST run the gate on the MicroPython unix port built at v1.29.0 with the heap capped to HEAP_BYTES (-X heapsize=HEAP_BYTES), with the real firmware modules from the FROM tree and the candidate tree, and fakes only for hardware: machine pins and IRQ, SPI panel, SD, network, ssl sockets, and the clock. Fakes live in tests/hw_fakes/. A fake MUST NOT hold buffers that the real hardware would not.
Why: CPython tests passed v3 because CPython has no heap limit and no fragmentation.
Check: new. Note: no unix-port binary is on the box now. Building it is the first task (needs a C toolchain; pin the version and its sha256 in CONVENTIONS.md). The gate fails if the binary version string is not 1.29.0.

3.3 MUST simulate the upgrade FROM the exact release on the device TO the candidate. FROM is read from the gateway's last published manifest and version.py that the device reports (rule 6), checked out from the tag release/vN. The simulated run:
a. boot FROM with a card image holding real-size books and profiles,
b. press the same buttons a user presses (Menu, Settings, Check for updates, confirm), once from a fresh boot and once after reading pages, opening the shelf and running Sync books,
c. serve the candidate from a local fake gateway with real signed manifests (the same code as the real publish),
d. require "Installed", then the reboot, then trial commit (2.6),
e. check every installed file hash.
Why: the failing case is the install running inside the old version's heap state, which is the only state that matters.
Check: new. tools/gate.py --from vN --to candidate.

3.4 MUST then simulate candidate to candidate+1 (a trivial feature-only bump, built by the gate) with the same button script, and require success.
Why: proves the new version can still update. v3 installed fine and could never update again.
Check: new. Same tool. Both legs are required in the record.

3.5 MUST also run, in the gate: the unit tests (python3 -m unittest tests.fw.test_reader, discover tests/gateway), the import scan (4), mpy-cross (4), the buffer scan (1.3), RAM budget (1.2), the recovery scenario (2.3), the rollback scenario (2.5), the main-loop scenarios (5), and the failure scenarios (6). Known pre-existing failures (test_update test_day_post_runs_on_a_new_day_and_skips_the_same_day, four test_setup errors) MUST be fixed or listed with an expiry in docs/CONVENTIONS.md; any new failure blocks.
Why: a gate that tolerates unlisted red tests is not a gate.
Check: new. tools/gate.py exits non-zero on any failure outside the dated list.

3.6 MUST NOT let a person bypass the gate with a flag. A bypass for a core recovery release is a second reviewer's signed note in the gate record, not a command line option.
Why: bypasses get used under pressure.
Check: new. publish.py has no skip flag; test asserts that.

## 4. Imports and compile

4.1 MUST import only from the MicroPython allowlist in docs/CONVENTIONS.md: json, os, sys, gc, time, machine, network, socket, ssl, select, hashlib (sha256 only, use digest() then binascii.hexlify; no hexdigest), binascii, struct, framebuf, micropython, errno, random, math, plus the project modules. Forbidden: hmac, typing, dataclasses, pathlib, threading, subprocess, any pip module. traceback only inside a branch marked host-only.
Why: c30ad9e imported hmac and hexdigest and bricked OTA.
Check: new. tools/check_imports.py AST scan of firmware/ (including lazy imports inside functions and try blocks) against the allowlist, plus attribute use: fail on .hexdigest( and on hmac.

4.2 MUST compile every firmware file with mpy-cross -march=armv7emsp and MUST import every module on the unix port at the capped heap (3.2) with a fake machine, so a missing module fails at import, not on the device.
Why: syntax or missing module is caught before publish.
Check: partly exists (mpy-cross at /home/box/.local/bin/mpy-cross). New: the import step runs in the gate.

4.3 MUST NOT use a feature that is host-only: str or bytes methods or keyword arguments missing in MicroPython (for example bytes.hex() is allowed, str.removeprefix is not unless the unix port runs it).
Why: CPython tests pass things MicroPython rejects.
Check: the unix-port import and run in 4.2 and 3.3 is the check; CPython-only unittest results never count as proof for firmware.

4.4 MUST NOT put a real hostname, IP or token in firmware or docs. The default gateway constant in setup_ap.py (GATEWAY_DEFAULT) is a real hostname today and violates this; it MUST become empty or an example value in the next core release, with the gateway entered in setup.
Why: project rule.
Check: new. tools/check_secrets.py regex for hostnames outside a documented example domain, IPv4 outside 192.168.4.1, and long hex or base64 tokens.

## 5. Main loop never exits

5.1 MUST wrap the main loop so an unhandled Exception (and BaseException except KeyboardInterrupt and Cancelled where handled locally) never ends main.py. The handler: print the traceback to USB if attached, paint a short error screen with a code and the module:line (for example X1 main:2041), write /sd/last_error.json, wait 5 seconds, then machine.reset().
Why: main.run printed to USB, cut the panel and returned. main.py ended and buttons died on the last screen.
Check: new. Gate scenarios: inject an exception at 10 points (page turn, shelf paint, sync, update check, each setup screen, SD read) and require: error screen painted, then the fake machine.reset called, then the next boot reaches idle.

5.2 MUST NOT return from run() on any path except the explicit sleep or reset path. Every screen function that waits for a button MUST also have an exit, and no loop waits forever on network. Every socket has a timeout (tlsclient already sets 20 s; update and sync paths MUST use the same).
Why: "Syncing" for 4+ minutes with dead buttons.
Check: new. AST check that every while True in firmware/ polls buttons or has a deadline; sim scenario where the fake gateway stops sending mid file and the screen must return within 60 seconds.

5.3 MUST limit reboot loops: after five resets within ten minutes (counter in /sd/last_error.json), stop resetting and show the error screen with buttons live, Home restarts recovery (2.4 trigger).
Why: reset on error must not become a brick or battery drain.
Check: new. Sim scenario with a main that always raises.

5.4 MUST have a hardware-independent watchdog: machine.WDT with a 8 second timeout is fed from the button poll loop and long operations (downloads, decode) feed it per block. A hang resets the device.
Why: a loop that never yields is the other way to look frozen.
Check: new. Sim scenario where poll never returns; require the fake WDT fires. Keep or drop the WDT is a decision for Björn (section 10); every feed point must still be listed.

## 6. Visible errors

6.1 MUST replace the catch-all "Install failed" with a reason code and show it on the panel. Install and sync functions return a code and a short text; they MUST NOT swallow exceptions without recording the code. Codes (extend, never renumber):
M1 not enough memory before download (largest block low)
M2 MemoryError during download or install
N1 not joined, N2 gateway not reached, N3 timeout mid file
T1 TLS or certificate failure
S1 manifest signature bad, S2 manifest refused (version not higher, protected file)
H1 file hash or size mismatch
W1 write or rename failed, W2 SD full or not mounted
P1 plan refused (protected file in a feature release)
X1 unhandled exception (with module:line)
Why: the user and the owner saw only "Install failed".
Check: new. Unit test: every except block in update.py and the sync code either re-raises or sets a code from the table (AST scan), and the sim failure scenarios (fake network cut, bad hash, full card, MemoryError raised on the stash) each show the expected code.

6.2 MUST post each failure to the gateway: POST /report with JSON {code, version, stage, free, largest_block, exc, where, boot_count}. No secrets, no SSID, no password. If the network is the failure, write /sd/last_error.json and post it on the next successful connection, then delete it.
Why: failures must be diagnosable without USB. The gateway already accepts /report and stores it.
Check: partly exists (POST /report appends to a reports file). New: sim test that each code in 6.1 produces one report body that passes a schema check, and a gateway test that rejects secrets-shaped fields.

6.3 MUST send a report on every boot with version, HEAP free, largest block, and the last error if any, when the station is already up, and MUST NOT turn the radio on just to do it (the radio stays off by default).
Why: version and free memory are needed for 1.1, 3.3 and 7.1 without extra radio time. Scope stays small: a few bytes, only when the user already syncs or checks.
Check: new. Sim: report body appears on a check-for-updates and on a sync, and no network call happens at boot.

6.4 MUST show the code on screen big enough to read and keep it until a button press, then return to the menu with buttons live.
Why: the freeze looked the same as the failure.
Check: new. Sim button script after a failure.

## 7. Gateway

7.1 MUST keep version strictly increasing. The gateway publish refuses a version not greater than the last published one, and the device refuses a version not greater than its own (exists on the device side; _verdict). Gateway side is new. --version is an override only upward.
Why: avoid a downgrade loop or two builds sharing a number.
Check: partly exists (publish counts up). New: cli test that a lower or equal version exits non-zero.

7.2 MUST include every core file in every full release, with hashes equal to the last core release unless the release is marked core (2.2).
Why: an install that lacks core files cannot be recovered from a bad core.
Check: new. publish asserts the manifest file list is a superset of CORE and the hashes match.

7.3 (dropped 13 Dec 2026) No dev channel: there is one reader and no test device. The pre-publish gate (3) and the last known-good release on the gateway (7.4) carry that safety instead.

7.4 MUST keep the last known-good release (files and signed manifest) on the gateway under releases/good/, never overwritten by a publish, and serve it on /recovery/manifest.json and /recovery/files/ for boot.py recovery (2.3). A release becomes known-good only after the healthy report (6.3). Keep at least the last three releases on disk.
Why: today write_release overwrites files in place. A bad publish destroys the rollback source.
Check: new. Gateway test: publish twice, require the first release still served from /recovery after the second publish.

7.5 MUST sign every manifest and MUST NOT serve a manifest whose file hashes do not match the files on disk. The gateway verifies the release dir against the manifest on startup and after publish.
Why: v3 installs that fail the hash mid-way look like network faults.
Check: new. Gateway startup self-check test.

## 8. Review and merge

8.1 MUST list the RAM impact in every firmware change: modules touched, permanent bytes added or removed (from 1.2 output), largest-free-block delta from the gate. "None" is a valid entry only when ram_budget.py shows no change.
Why: v3's 0.1 MB growth was unnoticed.
Check: new. PR template field and a CI check that the gate record (3.1) is linked and its numbers match.

8.2 MUST NOT merge into fw/updates-v0 or publish without a passing gate record (3) for the candidate tree. Reviewers read the gate record, not just the diff.
Why: reviews passed code against its own spec.
Check: new. CI job required on the branch; publish refusal (3.1).

8.3 MUST update docs/CONVENTIONS.md in the same change when a pin, flash rule, budget, allowlist, known-good commit or error code changes. Add the release tag and gate record of each published version to the known-good list.
Why: this file is the contract; coding agents read it first.
Check: new. CI fails a change that touches firmware/ with no CONVENTIONS.md hunk, or the gate-record field is empty.

8.4 MUST NOT mix a core change and a feature change in one commit or release (2.2). A core change gets a second review that traces the install path end to end on the sim (boot, recovery, check, install, reboot, commit).
Why: c30ad9e and 8234582 both put an install-path break inside a normal change.
Check: new. Commit-level CI: file set is either all core or none.

8.5 MUST NOT remove or relax a gate step to make a change pass. Changes to tools/gate.py are core-level changes (8.4).
Why: protects the gate itself.
Check: CODEOWNERS entry for tools/gate.py and tools/publish.py; review.

8.6 MUST keep scope as agreed: a charge every few weeks is success. This spec adds no deep sleep, battery metering or other features.
Why: scope control.
Check: review.

## 9. Regression list

R1 c30ad9e, import hmac and hexdigest bricked OTA: prevented by 4.1 (import scan), 4.2 (unix-port import), 3.3 (upgrade sim).
R2 8234582 (version 3), setup_ap permanent buffers (about 0.1 MB) left only a 0.024 MB largest free block against the 0.032 MB stash: prevented by 1.3, 1.4, 1.5 (stash reserved at boot), 1.6 (free before download), 3.3 and 3.4 (upgrade sims at the real heap).
R3 main.run swallowed exceptions, painted nothing and returned, buttons dead: 5.1, 5.2, 5.3.
R4 update.install turned every exception into "Install failed": 6.1, 6.2.
R5 setup_ap imported a second copy of main: 2.1, 8.4.
R6 sync and updater freezes with no socket timeouts: 5.2.
R7 reviews passed code against its own spec, no upgrade test from the device's version: 3.1 to 3.4, 8.2.
R8 core file changed in a feature change, installer changed unreviewed: 2.2, 7.2, 8.4.
R9 rollback depended on update.py, silently disabled by try/except: 2.5.
R10 a publish overwrote the only copy of the release: 7.4.
R11 real hostname default in setup_ap: 4.4.

## 10. Gaps and choices for Björn (nothing here is built)

Not in the repo today: every "new" check above (gate.py, check_imports.py, check_buffers.py, ram_budget.py, check_secrets.py, hw_fakes), the unix-port binary, the boot.py recovery, the dev channel serving, /recovery serving, release retention.
Open choices, nothing changes until he picks:
a. Recovery triggers (2.4): three unhealthy boots, marker file, Home held at power on. All three, or only the first?
b. Watchdog (5.4): keep or drop.
c. Dev channel: dropped, no test device.
d. Order: 1) one last USB flash of the fixed release (stash reserved at boot, free before download, error codes, no frozen loop), 2) build the unix-port gate and run it on every release after, 3) a core release with boot.py recovery, 4) feature releases only after that.

## Decisions recorded 13 Dec 2026

These close the open choices in section 10. The spec text above is otherwise unchanged.

a. Recovery trigger is only 3 boots without reaching the menu. The marker file and Home held at power on are not triggers.
b. Watchdog: yes.
c. Dev channel: dropped. There is no test device.
