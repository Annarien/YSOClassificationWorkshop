import re
import sys
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

# Usage: python build_steps_doc.py "<output>.docx"   (needs: pip install python-docx)
# The code, plots and line numbers are read from the YSOClassification_completed folder next to this one.
import os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "YSOClassification_completed") + os.sep
OUT = sys.argv[1]

BODY_FONT = "Arial"
CODE_FONT = "Courier New"
ACCENT = RGBColor(0x1F, 0x3A, 0x5F)
HEADER_FILL = "DCE6F0"
CODE_FILL = "F2F2F2"
NOTE_FILL = "FFF4D6"

doc = Document()

# ---------- page and styles ----------
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
for side in ("left_margin", "right_margin"):
    setattr(sec, side, Cm(2.2))
sec.top_margin = sec.bottom_margin = Cm(2.2)

normal = doc.styles["Normal"]
normal.font.name = BODY_FONT
normal.font.size = Pt(10.5)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT)
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.line_spacing = 1.15

for name, size, before, after in (("Title", 26, 0, 4), ("Heading 1", 16, 18, 6),
                                   ("Heading 2", 13, 12, 4), ("Heading 3", 11.5, 10, 3)):
    st = doc.styles[name]
    st.font.name = BODY_FONT
    rfonts = st.element.rPr.find(qn("w:rFonts"))
    if rfonts is not None:
        for attr in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
            rfonts.attrib.pop(qn(attr), None)
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.italic = False
    st.font.color.rgb = ACCENT
    st.paragraph_format.space_before = Pt(before)
    st.paragraph_format.space_after = Pt(after)
    st.paragraph_format.keep_with_next = True

for name in ("List Bullet", "List Number"):
    doc.styles[name].font.name = BODY_FONT
    doc.styles[name].paragraph_format.space_after = Pt(3)


def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def cell_margins(table, top=60, bottom=60, left=100, right=100):
    tblPr = table._tbl.tblPr
    mar = OxmlElement("w:tblCellMar")
    for k, v in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        el = OxmlElement(f"w:{k}")
        el.set(qn("w:w"), str(v))
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    look = tblPr.find(qn("w:tblLook"))
    if look is not None:
        look.addprevious(mar)
    else:
        tblPr.append(mar)


def set_width(table, widths_cm, borders=True):
    """Fixed layout, table width, grid columns and every cell width, all in DXA."""
    dxa = [int(round(w / 2.54 * 1440)) for w in widths_cm]
    tblPr = table._tbl.tblPr
    for tag in ("w:tblW", "w:tblLayout", "w:tblBorders"):
        old = tblPr.find(qn(tag))
        if old is not None:
            tblPr.remove(old)
    tblW = OxmlElement("w:tblW"); tblW.set(qn("w:w"), str(sum(dxa))); tblW.set(qn("w:type"), "dxa")
    layout = OxmlElement("w:tblLayout"); layout.set(qn("w:type"), "fixed")
    # tblW goes after tblStyle (first), layout before tblCellMar/tblLook
    style = tblPr.find(qn("w:tblStyle"))
    (style.addnext(tblW) if style is not None else tblPr.insert(0, tblW))
    anchor = tblPr.find(qn("w:tblCellMar"))
    if anchor is None:
        anchor = tblPr.find(qn("w:tblLook"))
    if borders:
        b = OxmlElement("w:tblBorders")
        for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
            e = OxmlElement(f"w:{side}")
            e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4"); e.set(qn("w:space"), "0"); e.set(qn("w:color"), "A6A6A6")
            b.append(e)
        (anchor.addprevious(b) if anchor is not None else tblPr.append(b))
    (anchor.addprevious(layout) if anchor is not None else tblPr.append(layout))
    grid = table._tbl.tblGrid
    for gc, w in zip(grid.findall(qn("w:gridCol")), dxa):
        gc.set(qn("w:w"), str(w))
    for row in table.rows:
        for c, w in zip(row.cells, widths_cm):
            c.width = Cm(w)


def spacer():
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = Pt(8)


def add_runs(par, text, size=None):
    """Very small inline markup: **bold**, `code`, *italic*."""
    for part in re.split(r"(\*\*[^*]+\*\*|`[^`]+`|\*[^*]+\*)", text):
        if not part:
            continue
        if part.startswith("**"):
            r = par.add_run(part[2:-2]); r.bold = True
        elif part.startswith("`"):
            r = par.add_run(part[1:-1]); r.font.name = CODE_FONT
            r.font.size = Pt((size or 11) - 1)
        elif part.startswith("*"):
            r = par.add_run(part[1:-1]); r.italic = True
        else:
            r = par.add_run(part)
        if size and not part.startswith("`"):
            r.font.size = Pt(size)
    return par


def P(text, style=None, align=None):
    p = doc.add_paragraph(style=style)
    add_runs(p, text)
    if align:
        p.alignment = align
    return p


def bullets(items, numbered=False):
    for it in items:
        P(it, style="List Number" if numbered else "List Bullet")


def H(text, level):
    return doc.add_heading(text, level=level)


def code(text):
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = t.cell(0, 0)
    shade(c, CODE_FILL)
    cell_margins(t, 80, 80, 140, 140)
    set_width(t, [16.6], borders=False)
    lines = text.strip("\n").split("\n")
    for i, line in enumerate(lines):
        p = c.paragraphs[0] if i == 0 else c.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        r = p.add_run(line)
        r.font.name = CODE_FONT
        r.font.size = Pt(9.5)
    spacer()


def note(label, text):
    t = doc.add_table(rows=1, cols=1)
    c = t.cell(0, 0)
    shade(c, NOTE_FILL)
    cell_margins(t, 100, 100, 160, 160)
    set_width(t, [16.6], borders=False)
    p = c.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(label + "  "); r.bold = True
    add_runs(p, text)
    spacer()


def table(header, rows, widths, size=9.5):
    t = doc.add_table(rows=1 + len(rows), cols=len(header))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    cell_margins(t)
    set_width(t, widths)
    for ri, row in enumerate([header] + rows):
        for ci, val in enumerate(row):
            c = t.cell(ri, ci)
            c.width = Cm(widths[ci])
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            if ri == 0:
                shade(c, HEADER_FILL)
                r = p.add_run(val); r.bold = True; r.font.size = Pt(size)
            else:
                add_runs(p, val, size=size)
    # keep short tables on one page
    if len(rows) <= 12:
        for row in t.rows[:-1]:
            for c in row.cells:
                for par in c.paragraphs:
                    par.paragraph_format.keep_with_next = True
    for row in t.rows:
        trPr = row._tr.get_or_add_trPr()
        cs = OxmlElement("w:cantSplit"); cs.set(qn("w:val"), "true"); trPr.append(cs)
    # repeat header row across pages
    trPr = t.rows[0]._tr.get_or_add_trPr()
    h = OxmlElement("w:tblHeader"); h.set(qn("w:val"), "true"); trPr.append(h)
    spacer()
    return t


fig_no = [0]


def figure(path, width_cm, caption):
    fig_no[0] += 1
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(ROOT + path, width=Cm(width_cm))
    cp = doc.add_paragraph()
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = cp.add_run(f"Figure {fig_no[0]}. "); r.bold = True; r.font.size = Pt(9.5)
    add_runs(cp, caption, size=9.5)
    cp.paragraph_format.space_after = Pt(10)


# ---------- line numbers read from main.py's #STEP comments ----------
MAIN = open(ROOT + "main.py", encoding="utf-8").read().split("\n")
STEP_ORDER = ["0", "1", "2", "3", "3a", "3b", "3c", "4", "5", "6", "7", "8", "9", "10", "11", "12", "13"]
STEP_AT = {}
for _i, _l in enumerate(MAIN, 1):
    _m = re.match(r"\s*#STEP (\w+):", _l)
    if _m:
        STEP_AT[_m.group(1)] = _i
assert sorted(STEP_AT) == sorted(STEP_ORDER), f"#STEP comments in main.py: {sorted(STEP_AT)}"
BANNERS = [i for i, l in enumerate(MAIN, 1) if l.startswith("# =====")]


def line_of(text):
    hits = [i for i, l in enumerate(MAIN, 1) if l.strip() == text]
    assert len(hits) == 1, text
    return hits[0]


def step_lines(key):
    # Step 1 starts at the region loop, which reads the region details first
    start = line_of("for source in all_sources:") if key == "1" else STEP_AT[key]
    later = [STEP_AT[k] for k in STEP_ORDER[STEP_ORDER.index(key) + 1:]
             if not (k[:-1] == key and k[-1].isalpha())]
    later += [b for b in BANNERS if b > start]
    end = min(later) - 1 if later else len(MAIN)
    while not MAIN[end - 1].strip():
        end -= 1
    return f"main.py line {start}" if start == end else f"main.py lines {start}–{end}"


def lines_tag(text):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.italic = True
    r.font.size = Pt(9.5)
    r.font.color.rgb = RGBColor(0x59, 0x59, 0x59)
    p.paragraph_format.space_after = Pt(4)


# =====================================================================
# CONTENT
# =====================================================================
doc.add_paragraph("Star Classification Workshop", style="Title")
sub = doc.add_paragraph()
r = sub.add_run("Part 2: Classifying young stellar objects with main.py")
r.font.size = Pt(14); r.font.color.rgb = RGBColor(0x40, 0x40, 0x40)

P("In Part 1 you downloaded an infrared image of each region from IRSA, coloured it in SAOImage DS9, "
  "and downloaded the AllWISE catalogue for the same patch of sky from VizieR. In this part you run "
  "`main.py`, which turns those catalogues into lists of young stellar objects (YSOs), plots them, and "
  "compares the three regions with each other.")
P("The script works on three H II regions, the clouds of gas lit up by hot, young stars:")
bullets([
    "**M8**, the Lagoon Nebula",
    "**SH2-252**, the Monkey Head Nebula",
    "**M42**, the Orion Nebula",
])
P("This guide goes through `main.py` from top to bottom. Each step starts with a matching comment in "
  "the code, for example `#STEP 3: CLASSIFY THE SOURCES`, so you can search for it. Each step also gives "
  "its line numbers in `main.py`, and shows the numbers that M8 produces, so you can check your own run.")

# ---------------------------------------------------------------------
H("Before you start", 1)
H("Install the Python packages", 3)
P("You need Python 3.9 or newer. Open a terminal in the folder that contains `main.py` and run:")
code("pip install -r requirements.txt")
P("This installs numpy, pandas, openpyxl, matplotlib, astropy and aplpy.")
H("Run the script", 3)
P("Stay in the same folder and run:")
code("python main.py")
note("Tip:", "Always run the script from the folder that contains `main.py`. All the file paths in the "
     "code (for example `M8/m8_class_sources.csv`) are relative to that folder, so running it from "
     "anywhere else gives a *FileNotFoundError*.")
note("Tip:", "Near the end of the run, five plot windows open one after another. The script waits "
     "while each window is open. Close each window to let it carry on.")

H("What the script does", 3)
P("`main.py` has two parts. The first part is a loop that runs once for each region. The second part "
  "runs once at the end and compares the regions.")
table(["", "Steps", "What happens"], [
    ["Set-up", "0", "Load the helper files, start a log, clear the summary spreadsheet, load the three regions"],
    ["For each region", "1–2", "Read the WISE catalogue and remove sources with large errors"],
    ["", "3–4", "Classify every source by its colours, then count the YSOs in each class"],
    ["", "5", "Plot the colour diagrams for this region"],
    ["", "6", "Work out how far the region is from the centre of the Galaxy"],
    ["", "7", "Write the results to the log and keep the counts for later"],
    ["", "8–10", "Draw the YSOs on the sky image and save a CSV and a spreadsheet row"],
    ["After the loop", "11–13", "Plot all regions together and compare them"],
], [3.2, 1.6, 11.8])

# ---------------------------------------------------------------------
H("Step 0: Set-up", 1)
lines_tag(step_lines("0"))
H("Helper files", 3)
P("`main.py` only controls the order of the steps. The real work is done in helper files that are "
  "imported at the top:")
table(["File", "What it contains"], [
    ["`definitions.py`", "Reads the WISE CSV file, filters by photometric error, works out the σ values"],
    ["`source_object.py`", "The `SourceObject` class. Each row of the catalogue becomes one of these"],
    ["`source_data_files.py`", "The details of each region: coordinates, distance, file names, ionizing stars"],
    ["`plots.py`", "All the colour diagrams, sky maps and trend plots"],
    ["`comparison_of_yso_classification.py`", "The plots that compare the regions (the Metrics folder)"],
    ["`data_notes.py`", "Saves the YSOs of each region to a CSV file"],
    ["`save_source_info.py`", "Adds one row per region to the summary spreadsheet"],
    ["`logger.py`", "Writes messages to the screen and to a log file in the `logs` folder"],
], [6.2, 10.4])
H("Start the log and clear the spreadsheet", 3)
code("""logger.InitializeLogger(logging.INFO)

excel_path = 'Table/all_sources_yso_classes_all.xlsx'
if os.path.exists(excel_path):
    os.remove(excel_path)""")
P("Every run writes a new log file, for example `logs/log_2026-12-08_1.log`. The number at the end "
  "goes up by one each time you run the script on the same day.")
P("The summary spreadsheet is deleted at the start of each run, so it only ever holds the regions "
  "from this run. If you renamed a region and the old file was kept, the old row would stay in the "
  "spreadsheet and the region would be counted twice in the trend plots.")
H("Load the regions", 3)
code("all_sources = list(source_data.SOURCE_DATA.values())")
P("`source_data_files.py` holds one dictionary entry for each region. These are the values used for "
  "the three workshop regions:")
table(["Region", "Galactic l (°)", "Galactic b (°)", "Distance (kpc)", "Spiral arm", "Image"], [
    ["M8", "6.42", "−1.88", "1.127", "Carina-Sagittarius", "WISE W3, 33′ × 33′"],
    ["SH2-252", "190.27", "1.00", "2.10", "Perseus", "Spitzer MIPS, 40′ × 40′"],
    ["M42", "209.28", "−18.82", "0.42", "Orion Spur", "Spitzer IRAC4, 30′ × 30′"],
], [2.2, 2.3, 2.3, 2.4, 3.4, 4.0])
note("Adding your own region:", "copy one of the entries in `source_data_files.py`, give it a new name, "
     "and change the values and file paths. `main.py` picks it up on the next run. You don't need to "
     "change `main.py` itself.")
P(f"Lines {line_of('all_sources_class1 = []')}–{line_of('w2_w3_unclassified = []')} create empty lists. They collect results from every region as the loop runs, so the "
  "regions can be plotted together and compared at the end.")

# ---------------------------------------------------------------------
H("Step 1: Read the WISE catalogue", 1)
lines_tag(step_lines("1"))
P("The loop starts by reading the details of the current region from its dictionary entry "
  "(coordinates, distance, file names and ionizing stars). It then reads the catalogue you "
  "downloaded from VizieR:")
code("""#STEP 1: READ THE WISE CATALOGUE
original_data = d.read_wise_csv_file(wise_file_path)""")
P("`read_wise_csv_file` skips the first three rows of the CSV file (the header) and turns every "
  "other row into a `SourceObject`. Each source has a position and a magnitude with its error in "
  "seven bands:")
table(["Band", "Wavelength", "Survey", "In the code"], [
    ["J, H, Ks", "1.25, 1.65, 2.17 µm", "2MASS (included in AllWISE)", "`Jmag`, `Hmag`, `Kmag`"],
    ["W1", "3.4 µm", "WISE", "`W1mag`, `eW1mag`"],
    ["W2", "4.6 µm", "WISE", "`W2mag`, `eW2mag`"],
    ["W3", "12 µm", "WISE", "`W3mag`, `eW3mag`"],
    ["W4", "22 µm", "WISE", "`W4mag`, `eW4mag`"],
], [2.4, 3.8, 5.2, 5.2])
P("A blank value in the file becomes `nan` (not a number). Every source also gets "
  "`marker = 0`, which is replaced later by its class.")
P("**M8:** 6,641 sources are read.")

# ---------------------------------------------------------------------
H("Step 2: Remove sources with large errors", 1)
lines_tag(step_lines("2"))
code("""#STEP 2: REMOVE SOURCES WITH LARGE ERRORS
wise_data = d.check_wise_photometric_errors(original_data)""")
P("Only sources with an error smaller than 0.2 magnitudes in W1, W2 and W3 are kept. Colours made "
  "from badly measured magnitudes would put sources in the wrong class.")
P("**M8:** 6,641 → 3,767 sources remain.")

# ---------------------------------------------------------------------
H("Step 3: Classify the sources", 1)
lines_tag(step_lines("3"))
P("This is the main step of the workshop. Young stars are surrounded by dust that glows in the "
  "infrared, so they look *redder* (brighter at long wavelengths) than ordinary stars. The amount of "
  "extra infrared light tells us how far a star has evolved:")
bullets([
    "**Class I**: a very young protostar still buried in its envelope of gas and dust. Very red.",
    "**Class II**: the envelope has gone, but a dusty disk is left. Moderately red.",
    "**Transition disk**: the inner part of the disk has cleared, so the star only shows "
    "extra light at the longest wavelengths (W4).",
])
P("The cuts are based on the WISE colour scheme of Koenig et al. (2012) and Koenig & Leisawitz (2014). "
  "A *colour* is the difference between two magnitudes, for example W1 − W2.")

H("3a. Work out the σ values", 2)
lines_tag(step_lines("3a"))
P("The errors of every remaining source are put into lists, and three spreads are calculated:")
code("""#STEP 3a: WORK OUT THE σ VALUES
...
sigma1 = d.get_standard_deviations_wise(ew1_list, ew2_list)   # W1 and W2 errors
sigma2 = d.get_standard_deviations_wise(ew2_list, ew3_list)   # W2 and W3 errors
sigma3 = d.get_standard_deviations_wise(ek_list,  ew1_list)   # K and W1 errors""")
P("Each σ is the standard deviation of the difference between the two error lists. `sigma1` and "
  "`sigma3` are used in the extra Class I and Class II tests in step 3b. `sigma2` is written to the "
  "log but not used.")
P("**M8:** σ1 = 0.020, σ2 = 0.056, σ3 = 0.151.")

H("3b. The decision tree", 2)
lines_tag(step_lines("3b"))
P("Each source goes through the tests below **in order**, and stops at the first one it passes. "
  "The order is important. Galaxies, active galactic nuclei (AGN), shocked gas and PAH emission "
  "from the cloud can have the same red colours as young stars, so they are removed first. Only "
  "what is left can become a YSO.")
table(["Order", "Marker", "Class", "Test in the code"], [
    ["1", "0", "Rejected", "Error > 0.2 in any of W1, W2, W3 or W4"],
    ["2", "1", "Extragalactic (star-forming galaxy)",
     "W1−W2 < 0.46(W2−W3−1.7), W1−W2 > −0.06(W2−W3−4.67), W1−W2 < −(W2−W3−5.1), "
     "W1−W2 > 0.48(W2−W3−4.1), W2 > 12 and W2−W3 > 2.3"],
    ["3", "2", "AGN", "W2 > 1.9(W2−W3+3.16), W2 > −1.4(W2−W3−11.93) and W2 > 13.5"],
    ["4", "3", "AGN", "W1 > 1.9(W2−W3+2.55) and W1 > 14"],
    ["5", "4", "Shock emission", "W1−W2 > 1 and W2−W3 < 2"],
    ["6", "5", "PAH emission", "(W1−W2 < 1 and W2−W3 > 4.9) or (W1−W2 < 0.25 and W2−W3 > 4.75)"],
    ["7", "60", "**Class I**", "W1−W2 > 1 and W2−W3 > 2"],
    ["8", "70", "**Class II**", "W1−W2 − √(eW1² + eW2²) > 0.25 and W2−W3 − √(eW2² + eW3²) > 1"],
    ["9", "71", "**Extra Class II** (uses K)",
     "W1−W2 − σ1 > 0.101, K−W1 − σ3 > 0, K−W1 − σ3 > −2.857(W1−W2−0.101) + 1.05 and W1 < 13.8"],
    ["10", "73", "**Extra Class I**", "Passed test 9 and K−W1 − σ3 > −2.857(W1−W2−0.401) + 1.9"],
    ["11", "72", "**Transition disk**", "Passed test 9 but not test 10, errors in W1, W2 and W4 < 0.2, "
     "W2−W4 > 2.5 and W1 < 14"],
    ["12", "998", "Excess blue", "Passed test 9 but not test 10, no usable W4 error, and "
     "W1−W4 < 4 − 1.7(W3−W4) + 4.3"],
    ["13", "999", "**Unclassified YSO**", "As test 12, but fails the W1−W4 test"],
], [1.3, 1.5, 4.0, 9.8], size=9)
P("Some points to notice in the code:")
bullets([
    "Tests 9–13 are nested inside each other. A source only reaches the transition disk test if it "
    "has already passed the extra Class II test (9) and failed the extra Class I test (10). If it "
    "fails the transition disk test it keeps marker 71 and stays an extra Class II source.",
    "Tests 12 and 13 are only reached when the W4 error is not smaller than 0.2. Sources with an error "
    "above 0.2 were rejected at test 1, so in practice these are sources with no W4 error in the "
    "catalogue.",
    "A source that reaches test 9 and fails it is not given a class. It keeps `marker = 0` and "
    "is not counted.",
])

H("3c. Sort the sources into lists", 2)
lines_tag(step_lines("3c"))
P("After the tests, each source is added to the list that matches its marker "
  "(`class1_list`, `class2_list`, `transition_disk_list` and so on), and the length of every list "
  "is written to the log.")
table(["List", "M8", "SH2-252", "M42"], [
    ["Sources read", "6,641", "5,930", "2,527"],
    ["After the error filter", "3,767", "2,352", "1,431"],
    ["Extragalactic", "3", "230", "13"],
    ["AGN", "0", "195", "25"],
    ["Shock", "13", "4", "3"],
    ["PAH", "443", "752", "733"],
    ["Class I", "38", "116", "169"],
    ["Class II", "269", "157", "292"],
    ["Extra Class II", "10", "0", "1"],
    ["Extra Class I", "0", "1", "2"],
    ["Transition disk", "122", "13", "5"],
    ["Excess blue", "16", "0", "0"],
], [6.0, 3.4, 3.4, 3.4])

# ---------------------------------------------------------------------
H("Step 4: Final classes and percentages", 1)
lines_tag(step_lines("4"))
code("""#STEP 4: FINAL CLASSES AND PERCENTAGES
class1_final = class1_list + additional_class1_list
class2_final = class2_list + additional_class2_list

total_ysos = len(class1_final) + len(class2_final) + len(transition_disk_list) + len(unclassified_list)""")
P("The extra Class I and Class II sources are added to the main lists. The total number of YSOs "
  "counts Class I, Class II, transition disks and unclassified YSOs. Excess blue sources are not "
  "counted. The percentage of each class is its count divided by `total_ysos`.")
table(["Region", "Total YSOs", "Class I", "Class II", "Transition disks", "Unclassified"], [
    ["M8", "455", "38 (8.35%)", "279 (61.32%)", "122 (26.81%)", "16 (3.52%)"],
    ["SH2-252", "287", "117 (40.77%)", "157 (54.70%)", "13 (4.53%)", "0 (0.00%)"],
    ["M42", "470", "171 (36.38%)", "293 (62.34%)", "5 (1.06%)", "1 (0.21%)"],
], [2.2, 2.1, 2.9, 3.0, 3.3, 3.1])
P("Note that M8's 16 unclassified YSOs are not the same sources as its 16 excess blue sources. "
  "The two counts happen to be equal.")

# ---------------------------------------------------------------------
H("Step 5: Colour diagrams for each region", 1)
lines_tag(step_lines("5"))
P("For every YSO with a valid J and H magnitude, the script stores J, J − H, W1 − W2 and W2 − W3. "
  "These lists keep growing across all regions and are used for the combined plots in step 11. "
  "Two plots are then made for the current region:")
table(["Plot", "Saved as"], [
    ["W1 − W2 against W2 − W3", "`W1_W2_vs_W2_W3_Images/w1_w2_vs_w2_w3_<region>.png`"],
    ["J against J − H", "`J_vs_J-H_Images/j_vs_j_h_<region>.png`"],
], [3.8, 12.8])
P("Both plots show the YSOs on top of all the sources.")
figure("W1_W2_vs_W2_W3_Images/w1_w2_vs_w2_w3_M8.png", 12.5,
       "W1 − W2 against W2 − W3 for M8. Grey points are all sources that passed the error filter. "
       "Class I YSOs sit at the top (W1 − W2 > 1), Class II below them, and transition disks "
       "have small W1 − W2 because their inner disk has cleared.")
figure("J_vs_J-H_Images/j_vs_j_h_M8.png", 12.5,
       "J against J − H for M8. Dust along the line of sight makes stars both fainter and redder, "
       "so the YSOs spread down and to the right of the main group of stars.")

# ---------------------------------------------------------------------
H("Step 6: Distance from the Galactic centre", 1)
lines_tag(step_lines("6"))
P("The galactocentric distance R is worked out from the Sun's distance to the Galactic centre "
  "(R☉ = 8.34 kpc), the distance d to the region, and its Galactic longitude l and latitude b:")
code("R = √( R☉² + (d·cos b)² − 2·R☉·d·cos b·cos l )")
P("This is the cosine rule. The angles are first changed from degrees to radians with "
  "`math.radians`.")
table(["Region", "R (kpc)"], [
    ["M8", "7.22"],
    ["M42", "8.69"],
    ["SH2-252", "10.41"],
], [4.0, 3.0])
P("M8 lies towards the Galactic centre (l ≈ 6°), so it is closer to the centre than the Sun is. "
  "SH2-252 and M42 lie towards the anticentre (l ≈ 190° and 209°), so they are further out.")

# ---------------------------------------------------------------------
H("Step 7: Write the log and keep the counts", 1)
lines_tag(step_lines("7"))
P("A summary of the region is written to the screen and the log file: the number of sources, the "
  "number and percentage of YSOs in each class, and R. The counts of Class I, Class II and "
  "transition disks, the longitude, the name and R are then added to the `all_sources_…` lists, "
  "which are compared in step 12.")
P("Each message in the log starts with the number of the step that wrote it, for example "
  "`2: Length of Original list after checking photometric errors: 3767`.")

# ---------------------------------------------------------------------
H("Step 8: Plot the YSOs on the sky image", 1)
lines_tag(step_lines("8"))
code("""#STEP 8: PLOT THE YSOS ON THE SKY IMAGE
plots.plot_to_grey_image(grey_fits_file, grey_png_file, output_file, class1_final, ...)""")
P("The YSOs are drawn on top of the FITS image you saved from DS9 in Part 1. This shows where the "
  "young stars are compared with the gas and dust of the H II region.")
table(["Symbol", "Meaning"], [
    ["Magenta square", "Class I"],
    ["Green circle", "Class II"],
    ["Blue triangle", "Transition disk"],
    ["Purple diamond", "Unclassified YSO"],
    ["Numbered yellow star", "Ionizing star, from `ionizing_stars_names` in `source_data_files.py`"],
], [4.6, 12.0])
P("The image is saved to the path in `output_file`, for example `M8/m8-Final_Heat.png`.")
figure("M8/m8-Final_Heat.png", 12.0,
       "YSOs in M8 on the WISE W3 image. The ionizing stars are 1: M8E-IR, 2: HD 165052, "
       "3: 9 Sagittarii and 4: Herschel 36.")

# ---------------------------------------------------------------------
H("Step 9: Save the YSOs to a CSV file", 1)
lines_tag(step_lines("9"))
P("`data_notes.save_class_sources_to_csv` writes every YSO in the region to one CSV file, for example "
  "`M8/m8_class_sources.csv`. The first line names the H II region. After that there is one row per "
  "YSO with its number, RA, Dec, class, and all its magnitudes and errors. You can open this file "
  "in Excel, or use it as a source list in DS9.")

# ---------------------------------------------------------------------
H("Step 10: Add a row to the summary spreadsheet", 1)
lines_tag(step_lines("10"))
P("The ionizing stars are first joined into one piece of text in the form "
  "`<name:spectral type,RA,Dec>`, separated by semicolons. Then a dictionary called `results` is "
  "built. Each key becomes a column in the spreadsheet:")
bullets([
    "**Region details:** name, Galactic longitude and latitude, centre RA and Dec, image size, "
    "V_LSR, adopted distance, galactocentric distance and spiral arm",
    "**Counts:** total sources, total YSOs, and the count and percentage of Class I, Class II, "
    "transition disks and unclassified YSOs",
    "**Contaminants:** extragalactic, AGN, shock, PAH and excess blue counts",
    "**Ionizing stars:** the text described above, and their Gaia distances",
])
code("save_source_info.log_source_to_excel(results, excel_path=excel_path)")
P("This adds the row to `Table/all_sources_yso_classes_all.xlsx`. If a row with the same "
  "`SourceName` is already there, it is replaced.")
P("This is the end of the loop. The script now goes back to step 1 with the next region.")

# ---------------------------------------------------------------------
H("Step 11: Colour diagrams for all regions", 1)
lines_tag(step_lines("11"))
P("Once every region has been done, the J and colour lists from step 5 hold the YSOs of all three "
  "regions. Two combined plots are made:")
bullets([
    "`J_vs_J-H_Images/j_vs_j_h_all_sources.png`",
    "`W1_W2_vs_W2_W3_Images/w1_w2_vs_w2_w3_all_sources.png`",
])

# ---------------------------------------------------------------------
H("Step 12: Compare the regions", 1)
lines_tag(step_lines("12"))
code("""#STEP 12: COMPARE THE REGIONS
compare.fractions_of_classes(all_sources_class1, all_sources_class2, all_sources_td, ...)""")
P("Two numbers are worked out for each region. They show how far its star formation has evolved:")
bullets([
    "**Evolutionary ratio** N(Class II) / N(Class I): the number of Class II YSOs divided by the number of Class I "
    "YSOs. A higher value means an older population.",
    "**Transition disk fraction** N(TD) / (N(Class II) + N(TD)): the share of disks that have started to clear.",
])
P("The error bars are √N counting errors. If a region has no Class I YSOs, its ratio is left as "
  "`nan` so that it does not get matched with the wrong region. Five plots are saved to the "
  "`Metrics` folder:")
table(["File", "Plot"], [
    ["`EvolutionOfTransitionDisks.png`", "Transition disk fraction against evolutionary ratio"],
    ["`RatioOfClasses.png`", "Evolutionary ratio against Galactic longitude"],
    ["`TransitionDiskFractions.png`", "Transition disk fraction against Galactic longitude"],
    ["`TransitionDiskFractions_Distance.png`", "Transition disk fraction against galactocentric distance"],
    ["`Classes_Distance.png`", "Evolutionary ratio against galactocentric distance"],
], [7.2, 9.4])
P("These are the five windows that open on screen. Close each one to let the script carry on.")
figure("Metrics/RatioOfClasses.png", 15.5,
       "Evolutionary ratio N(Class II) / N(Class I) against Galactic longitude. The vertical lines mark the "
       "Galactic quadrants at 90°, 180° and 270°. M8 (left) has about 7 Class II YSOs for "
       "every Class I YSO, while SH2-252 and M42 have fewer than 2.")
note("Be careful:", "with only three regions, a second-degree trendline always passes exactly through "
     "all three points, so it can't show a real trend yet. You need more regions before the "
     "trendlines mean anything.")

# ---------------------------------------------------------------------
H("Step 13: Trends from the spreadsheet", 1)
lines_tag(step_lines("13"))
P("The last three plots read the summary spreadsheet from step 10 and plot the percentage of each "
  "YSO class against:")
bullets([
    "Galactic latitude",
    "Galactic longitude (0–360°)",
    "Galactocentric distance, with the region names next to the points. This file name ends in "
    "`_with_names`.",
])
P("They are saved to the `Trends` folder.")
figure("Trends/scatter_yso_percentage_vs_galactocentric_distance__deg1_all_with_error_with_names.png", 15.5,
       "Percentage of each YSO class against galactocentric distance.")

# ---------------------------------------------------------------------
H("Where to find the results", 1)
table(["Folder or file", "Contents", "Made in step"], [
    ["`logs/`", "A log file for each run, with every count from steps 1–7", "0, 1–7"],
    ["`M8/`, `sh2-252/`, `m42/`", "The sky map with YSOs (`*-Final_Heat.png`) and the YSO list (`*_class_sources.csv`)", "8, 9"],
    ["`W1_W2_vs_W2_W3_Images/`", "W1 − W2 against W2 − W3 for each region and for all regions", "5, 11"],
    ["`J_vs_J-H_Images/`", "J against J − H for each region and for all regions", "5, 11"],
    ["`Table/all_sources_yso_classes_all.xlsx`", "One row of results per region", "10"],
    ["`Metrics/`", "Evolutionary ratio and transition disk fraction plots", "12"],
    ["`Trends/`", "YSO percentages against latitude, longitude and galactocentric distance", "13"],
], [5.6, 8.6, 2.4])

# ---------------------------------------------------------------------
H("Questions to explore", 1)
bullets([
    "M8 has far more transition disks (27%) than SH2-252 (5%) or M42 (1%). What could explain "
    "this? Look at where the transition disks sit on the M8 sky map.",
    "SH2-252 has 230 extragalactic sources and 195 AGN, while M8 has 3 and 0. Its Galactic latitude "
    "is close to M8's, so latitude alone does not explain it. What else differs between the two "
    "regions and their catalogues?",
    "Change the error limit in `check_wise_photometric_errors` (in `definitions.py`) from 0.2 to "
    "0.1 and run the script again. How do the counts in each class change?",
    "Add a fourth region to `source_data_files.py`, following Part 1 to download its data. Does it "
    "follow the same trend with galactocentric distance?",
], numbered=True)

# ---------------------------------------------------------------------
H("Troubleshooting", 1)
table(["Problem", "What to do"], [
    ["*FileNotFoundError*", "Run the script from the folder that contains `main.py`, and check the "
     "file paths in `source_data_files.py`."],
    ["*ModuleNotFoundError*", "Run `pip install -r requirements.txt` again, using the same Python you "
     "run `main.py` with."],
    ["The script seems to stop near the end", "A plot window is open. Close it to let the script carry on."],
    ["*ZeroDivisionError* in step 4", "A region has no YSOs at all, so `total_ysos` is 0. Check its "
     "CSV file and the error filter."],
    ["A new region's CSV gives wrong numbers", "The file must have the same columns in the same "
     "order as the workshop CSV files, with three header rows (see Part 1)."],
], [5.2, 11.4])

H("References", 3)
P("Koenig, X. P., Leisawitz, D. T., Benford, D. J., et al. 2012, ApJ, 744, 130")
P("Koenig, X. P. & Leisawitz, D. T. 2014, ApJ, 791, 131")

zoom = doc.settings.element.find(qn("w:zoom"))
if zoom is not None:
    zoom.set(qn("w:percent"), "100")
doc.save(OUT)
print("saved", OUT)
