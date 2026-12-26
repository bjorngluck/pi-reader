# Pi Reader documentation

**DIY e-ink book reader.** A PC or the gateway renders each page. The Pico 2 W only decodes and shows it.

<div class="ph-home-cta" markdown="1">
<div class="ph-home-cta__demo" markdown="1">

!!! tip "Support"
    Bugs, setup failures, and feature requests go to **GitHub Issues**.

    - **Issues:** [github.com/bjorngluck/pi-reader/issues](https://github.com/bjorngluck/pi-reader/issues)
    - **Discussions:** [github.com/bjorngluck/pi-reader/discussions](https://github.com/bjorngluck/pi-reader/discussions)
    - **Security:** [SECURITY.md](https://github.com/bjorngluck/pi-reader/blob/main/SECURITY.md)

</div>
<div class="ph-home-cta__actions" markdown="1">

**On GitHub**

Star the project, join the discussion, or open an issue.

<p class="ph-cta-buttons" markdown="0"><a class="ph-btn ph-btn--star" href="https://github.com/bjorngluck/pi-reader">Star on GitHub <img alt="GitHub stars" src="https://img.shields.io/github/stars/bjorngluck/pi-reader?style=flat&amp;label=Stars&amp;labelColor=ffffff&amp;color=e60012"></a> <a class="ph-btn ph-btn--talk" href="https://github.com/bjorngluck/pi-reader/discussions">Join the discussion</a> <a class="ph-btn ph-btn--issue" href="https://github.com/bjorngluck/pi-reader/issues">Open an issue</a></p>

</div>
</div>

<figure class="ph-hero-logo" markdown>
  ![Pi Reader exploded case](assets/exploded-iso.png)
</figure>

<p>
<a href="https://pi-reader-docs.hacknow.info/"><img alt="Release v0.1.0" src="https://img.shields.io/badge/release-v0.1.0-green.svg"></a>
<a href="https://github.com/bjorngluck/pi-reader/blob/main/LICENSE"><img alt="License MIT" src="https://img.shields.io/badge/License-MIT-blue.svg"></a>
<a href="https://pi-reader-docs.hacknow.info/"><img alt="Docs wiki" src="https://img.shields.io/badge/docs-wiki-red.svg"></a>
<a href="https://github.com/bjorngluck/pi-reader/discussions"><img alt="Discussions" src="https://img.shields.io/badge/Discussions-github-blue.svg"></a>
<a href="https://github.com/bjorngluck/pi-reader/issues"><img alt="Issues support" src="https://img.shields.io/badge/Issues-support-orange.svg"></a>
</p>

## Status

| | |
|---|---|
| **Version** | **0.1.0**. Public source tree and this wiki. Reader firmware updates use the integer version on the gateway manifest. |
| **Next** | 0.2 adds real wiki images, build pictures, the full build components, and hardware buy links. |
| **Source** | [github.com/bjorngluck/pi-reader](https://github.com/bjorngluck/pi-reader) |
| **Docs (this site)** | [pi-reader-docs.hacknow.info](https://pi-reader-docs.hacknow.info/) |
| **Support** | [GitHub Issues](https://github.com/bjorngluck/pi-reader/issues) |
| **Forum** | [GitHub Discussions](https://github.com/bjorngluck/pi-reader/discussions) |
| **License** | [MIT](https://github.com/bjorngluck/pi-reader/blob/main/LICENSE) |

If something is unclear or wrong, open a [GitHub Issue](https://github.com/bjorngluck/pi-reader/issues).

## What is Pi Reader?

Pi Reader is a handheld e-ink book reader. Pages are pre-rendered to EPBK files. The device lists titles, opens a book, turns pages, and returns home. Closing the cover sleeps the Pico until a button or an open cover.

### What it is for (and what it is not)

| Pi Reader is for | Pi Reader is not |
|------------------|------------------|
| Reading pre-rendered books on a 7.5 inch e-ink panel | An on-device EPUB layout engine |
| One reader, an SD card, and an optional gateway | A cloud library service |
| USB flash on an open board, Wi-Fi updates when the case is closed | A reader that stores Wi-Fi secrets in the git tree |

## Start here

<div class="grid cards" markdown>

-   :material-chip:{ .lg .middle } **Flash the reader**

    ---

    MicroPython, then `./flash.sh`.

    [:octicons-arrow-right-24: Flash guide](getting-started/flash.md)

-   :material-wifi:{ .lg .middle } **First boot and Wi-Fi**

    ---

    Join the `pi-reader` network and save the home Wi-Fi.

    [:octicons-arrow-right-24: Setup](getting-started/setup.md)

-   :material-server:{ .lg .middle } **Run the gateway**

    ---

    Books, pairing, and signed updates.

    [:octicons-arrow-right-24: Gateway](getting-started/gateway.md)

-   :material-book-open-page-variant:{ .lg .middle } **Read a book**

    ---

    Home menu, shelf, and page turns.

    [:octicons-arrow-right-24: Home menu](reading/home-menu.md)

-   :material-map-search:{ .lg .middle } **Reader scenarios**

    ---

    I want to flash, sync, or update.

    [:octicons-arrow-right-24: Scenarios](getting-started/scenarios.md)

</div>

## How the system fits together

```mermaid
flowchart LR
  PC[PC renderer] --> EPBK[EPBK books]
  GW[Gateway] --> EPBK
  GW --> FW[Signed firmware]
  EPBK --> SD[SD card]
  FW --> Pico[Pico 2 W]
  SD --> Pico
  Pico --> Panel[7.5 inch e-ink]
```

| Capability | What it does | Why it matters |
|------------|--------------|----------------|
| Reading | Titles, shelf, page turns, profiles | The last book opens after a power cycle |
| Sleep | Cover reed and idle timeout | The panel rail cuts when you stop reading |
| Setup | Phone form on `pi-reader` | Wi-Fi and gateway stay on the card |
| Gateway | Books, progress, updates, logs | Sync and updates without opening the case |

## Documentation map

| Section | What you will learn |
|---------|---------------------|
| [Getting started](getting-started/index.md) | Flash, setup, gateway |
| [Reading](reading/home-menu.md) | Menu, shelf, pages, profiles, sleep |
| [Hardware](hardware/index.md) | Parts, pins, print, safety |
| [Books](books/format.md) | EPBK, renderer, upload |
| [Gateway](gateway/index.md) | TLS, pairing, web pages, publish |
| [Updates](updates/check.md) | Check for updates and trial restore |
| [Troubleshooting](troubleshooting/index.md) | Blank panel, join, sync, logs |
| [Developers](developers/index.md) | Architecture, tests, wiki edits |
| [Support the project](support.md) | Sponsors and Buy Me a Coffee |
