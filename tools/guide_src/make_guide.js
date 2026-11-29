// RigPanel - Add Your Radio guide (Word master). node make_guide.js <shots dir> <icon> <out.docx>
const fs = require("fs");
const {
  Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, AlignmentType, WidthType,
  ShadingType, BorderStyle, LevelFormat, Footer, PageNumber, HeadingLevel, PageBreak,
} = require("docx");

const [SHOTS, ICON, OUT] = process.argv.slice(2);
const NAVY = "1C3553", RED = "8F131A", GREY = "555555";
const GREEN_BG = "E6F4EA", AMBER_BG = "FFF4D6", RED_BG = "FCE4E4", BLUE_BG = "E3EEFB";

const t = (text, o = {}) => new TextRun({ text, ...o });
const b = (text, o = {}) => new TextRun({ text, bold: true, ...o });
const p = (runs, o = {}) => new Paragraph({ children: Array.isArray(runs) ? runs : [t(runs)], spacing: { after: 120 }, ...o });
const h1 = (text) => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [t(text)] });
const h2 = (text) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [t(text)] });
const bullet = (runs) => new Paragraph({ numbering: { reference: "bul", level: 0 }, children: Array.isArray(runs) ? runs : [t(runs)], spacing: { after: 60 } });
let listNo = 0;
const NUMREFS = [];
const steps = (items, keep) => { let ref = keep;
  if (!ref) { listNo += 1; ref = "num" + listNo; }
  if (!NUMREFS.includes(ref)) NUMREFS.push(ref);
  return items.map((runs) => new Paragraph({ numbering: { reference: ref, level: 0 }, children: Array.isArray(runs) ? runs : [t(runs)], spacing: { after: 80 } })); };

function img(file, widthPx, caption) {
  const buf = fs.readFileSync(`${SHOTS}/${file}`);
  const w = buf.readUInt32BE(16), h = buf.readUInt32BE(20);
  const out = [new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 80, after: 40 }, keepNext: true,
    children: [new ImageRun({ type: "png", data: buf, transformation: { width: widthPx, height: Math.round(h * widthPx / w) },
      altText: { title: caption, description: caption, name: file } })] })];
  if (caption) out.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 200 },
    children: [t(caption, { italics: true, color: GREY, size: 18 })] }));
  return out;
}

function box(runs, fill) {
  const border = { style: BorderStyle.SINGLE, size: 6, color: "D9A400" };
  return new Table({ width: { size: 9360, type: WidthType.DXA }, columnWidths: [9360], rows: [new TableRow({ children: [
    new TableCell({ width: { size: 9360, type: WidthType.DXA }, shading: { fill, type: ShadingType.CLEAR, color: "auto" },
      borders: { top: border, bottom: border, left: border, right: border },
      margins: { top: 100, bottom: 100, left: 160, right: 160 }, children: [new Paragraph({ children: runs })] })] })] });
}

const cellBorder = { style: BorderStyle.SINGLE, size: 4, color: "BFC9D4" };
const borders = { top: cellBorder, bottom: cellBorder, left: cellBorder, right: cellBorder };
function table(widths, header, rows, fills = []) {
  const total = widths.reduce((a, c) => a + c, 0);
  const mk = (cells, head, fill) => new TableRow({ tableHeader: head, cantSplit: true, children: cells.map((c, i) =>
    new TableCell({ width: { size: widths[i], type: WidthType.DXA }, borders,
      shading: head ? { fill: NAVY, type: ShadingType.CLEAR, color: "auto" } : (fill && fill[i] ? { fill: fill[i], type: ShadingType.CLEAR, color: "auto" } : undefined),
      margins: { top: 60, bottom: 60, left: 100, right: 100 },
      children: (Array.isArray(c) ? (c.length && c[0] instanceof TextRun ? [c] : c) : [c]).map((x) => new Paragraph({ spacing: { after: 30 },
        children: typeof x === "string" ? [head ? b(x, { color: "FFFFFF", size: 19 }) : t(x, { size: 19 })] : x })) })) });
  return new Table({ width: { size: total, type: WidthType.DXA }, columnWidths: widths,
    rows: [mk(header, true), ...rows.map((r, i) => mk(r, false, fills[i]))] });
}
const sp = () => new Paragraph({ spacing: { after: 60 }, children: [] });
const small = (text, o = {}) => [t(text, { size: 19, ...o })];
const sb = (text) => [b(text, { size: 19 })];

// ---------- content ----------
const body = [];
body.push(new Paragraph({ alignment: AlignmentType.CENTER, children: [new ImageRun({ type: "png", data: fs.readFileSync(ICON),
  transformation: { width: 84, height: 84 }, altText: { title: "RigPanel", description: "RigPanel icon", name: "icon" } })] }));
body.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 0 }, children: [b("RigPanel", { size: 52, color: NAVY })] }));
body.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 40 }, children: [b("Add Your Radio", { size: 32, color: RED })] }));
body.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 240 }, children: [t("Version 1.4.5 for Windows and Linux • Build 2026-11-28e", { size: 18, color: GREY })] }));

body.push(p([t("RigPanel knows the "), b("Icom IC-7300"), t(" and "), b("Yaesu FT-891"), t(" inside out - they are the author's radios. Every other radio that flrig supports works too: frequency, mode, bandwidth, PTT, TUNE, power, mic gain, volume and the meters all go through flrig. This guide shows how to "), b("add your radio"), t(", let RigPanel "), b("check"), t(" which RECEIVE / FILTERS buttons it takes, and "), b("share the result"), t(" with other owners of your radio - other radios are supported by their owners.")]));
body.push(box([b("Using an IC-7300 or FT-891? "), t("Skip this guide - they are built in and need no adding or checking.")], AMBER_BG));

body.push(h1("1. Before you start"));
body.push(...steps([
  [t("Your radio works in "), b("flrig"), t(" (its frequency follows the radio) and flrig is set up as in section 2 - once per PC.")],
  [t("Start RigPanel and click "), b("Connect"), t(". The header shows "), b("RIG"), t(" with the name flrig uses for your radio, e.g. IC-705.")],
  [t("Icom only: look up your radio's "), b("CI-V address"), t(" (radio menu: SET > Connectors > CI-V > CI-V Address). RigPanel fills in the factory address for the common models.")],
]));

body.push(h1("2. Set up flrig (once)"));
body.push(p([t("RigPanel only talks to flrig. These settings make flrig pass on what RigPanel needs. flrig keeps its settings per PC, so set each PC.")]));
body.push(table([3000, 6360], ["In flrig", "Set"], [
  [[[t("Config > Setup > ", { size: 19 }), b("Poll", { size: 19 })]], [[t("Meters: tick ", { size: 19 }), b("S-mtr, Pwr out, SWR, ALC", { size: 19 }), t(". Operating Controls: tick ", { size: 19 }), b("Freq, Mode, BW", { size: 19 }), t(" (otherwise meters and bandwidth don't follow the radio)", { size: 19 })]]],
  [[[t("Config > Setup > ", { size: 19 }), b("Restore", { size: 19 })]], [[t("Untick everything, tick only ", { size: 19 }), b("Use xcvr data", { size: 19 }), t(" - flrig then reads the radio at start-up instead of overwriting it", { size: 19 })]]],
  [[[t("Config > Setup > ", { size: 19 }), b("Server", { size: 19 })]], [[t("Leave the XML-RPC server on, port ", { size: 19 }), b("12345", { size: 19 })]]],
  [[[t("JS8Call / WSJT-X > Settings > ", { size: 19 }), b("Radio", { size: 19 })]], [[t("Poll interval ", { size: 19 }), b("3 s", { size: 19 }), t(", PTT ", { size: 19 }), b("CAT", { size: 19 }), t(", Mode ", { size: 19 }), b("None", { size: 19 }), t(", Split ", { size: 19 }), b("None", { size: 19 })]]],
]));
body.push(sp());
body.push(...img("flrig_poll.png", 450, "flrig > Config > Setup > Poll"));
body.push(...img("flrig_restore.png", 450, "flrig > Config > Setup > Restore - only Use xcvr data ticked"));
body.push(h1("3. Add your radio"));
body.push(p([t("The first time RigPanel sees a radio it doesn't know, "), b("Add my radio"), t(" opens by itself, filled in. You can also open it any time from "), b("Settings ▾ > Add my radio..."), t(" or the last line of the Rig list.")]));
body.push(...img("c02_menu.png", 430, "Settings ▾ has Add my radio... and Check my radio..."));
body.push(...steps([
  [b("Name"), t(" - how the radio shows in the Rig list.")],
  [b("flrig calls it"), t(" - the RIG name in RigPanel's header (filled in for you). RigPanel picks your radio automatically when flrig reports this name. It's the name in flrig's title bar and in flrig > Config > Setup > Xcvr > Rig.")],
], "add"));
body.push(...img("flrig_name.png", 450, "The name flrig uses for your radio: flrig's title bar and Config > Setup > Xcvr > Rig"));
body.push(...steps([
  [b("Family"), t(" - see the table below.")],
  [b("CI-V address"), t(" (Icom only) - two hex digits, e.g. A4 for the IC-705.")],
  [t("Click "), b("Save"), t(". The radio is now in the Rig list.")],
], "add"));
body.push(...img("03_add_my_radio.png", 470, "Add my radio, filled in for an IC-705"));
body.push(table([2200, 7160], ["Family", "Pick it for"], [
  [sb("Icom (CI-V)"), small("Any Icom with CI-V: IC-705, IC-7100, IC-7610, IC-9700, IC-7600, IC-7410... Gets AGC, preamp, ATT, NB, NR, notch, auto notch, BKIN and FIL1 / FIL2 / FIL3.")],
  [sb("Yaesu (newer CAT)"), small("Yaesu radios with the text CAT commands (two letters + ';'): FT-991 / 991A, FT-710, FTDX10, FTDX101, FTDX3000, FT-450 / 450D... Gets AGC, IPO / AMP, ATT, NB, DNR, notch, DNF and BKIN on / off.")],
  [sb("Other - through flrig only"), small("Every other radio, and the older Yaesu FT-817 / 818 / 857 / 897 (their CAT is different). Gets everything that goes through flrig, no RECEIVE / FILTERS buttons.")],
]));

body.push(h1("4. Check my radio"));
body.push(p([t("Icom and Yaesu radios share most commands, but the "), b("steps differ by model"), t(" (one has ATT 20 dB, another 6 / 12 / 18 dB; some have two preamps). Check my radio finds out what your radio takes - in about 30 seconds.")]));
body.push(...steps([
  [t("Connect to your radio (RIG in the header shows it). Leave it on receive.")],
  [t("Click "), b("Check my radio"), t(" next to your radio in Add my radio, or "), b("Settings ▾ > Check my radio...")],
], "chk"));
body.push(...img("04_add_my_radio_saved.png", 470, "Your radios: Check my radio next to each Icom / Yaesu radio"));
body.push(...steps([
  [t("Read the note and click "), b("OK"), t(". Don't touch the radio while it runs.")],
], "chk"));
body.push(...img("c05_confirm.png", 280, "RigPanel says what it will do before it starts"));
body.push(box([b("Safe: "), t("the check never transmits and never changes a radio menu. It tries each RECEIVE / FILTERS button, reads the radio back, and puts every setting back the way it was.")], GREEN_BG));
body.push(sp());
body.push(...steps([
  [t("When it's done, the list shows what your radio takes, and the main window changes to match.")],
], "chk"));
body.push(...img("07_check_done.png", 480, "The result (practice radio set up as an IC-705) - Share with other owners posts it on GitHub"));
body.push(table([1500, 7860], ["Mark", "Meaning"], [
  [[[b("✔ works", { color: "1A7F37", size: 19 })]], small("Every step RigPanel tried was taken. The button shows all of them.")],
  [[[b("◐ partly", { color: "9A6700", size: 19 })]], small("Some steps were taken. The button shows only those (here ATT 6 / 12 / 18 dB, not 20 dB).")],
  [[[b("✖ hidden", { color: "B3261E", size: 19 })]], small("The radio didn't answer or didn't take it. The button is hidden, so you never click a button that does nothing.")],
]));
body.push(sp());
body.push(...img("c08_receive.png", 340, "RECEIVE / FILTERS after the check: ATT shows the radio's own steps, NR is gone"));
body.push(p([b("Show all buttons again"), t(" undoes the check. You can run it again any time - after a firmware update, for example. Changing the radio's family or CI-V address in Add my radio clears the check.")]));

body.push(h1("5. Share with other owners"));
body.push(box([b("Who supports your radio? "), t("RigPanel's author tests the IC-7300 and FT-891 only - he doesn't have your radio. Every other radio is "), b("community-supported"), t(": its owners share what works and help each other.")], AMBER_BG));
body.push(sp());
body.push(bullet([b("Share with other owners"), t(" (in the Check my radio window) copies the report and opens a new post in the RigPanel "), b("Discussions > Radio reports"), t(" on GitHub. Sign in (a free account), paste the report if the post is empty, add a line about how it worked on the air, and click "), b("Start discussion"), t(".")]));
body.push(bullet([b("Look first:"), t(" github.com/HamRadioMadeSimple/RigPanel/discussions - someone with your radio may already have posted tips.")]));
body.push(bullet([b("Copy report"), t(" puts the report on the clipboard, for anywhere else (a club mailing list, a forum).")]));
body.push(bullet([b("Keep the radio list current:"), t(" the list in section 6 is also on GitHub as docs/RADIOS.md. Owners update their radio's row there (pencil icon, then a pull request).")]));
body.push(bullet([b("Programmers:"), t(" if your radio needs different values, CONTRIBUTING.md says where they are in the code - send a pull request.")]));
body.push(p([t("Issues on GitHub are only for problems with RigPanel itself on the IC-7300 / FT-891.")], { spacing: { before: 80, after: 120 } }));

body.push(h1("6. Radios: what works"));
body.push(p([b("Every radio flrig supports: "), t("frequency, mode, bandwidth, VFOs, PTT, TUNE, RF power, mic gain, AF volume and the meters work through flrig - as well as flrig supports that radio.")]));
body.push(p([t("The rest - the "), b("RECEIVE / FILTERS buttons"), t(" - is what differs from radio to radio, because RigPanel sends the radio's own commands for them. They are the buttons in the RECEIVE / FILTERS panel of the main window: AGC, preamp (P.AMP or IPO / AMP), ATT, NB, NR / DNR, Notch, Auto Notch / DNF, BKIN and the FIL1 / FIL2 / FIL3 filters.")]));
body.push(...img("c08_plain.png", 300, "The RECEIVE / FILTERS buttons (an IC-705 after Check my radio)"));
body.push(p([b("Should work (untested)"), t(" = the radio's CAT / CI-V manual has the same commands RigPanel sends, but nobody has tried it with RigPanel yet - run Check my radio and share the result. The up-to-date list, kept by owners, is docs/RADIOS.md on GitHub.")]));
body.push(table([2340, 2340, 2340, 2340], ["Works (tested)", "Should work (untested)", "Not known yet", "Doesn't work"], [
  [small("Tested on the air with RigPanel"), small("Same commands in the manual; Check my radio confirms"), small("Manual not checked; Check my radio finds out"), small("The radio has no such command")],
], [[GREEN_BG, BLUE_BG, AMBER_BG, RED_BG]]));
body.push(sp());

const W = [1750, 1250, 4060, 2300];
const ok = (s) => [[b("Works: ", { size: 19, color: "1A7F37" }), t(s, { size: 19 })]];
const ex = (s) => [[b("Should work: ", { size: 19, color: "1F5FA8" }), t(s, { size: 19 })]];
const nk = (s) => [[b("Not known: ", { size: 19, color: "9A6700" }), t(s, { size: 19 })]];
const no = (s) => [[b("No: ", { size: 19, color: "B3261E" }), t(s, { size: 19 })]];
const cell = (...parts) => parts.flat();

body.push(h2("Built in"));
body.push(table(W, ["Radio", "Add as", "RECEIVE / FILTERS buttons", "Notes"], [
  [sb("IC-7300"), small("built in"), cell(ok("everything, plus every menu item in Rig Settings, Voice / Data / CW, RIT, SHIFT")), small("Tested on Windows 11 and Linux Mint")],
  [sb("FT-891"), small("built in"), cell(ok("everything, plus every menu item, BKIN SEMI / FULL, CLAR, SHIFT, VFO Scan")), small("Tested on Linux Mint")],
], [[GREEN_BG, null, GREEN_BG, null], [GREEN_BG, null, GREEN_BG, null]]));

body.push(h2("Yaesu - add as Yaesu (newer CAT)"));
body.push(table(W, ["Radio", "Add as", "RECEIVE / FILTERS buttons", "Notes"], [
  [sb("FTDX10, FT-710"), small("Yaesu"), cell(ex("AGC, IPO / AMP1 / AMP2, ATT 6 / 12 / 18 dB, NB, DNR, notch, DNF, BKIN on / off")), small("FT-710: same command family as the FTDX10")],
  [sb("FTDX101D / MP"), small("Yaesu"), cell(ex("as FTDX10")), small("Buttons act on the MAIN receiver")],
  [sb("FTDX3000"), small("Yaesu"), cell(ex("as FTDX10")), small("NB on / off (its NB Wide isn't offered)")],
  [sb("FT-991 / FT-991A"), small("Yaesu"), cell(ex("AGC, IPO / AMP1 / AMP2, ATT on / off, NB, DNR, notch, DNF, BKIN on / off")), small("")],
  [sb("FT-450 / FT-450D"), small("Yaesu"), cell(ex("AGC, IPO / AMP, ATT on / off, NB, DNR, notch, BKIN"), no("DNF (no auto notch command)")), small("Reads without the 0 (GT;) - the check finds and remembers that")],
  [sb("FTDX5000, FT-950, FT-2000"), small("Yaesu"), cell(nk("same style of CAT; run the check")), small("")],
  [sb("FT-817 / 818 / 857 / 897"), small("Other"), cell(no("RECEIVE / FILTERS buttons (different, older CAT)")), small("flrig basics work")],
], [
  [BLUE_BG, null, BLUE_BG, null], [BLUE_BG, null, BLUE_BG, null], [BLUE_BG, null, BLUE_BG, null], [BLUE_BG, null, BLUE_BG, null],
  [BLUE_BG, null, BLUE_BG, null], [AMBER_BG, null, AMBER_BG, null], [RED_BG, null, RED_BG, null]]));
body.push(p(small("All added Yaesu radios: BKIN is on / off (SEMI / FULL is a radio menu); no NB / DNR level menus, CLAR, SHIFT or VFO Scan; RF gain through flrig.", { color: GREY }), { spacing: { before: 80, after: 160 } }));

body.push(h2("Icom - add as Icom (CI-V)"));
body.push(table(W, ["Radio", "Add as", "RECEIVE / FILTERS buttons", "Notes"], [
  [sb("IC-705"), small("Icom, A4"), cell(ex("AGC, P.AMP1 / P.AMP2 (on / off on 144 / 430), NB, NR, notch, auto notch, BKIN, FIL1-3"), nk("ATT step - the check finds it")), small("")],
  [sb("IC-7610"), small("Icom, 98"), cell(ex("AGC, preamp, NB, NR, notch, auto notch, BKIN, FIL1-3, ATT 6 / 12 / 18 dB")), small("Its ATT has 3 dB steps up to 45 dB; RigPanel offers 6 / 12 / 18. Which receiver (MAIN / SUB) the buttons act on: not known")],
  [sb("IC-7600"), small("Icom, 7A"), cell(ex("as IC-7610, ATT 6 / 12 / 18 dB")), small("")],
  [sb("IC-7410"), small("Icom, 80"), cell(ex("AGC, P.AMP1 / P.AMP2, ATT 20 dB, NB, NR, notch, BKIN")), small("")],
  [sb("IC-7100, IC-9700, IC-905, IC-7851, IC-7200, IC-7000"), small("Icom (address filled in)"), cell(nk("run the check")), small("IC-9700 / IC-905: VHF / UHF steps differ - the check finds them")],
  [sb("Older Icoms (IC-706 series, IC-718, IC-746...)"), small("Icom"), cell(nk("AGC, preamp, ATT, NB, BKIN usually; NR / notch often missing")), small("The check hides what they don't take")],
], [
  [BLUE_BG, null, BLUE_BG, null], [BLUE_BG, null, BLUE_BG, null], [BLUE_BG, null, BLUE_BG, null], [BLUE_BG, null, BLUE_BG, null],
  [AMBER_BG, null, AMBER_BG, null], [AMBER_BG, null, AMBER_BG, null]]));
body.push(p(small("All added Icom radios: no radio menu items in Rig Settings (mode, width, filters and BKIN only); the IC-7300's rule that P.AMP and ATT can't both be on may not apply.", { color: GREY }), { spacing: { before: 80, after: 160 } }));

body.push(h2("Every other make"));
body.push(table(W, ["Radio", "Add as", "RECEIVE / FILTERS buttons", "Notes"], [
  [sb("Kenwood, Elecraft, Xiegu, FlexRadio, ..."), small("Other"), cell(no("no RECEIVE / FILTERS buttons in RigPanel")), small("Everything flrig does works: frequency, mode, bandwidth, PTT, TUNE, levels, meters")],
], [[RED_BG, null, RED_BG, null]]));
body.push(sp());
body.push(box([b("Your radio isn't in the table, or works differently? "), t("Run Check my radio, click Share with other owners, and update docs/RADIOS.md - that is how this table grows.")], AMBER_BG));

// ---------- document ----------
const doc = new Document({
  creator: "RigPanel", title: "RigPanel - Add Your Radio",
  styles: {
    default: { document: { run: { font: "Calibri", size: 21 } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: "Calibri", size: 30, bold: true, color: NAVY },
        paragraph: { spacing: { before: 300, after: 140 }, keepNext: true, outlineLevel: 0,
          border: { bottom: { style: BorderStyle.SINGLE, size: 8, color: NAVY, space: 2 } } } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: "Calibri", size: 24, bold: true, color: RED },
        paragraph: { spacing: { before: 200, after: 100 }, keepNext: true, outlineLevel: 1 } },
    ],
  },
  numbering: { config: [
    { reference: "bul", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
      style: { paragraph: { indent: { left: 540, hanging: 270 } } } }] },
    ...NUMREFS.map((ref) => ({ reference: ref, levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT,
      style: { paragraph: { indent: { left: 540, hanging: 300 } } } }] })),
  ] },
  sections: [{
    properties: { page: { size: { width: 12240, height: 15840 }, margin: { top: 1080, bottom: 1080, left: 1440, right: 1440 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER,
      children: [t("RigPanel Add Your Radio • Page ", { size: 16, color: "888888" }), new TextRun({ children: [PageNumber.CURRENT], size: 16, color: "888888" })] })] }) },
    children: body,
  }],
});
Packer.toBuffer(doc).then((buf) => { fs.writeFileSync(OUT, buf); console.log("written", OUT); });
