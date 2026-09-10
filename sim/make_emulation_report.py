from __future__ import annotations

from pathlib import Path
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "PrimeFramework_Compute_Architecture_Emulation_Report.docx"


NAVY = "10243E"
BLUE = "1F4E79"
GOLD = "C9962B"
PALE = "EAF2F8"
GREEN = "E2F0D9"
RED = "FCE4D6"
GRAY = "5B6573"


def shade(cell, fill: str):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def borders(cell, color: str = "D9E2F3"):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    border = tc_pr.first_child_found_in("w:tcBorders")
    if border is None:
        border = OxmlElement("w:tcBorders")
        tc_pr.append(border)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = "w:" + edge
        node = border.find(qn(tag))
        if node is None:
            node = OxmlElement(tag)
            border.append(node)
        node.set(qn("w:val"), "single")
        node.set(qn("w:sz"), "4")
        node.set(qn("w:space"), "0")
        node.set(qn("w:color"), color)


def set_cell(cell, text: str, bold: bool = False, color: str = "1F2937"):
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(text)
    r.bold = bold
    r.font.name = "Aptos"
    r.font.size = Pt(9)
    r.font.color.rgb = RGBColor.from_string(color)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    borders(cell)


def table(doc, headers, rows, widths=None, header_fill=BLUE):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.style = "Table Grid"
    for i, h in enumerate(headers):
        set_cell(t.rows[0].cells[i], h, bold=True, color="FFFFFF")
        shade(t.rows[0].cells[i], header_fill)
    for ridx, row in enumerate(rows):
        cells = t.add_row().cells
        for i, value in enumerate(row):
            set_cell(cells[i], str(value))
            if ridx % 2 == 0:
                shade(cells[i], "F7FAFC")
    if widths:
        for row in t.rows:
            for cell, width in zip(row.cells, widths):
                cell.width = Inches(width)
    doc.add_paragraph().paragraph_format.space_after = Pt(1)
    return t


def bullet(doc, text, level=0):
    p = doc.add_paragraph(style="List Bullet" if level == 0 else "List Bullet 2")
    p.paragraph_format.space_after = Pt(2)
    p.add_run(text)
    return p


def note(doc, label, text, fill=PALE):
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = t.cell(0, 0)
    shade(c, fill)
    borders(c, "B7C9E2")
    p = c.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(label + "  ")
    r.bold = True
    r.font.color.rgb = RGBColor.from_string(BLUE)
    p.add_run(text)
    doc.add_paragraph().paragraph_format.space_after = Pt(1)


def heading(doc, text, level=1):
    p = doc.add_heading(text, level=level)
    p.paragraph_format.keep_with_next = True
    return p


def main():
    doc = Document()
    sec = doc.sections[0]
    sec.top_margin = Inches(0.7)
    sec.bottom_margin = Inches(0.65)
    sec.left_margin = Inches(0.8)
    sec.right_margin = Inches(0.8)

    styles = doc.styles
    styles["Normal"].font.name = "Aptos"
    styles["Normal"].font.size = Pt(10)
    styles["Normal"].font.color.rgb = RGBColor.from_string("1F2937")
    for name, size, color in (("Title", 27, NAVY), ("Heading 1", 17, BLUE),
                              ("Heading 2", 12, BLUE), ("Heading 3", 10, GOLD)):
        styles[name].font.name = "Aptos Display"
        styles[name].font.size = Pt(size)
        styles[name].font.color.rgb = RGBColor.from_string(color)

    # Cover
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(45)
    r = p.add_run("PRIME FRAMEWORK")
    r.bold = True; r.font.size = Pt(13); r.font.color.rgb = RGBColor.from_string(GOLD)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Compute Architecture Emulation")
    r.bold = True; r.font.size = Pt(27); r.font.color.rgb = RGBColor.from_string(NAVY)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Carrier RTL, Exact Golden Seam, and the Single-Plate Radius-3 Fold Proof")
    r.italic = True; r.font.size = Pt(13); r.font.color.rgb = RGBColor.from_string(GRAY)
    doc.add_paragraph()
    note(doc, "REPORT STATUS", "Built and run on 12 August 2026. Verified digital results are separated from modeled and measured reference results.", GREEN)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run("Compute Model / Architecture / Emulation\n").bold = True
    p.add_run("Free toolchain: Verilator · cocotb · Icarus · Yosys · GTKWave")
    doc.add_page_break()

    heading(doc, "1. Executive Summary")
    doc.add_paragraph(
        "A free, reproducible hardware-emulation layer has been added beneath the existing Prime Framework mathematics. "
        "The first layer is a complete 120-node carrier group implemented as synthesizable SystemVerilog. The second is "
        "the exact golden-ring seam transform used to hand state between scales. A bounded single-plate radius-3 logical "
        "fold proof has also been run to test whether repeated outer structure can be represented compactly."
    )
    doc.add_paragraph(
        "The result is not a fabricated chip and does not measure silicon frequency, power, or area. It does establish a "
        "reviewable path from the cold carrier geometry and integer mathematics into clocked hardware logic, with exact "
        "invariants tested at the boundary."
    )
    table(doc, ["Layer", "What was built", "Status"], [
        ["Carrier tick", "120 seven-bit node registrations; exact C(q)=g₅·q·g₆ permutation", "VERIFIED RTL"],
        ["Holonomy", "Four 30-tick loops; antipodal fold at 15; return at 30", "VERIFIED RTL"],
        ["Golden seam", "Conjugate + φ² scale, with exact inverse", "VERIFIED RTL"],
        ["Single-plate radius 3", "6 full slots + 3 folded logical buckets; 1,728 descendants", "SYMMETRIC CASE VERIFIED"],
        ["Physical performance", "Foundry timing, watts, area, thermal behavior", "NOT YET MEASURED"],
    ], widths=[1.35, 4.4, 1.45])

    heading(doc, "2. Architecture Under Test")
    doc.add_paragraph(
        "The carrier is the 120-vertex binary icosahedral group (the 600-cell). In the hardware model, each node carries "
        "a seven-bit registration state: six radial bits and one fold/sign bit. The state word for one complete group is "
        "therefore 120 × 7 = 840 bits. The RTL tick is a fixed wiring permutation generated from the existing exact carrier "
        "generator; all nodes update concurrently on one clock edge."
    )
    table(doc, ["Quantity", "Value", "Meaning"], [
        ["Carrier nodes", "120", "One complete computational group"],
        ["Node state", "7 bits / 128 states", "Six radial bits + fold/sign"],
        ["Group state", "840 bits", "120 node registrations"],
        ["Clock loops", "4 × 30", "Four disjoint 30-step cycles"],
        ["Fold", "tick 15", "Every node reaches its antipode"],
        ["Return", "tick 30", "Every node returns exactly"],
    ], widths=[1.65, 1.5, 4.05])

    heading(doc, "3. Carrier RTL Implementation")
    doc.add_paragraph(
        "generate_carrier.py executes the architecture's existing Lattice_geometry_generator.py in an isolated directory, "
        "extracts the exact 120-entry permutation and antipode map, validates the four 30-cycles, and emits reviewable "
        "SystemVerilog plus a JSON oracle. The generated RTL contains no floating point, no approximate geometry, and no "
        "hand-entered routing table."
    )
    bullet(doc, "One synchronous 840-bit state register.")
    bullet(doc, "One combinational permutation network mapping each source node to its exact destination.")
    bullet(doc, "Load and enable controls; reset to a known zero state.")
    bullet(doc, "Python/cocotb differential test compares the RTL state against the generated oracle after every required phase.")
    note(doc, "VERIFIED", "120/120 one-tick routes match; arbitrary independent seven-bit payloads fold to the antipode at tick 15 and return bit-exactly at tick 30.", GREEN)

    heading(doc, "4. Exact Golden Seam")
    doc.add_paragraph(
        "The seam document defines the boundary of one scale as the twelve shared nodes of the next scale. For one golden "
        "coefficient pair (a,b), representing a + bφ, the forward map is conjugation followed by multiplication by φ². "
        "Using φ² = φ + 1, the map reduces to exact integer operations:"
    )
    note(doc, "FORWARD", "(a,b) → (a, a − b)", PALE)
    note(doc, "INVERSE", "(u,v) → (u, u − v)", PALE)
    doc.add_paragraph(
        "The complete seam is twelve nodes × nine integers = 108 integers. The RTL module currently instantiates one pair "
        "as a parameterized signed integer datapath; the same transform is replicated across the 108-integer interface."
    )
    table(doc, ["Test", "Result"], [
        ["Input range", "a,b ∈ [-8, 8]"],
        ["Cases", "17 × 17 = 289"],
        ["Round trip", "Every case returned bit-for-bit"],
        ["Simulation", "Icarus SystemVerilog"],
        ["Synthesis", "Yosys parses and synthesizes the module"],
    ], widths=[2.0, 5.2])
    note(doc, "MEANING", "The seam is not a lossy send/receive buffer in this model. It is a shared/transformable exact registration boundary.", GREEN)

    heading(doc, "5. Single-Plate Logical Radius-3 Fold")
    doc.add_paragraph(
        "The bounded fold experiment represents a radius-3 tree without allocating all of its outer groups. A full radius-3 "
        "tree contains 1 + 12 + 144 + 1,728 = 1,885 groups, with 1,728 leaves at the third generation. The compact test "
        "uses the requested six full slots and three folded slots; the three folded buckets collectively represent all 1,728 "
        "descendants by multiplicity when the branches are equivalent and coherent."
    )
    table(doc, ["Property", "Result"], [
        ["Full depth-3 leaves", "1,728"],
        ["Logical packing", "6 full slots + 3 folded slots"],
        ["Folded multiplicity", "1,728 represented descendants"],
        ["Symmetric coherent readout", "Exact; returned 1.000000000000"],
        ["Independent phase negative control", "Naive common-value buckets lose detail (expected)"],
    ], widths=[3.0, 4.2])
    doc.add_paragraph(
        "The negative control is important but narrowly scoped: it only shows that a naive common-value bucket cannot preserve "
        "arbitrary independent phase. It does not disprove Prime's intended relational/holonomic fold. The missing layer is "
        "a phase-bearing folded seam that preserves the required relationships while remaining compact."
    )
    note(doc, "CURRENT SCOPE", "The single-plate radius-3 result is a logical symmetric-fold proof, not yet a complete folded RTL implementation.", RED)

    heading(doc, "6. Verification Results")
    table(doc, ["Test surface", "Measured result", "Grade"], [
        ["Carrier RTL simulation", "1,571 simulated ns; all holonomy checks passed", "VERIFIED"],
        ["Carrier synthesis", "840 enabled flip-flops; 1,680 generic mux cells", "GENERIC NETLIST"],
        ["Golden seam RTL", "289/289 exact round trips", "VERIFIED"],
        ["Generated-oracle check", "No carrier-generation drift", "VERIFIED"],
        ["GPU answer control", "CPU and RTX 3060 both found 3,408 roots", "MEASURED"],
    ], widths=[2.25, 3.65, 1.3])
    doc.add_paragraph(
        "The free toolchain is installed and reproducible. make test runs carrier simulation, seam simulation, Verilator lint, "
        "and Yosys synthesis. GTKWave can inspect the emitted waveform."
    )

    heading(doc, "7. Workload Comparison Reference")
    doc.add_paragraph(
        "A separate one-pass cubic-ledger workload was run on the installed RTX 3060 and on the CPU. This is a control "
        "benchmark, not a claim that the current carrier RTL has already implemented the complete ledger compiler."
    )
    table(doc, ["System / model", "4M candidates", "Interpretation"], [
        ["CPU NumPy, one pass", "19.85 ms", "Measured host baseline"],
        ["RTX 3060 kernel only", "0.0502 ms", "Measured; excludes readback/reduction"],
        ["RTX 3060 end-to-end", "3.0592 ms", "Measured; includes readback/reduction"],
        ["Prime radius 1", "3.11 ms", "Modeled topology time"],
        ["Prime radius 2", "0.26 ms", "Modeled topology time"],
        ["Prime radius 3", "0.02 ms", "Modeled topology time"],
    ], widths=[2.45, 1.45, 3.3])
    note(doc, "DISCIPLINE", "The Prime values are architectural projections; only CPU and GPU values are physical measurements on this host. The GPU control matched the CPU answer count exactly.", PALE)

    heading(doc, "8. What the Results Mean")
    bullet(doc, "The carrier's holonomic state transition is implementable as ordinary clocked digital logic.")
    bullet(doc, "The fold and 30-step return are not numerical approximations; they are exact routing invariants in the RTL model.")
    bullet(doc, "The golden seam has an explicit, invertible integer datapath and passes exhaustive bounded round trips.")
    bullet(doc, "The radial architecture has a compact symmetric-fold path, but the full phase-bearing fold remains to be encoded.")
    bullet(doc, "The current evidence supports further engineering; it does not yet establish fabricated-silicon performance.")

    heading(doc, "9. Remaining Work")
    table(doc, ["Priority", "Next layer", "Acceptance test"], [
        ["1", "Phase-bearing folded seam RTL", "Round-trip arbitrary allowed relational state without naive averaging loss"],
        ["2", "Single-plate radius-3 RTL wrapper", "Six full + three folded slots match the logical reference"],
        ["3", "Radial fanout/fanin", "Coherent and classical controls reproduce the documented 12× ratio"],
        ["4", "Compiler/readout integration", "Problem → registration → balance → answer in RTL"],
        ["5", "Physical target", "Open PDK or FPGA timing/area/power report"],
    ], widths=[0.65, 3.0, 3.55])

    heading(doc, "10. Reproduction")
    p = doc.add_paragraph()
    p.add_run("Carrier and seam regression:\n").bold = True
    p.add_run('cd "Compute Model/Architecture/Emulation"\nmake test\n')
    p.add_run("Single-plate logical fold:\n").bold = True
    p.add_run("python3 single_plate_radius3.py\n")
    p.add_run("GPU control benchmark:\n").bold = True
    p.add_run('cd "Compute Model/Compiler"\n/home/user/.cache/prime-gpu/venv/bin/python benchmark_gpu_opencl.py')

    heading(doc, "11. Source and Grading Notes")
    doc.add_paragraph(
        "The carrier oracle is generated from Compute Model/Architecture/Lattice_geometry_generator.py. The golden seam is "
        "derived from Golden_Seam_and_Pipeline.docx and Golden_Node_ALU_and_Tick.docx. Structural geometry and exact integer "
        "round trips are graded VERIFIED. Generic synthesis counts are implementation outputs, not physical measurements. "
        "All clock, area, power, and silicon-cost claims remain estimates until a real FPGA target, open PDK, or fabricated ASIC "
        "is used."
    )
    note(doc, "BOTTOM LINE", "The digital foundation is real and reproducible: exact carrier motion, exact seam return, and a bounded compact radius-3 fold proof. The phase-bearing folded RTL is the next decisive build.", GREEN)

    # Footer
    for section in doc.sections:
        footer = section.footer.paragraphs[0]
        footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
        footer.add_run("Prime Framework · Compute Architecture Emulation · Internal Engineering Report").font.size = Pt(8)
        footer.runs[0].font.color.rgb = RGBColor.from_string(GRAY)

    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()

