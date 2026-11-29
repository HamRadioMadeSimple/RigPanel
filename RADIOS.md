# Radios and RigPanel

**RigPanel's author tests the Icom IC-7300 and Yaesu FT-891.** Every other radio is **community-supported**:
its owners share results in [Discussions > Radio reports](https://github.com/HamRadioMadeSimple/RigPanel/discussions/categories/radio-reports)
and keep this list up to date.

Every radio flrig supports gets frequency, mode, bandwidth, VFOs, PTT, TUNE, RF power, mic gain, AF volume and the
meters through flrig. This list is about the **RECEIVE / FILTERS buttons** - the buttons in that panel of the main window: AGC, preamp,
ATT, NB, NR, notch, auto notch, BKIN, FIL1-3 - RigPanel sends the radio's own commands for them of radios added with **Settings ▾ > Add my radio**. How to add and check a radio:
[Add your radio](docs/RigPanel_Add_Your_Radio.pdf).

| Status | Meaning |
|---|---|
| **Works** | Tested on the air with RigPanel - link the Radio reports post |
| **Should work** | The radio's CAT / CI-V manual has the same commands RigPanel sends; not tested yet |
| **Not known** | Manual not checked; run Check my radio |
| **No** | The radio has no such command |

## Built in

| Radio | Status | Notes |
|---|---|---|
| IC-7300 | Works | Everything, every menu item (author's radio, Windows 11 and Linux Mint) |
| FT-891 | Works | Everything, every menu item, VFO Scan (author's radio, Linux Mint) |

## Yaesu - add as *Yaesu (newer CAT)*

| Radio | Status | Notes | Report |
|---|---|---|---|
| FTDX10, FT-710 | Should work | AGC, IPO / AMP1 / AMP2, ATT 6 / 12 / 18 dB, NB, DNR, notch, DNF, BKIN on / off | |
| FTDX101D / MP | Should work | As FTDX10; buttons act on the MAIN receiver | |
| FTDX3000 | Should work | As FTDX10; NB on / off (NB Wide not offered) | |
| FT-991 / FT-991A | Should work | ATT on / off; otherwise as FTDX10 | |
| FT-450 / FT-450D | Should work | IPO / AMP, ATT on / off; reads without the 0 (`GT;`) - Check my radio handles it. **No** DNF | |
| FTDX5000, FT-950, FT-2000 | Not known | Same style of CAT | |
| FT-817 / 818 / 857 / 897 | No | Older binary CAT - add as *Other* (flrig basics only) | |

## Icom - add as *Icom (CI-V)*

| Radio | Status | Notes | Report |
|---|---|---|---|
| IC-705 (A4) | Should work | P.AMP1 / P.AMP2 (on / off on 144 / 430); ATT step not known - the check finds it | |
| IC-7610 (98) | Should work | ATT 6 / 12 / 18 dB offered (radio has 3-45 dB); MAIN / SUB not known | |
| IC-7600 (7A) | Should work | ATT 6 / 12 / 18 dB | |
| IC-7410 (80) | Should work | P.AMP1 / P.AMP2, ATT 20 dB | |
| IC-7100 (88), IC-9700 (A2), IC-905 (AC), IC-7851 (8E), IC-7200 (76), IC-7000 (70) | Not known | Run Check my radio | |
| Older Icoms (IC-706 series, IC-718, IC-746...) | Not known | NR / notch often missing - the check hides them | |

## Every other make

Kenwood, Elecraft, Xiegu, FlexRadio... - add as *Other*: everything flrig does works; no RECEIVE / FILTERS buttons.

*Should work = untested: the manual has the same commands, nobody has tried it with RigPanel yet.*

## Updating this list

Ran Check my radio and used it on the air? Edit this file on GitHub (pencil icon), change your radio's row and
link your Radio reports post, and open a pull request. Status changes to **Works** only with an on-air report.
