# Page turns and the cover freeze

Read of `fw/updates-v0` at `9457233` on 15 Dec 2026. No firmware was changed for this note. The glass was not driven. The sequences below were run on the MicroPython 1.29.0 unix port with a 457076-byte heap, fake pins, and a fake panel. Viper decorators were removed only in that run's copy. A stuck BUSY line was injected as `OSError("busy timeout")`, not measured on the panel.

Settings on the device were Sleep 10 minutes and Refresh 15. The reader was on battery, with no USB. Symptoms while reading: a full refresh instead of a partial, a long delay, a press that seems ignored, a second press, two pages from one press, and Previous flashing the whole page. It was worse after the four commits below. Once, after the cover was taken off, the reader froze: no refresh and no response.

## Causes

### 1. A failed short refresh commits the page, then the next press is a full refresh

Reproduced in the host loop.

Previous or Next changes the page before the panel is asked to draw (`firmware/main.py` 2024-2027, then 2357-2363). `paint` catches the error and does not re-raise (2211-2216). `remember()` still runs (2363), so the new page is saved while the glass keeps the old one. The failure path calls `power_off` (2111-2117, `firmware/epd.py` 109-125), which turns the rail off and sets `needs_full`. The next accepted press takes the cold path and draws a full frame (`firmware/main.py` 2358-2362 and 905-919).

The long wait is inside that failed short refresh. The first short refresh after a full calls `init_part` (`firmware/epd.py` 339-340 and 249-266). That powers the panel on with a reset and command `0x04`, and it does not send the soft-start. The full init does send command `0x06` then `0x27 0x27 0x27 0x17` (212-215). `_wait_busy` raises `OSError("busy timeout")` after 5 seconds if BUSY stays low (29, 271-279). `power_off` then waits up to another 5 seconds in `sleep` (363-377). The button loop does not run during either wait. The same press does not continue into a full refresh.

Host sequence, Refresh 15, book already open on page 0:

- A short Next, then `display_partial` raises busy timeout. The partial was of page 1. The rail goes off. The saved page is 1.
- Another Next paints `power_on`, `init`, and a full frame of page 2. The saved page is 2.
- The same failure, then Previous, paints a full frame of page 0, the page still on the glass.

That is the long delay, the press that seems to do nothing, the second press, the two-page hop, and a Previous that flashes the whole page. It happens on every failed short refresh, in either direction. With Refresh set to 15, a healthy run full-refreshes on the 16th turn (`firmware/main.py` 658-662).

`init_part` matches the sequence the project notes say leaves BUSY low on this rail. `firmware/epd.py` did not change in the four commits below.

### 2. A second falling edge during the paint becomes another page

Reproduced in the host loop.

The falling-edge latch stays armed through a paint (`firmware/main.py` 1530-1540). `poll` returns that latch on the next pass unless `last` for that button was already 0 (1588-1600). A short tap is high again before the 20 ms sample, so `last` stays 1. An edge more than 80 ms later is a new page. An edge inside 80 ms is ignored (80, 1532-1537). The timestamp is stored before the reject, so each bounce moves the 80 ms window forward.

Host sequence: one Next, and a second falling edge 120 ms later while the partial was drawing, produced a partial of page 1 and then a partial of page 2. The same edge 50 ms later produced only page 1.

On a healthy short refresh this window is about half a second. On a stuck `init_part` it is up to about 10 seconds, so a retry lands in it.

One more path was read and not driven. If `poll` samples the pin high and the falling edge arrives after that read, the `extra` branch returns the press and leaves `last` at 1 while the pin is low (1611-1615). The next idle sample is then a second press of the same hold, if the finger is still down after the paint.

### 3. A retry is thrown away when the first tap is still down

Reproduced in the host loop.

If the pin is still low when `poll` samples the first press, `last` is 0. A new falling edge during the failed paint is then ignored (1598-1599). Host sequence: hold Next through the sample, fail the partial, tap Next again during the timeout. The retry did nothing. The saved page stayed 1, `needs_full` stayed set, and the rail stayed off. The next press that gets through is a full refresh.

### 4. Closing the cover turns the panel off, then blocks

The hour-long sleep was reproduced. The network hang was read and not executed.

After three seconds of closed reads (`firmware/main.py` 81, 1544-1552, 2251), the loop calls `power_off`, then `home.post_day(..., wait=True)` when the day is due, then `wait_closed` (2252-2264). `post_day` deletes the panel argument and does not draw (`firmware/home.py` 128-147). Nothing polls until it returns.

`cover_shut` clears the "already tried" flag (`firmware/home.py` 48-54). With the clock unset, `day_due` is true on every close (68-69). With the clock set, it is true until today's post is stored. The post joins Wi-Fi with `start_saved`, which ignores its timeout and calls `sta.scan(passive=True)` (`firmware/setup_ap.py` 984-1014). `getaddrinfo` runs before the 20 second socket timeout (`firmware/tlsclient.py` 225-227). There is no deadline around the whole post. A hang there never reaches `wait_closed`. The glass is already off, so there is no refresh and no button poll.

If the post returns after the cover is open, `wait_closed` arms the edge that leaves the level it just read (`firmware/main.py` 1645-1652). Already open means it waits for a close. On battery the first wait is `lightsleep` for the rest of an hour (75, 1707-1715) before it reads the reed (1723). The host drive logged `lightsleep(3600000)` with the reed already open. A button that wakes that sleep is discarded, because an open reed returns `"cover"` first (1723-1725) and the caller paints a full frame of the same page (2269-2272).

## What each symptom is

| Symptom | Cause |
| --- | --- |
| Full refresh, long delay, press seems ignored, second press needed | 1, and 3 when the first tap is still down |
| Two pages for one press | 1 when the retry is Next, and 2 when a second edge lands during the paint |
| Previous flashes the whole page | 1. Previous and Next use the same paint |
| Freeze after the cover comes off | 4 |

Not explained on the device: whether BUSY is actually stuck. If short refreshes are completing, a full refresh on most turns does not fit this tree. A healthy full refresh is the 16th turn, the press after the saved Sleep time, or the press after a real cover close. Sleep 10 is honored. Five minutes is used only when `idle_min` is missing or out of range (`firmware/main.py` 262-281, 2279). A link-mark change redraws a partial and does not force a full (2285-2288). A page-turn `MemoryError` is unlikely. On the unix port, two page buffers plus a live 32 KB download buffer still left about 280000 bytes free. Reading does not keep that download buffer.

## The four commits

`286039a`, daily post moved onto cover close. Made the freeze worse. The refresh choice for a page turn did not change. The post used to run while the cover was open, with the page left up. It now runs only after the rail is off, and `wait_closed` cannot see an open cover until the post returns.

`e4c78a9`, 80 ms edge ignore, and a half-second cover wait. Mixed, and the cover wait is gone. An edge 50 ms later is dropped, which removes a fast double hop. An edge 120 ms later still turns a second page. The half-second blocking cover check could swallow a press during a real close. That block is no longer in the tree.

`ddc9aa6`, profile prune, no cover line in Settings, `.part` downloads. No effect on these symptoms. Prune and the rescan run from Sync books and from deleting a book, not from a page turn.

`9457233`, three-second cover hold that does not block. Helped the false close and the half-second dead window. Presses during the three seconds still reach `poll`. Once the cover has been closed for three seconds, cause 4 is unchanged.

## Smallest fix for each cause

1. Keep the page index and the saved place where they were until the paint has succeeded. On a failed short refresh, leave the rail able to retry that same page. Give partial power-on the same soft-start the full init already sends, so a low BUSY line does not end the turn.
2. A falling edge that arrives while a paint is running belongs to the press already on screen. Accept another page only after that paint has returned and the pin has been seen high.
3. Ignore a latch as "still held" only when the pin has not gone high since the press that filled `last`. A new edge after a high reading is a new press.
4. Run the daily post after the cover is open and the wake frame has been drawn. Before any sleep, if the reed is already open, return immediately and paint. Do not call `lightsleep` for an hour on an open cover.
