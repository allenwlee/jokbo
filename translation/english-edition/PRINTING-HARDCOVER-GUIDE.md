# Hardcover Printing & Right-to-Left Press Export Guide

This guide documents how to prepare a translated East Asian genealogy (*jokbo*) PDF for short-run physical hardcover printing (e.g., 5–20 copies delivered to separate US addresses), including bleed-through cleanup, hardcover board-wrap bleed dimensions, and achieving **physical Right-to-Left (R→L) binding** on standard Left-to-Right US book printers.

## 1. Pre-Press Scan Cleanup (Removing Reverse-Page Bleed-Through)

Scanned 20th-century genealogy books printed on thin paper often show faint reverse-page ghosting (5–10% gray show-through) and uneven scanner tint. On a digital or offset press, non-white backgrounds cause the press to lay down a faint halftone dot pattern across the page, making text look muddy.

Before generating press PDFs:
- **Lift non-photo paper pixels to pure `#ffffff`:** Apply a smooth white-point normalization (e.g., white point `216 / 255`, black point `18 / 255`, converted to neutral grayscale on non-photo areas) so borders, tier rules, page numbers, and cover calligraphy print as crisp black on pure white, letting the **physical book paper** provide the warm ivory tone.
- **Mask color photographs:** Protect archival color photo bounding boxes so photographs retain 100% original RGB color.
- **Preserve vector text:** Slice 2-up facing spreads into single portrait pages using PDF vector placement (`PyMuPDF` `show_pdf_page`) rather than rasterizing pages to images, keeping all translated Latin, Hangul, and Hanja text infinitely sharp at any print DPI.

## 2. Choosing a Short-Run US Book Printer (10-Copy Scale)

Consumer photo-book sites (such as Shutterfly or Mixbook) generally cap hardcover page counts below 150 pages or lack direct multi-page PDF upload. Dedicated short-run book printers work much better for 150+ page PDFs:

- **Mixam (`mixam.com`) — Best overall value & native split-shipping:** Strong short-run pricing for 10 copies, accepts vector PDFs, and supports **multi-address split shipping** via CSV upload in a single checkout.
- **Edition One (`editiononebooks.com`) — Boutique / heirloom quality:** Genuine cloth/linen hardcovers, gold foil stamping, and Smyth-sewn lay-flat binding (higher per-copy cost).
- **Lulu (`lulu.com` / `developers.lulu.com`) — Best REST API for automation:** Instant developer API keys, free sandbox preflight, dynamic `/cover-dimensions/` and `/print-job-cost-calculations/` endpoints, and programmatic per-address order creation.
- **Blurb (`blurb.com`) — Photo-heavy lay-flat option:** 10-copy volume discount, but strictly one shipping address per order.

### Recommended Mixam Hardcover Spec
- **Product:** Hardcover Books (Casebound) — or Perfect Bound Paperback for lowest cost (~40–50% cheaper).
- **Trim Size:** **Letter Portrait (`8.5" × 11"`)** — matches the portrait geometry of traditional genealogy pages while keeping small multi-script text legible (`7" × 10"` is the smallest recommended alternative).
- **Interior Page Count:** Must be a **multiple of 4** for hardcovers (e.g., 77 two-page spreads = 154 single pages → pad with trailing blank pages to **`156` interior pages**).
- **Interior Color:** **Color** (if preserving colored accents and archival photos) or **Black & White** (cuts interior cost by ~30–50% while keeping a full-color cover).
- **Paper Stock:** **80 lb–100 lb Uncoated** (or Matte; avoid Gloss).
- **Cover Finish:** **Matte Lamination** (or Soft-Touch Matte).
- **Endpapers:** Cream (classic archival) or Black/Navy (matches dark cloth covers).

## 3. Exact Press Dimensions & Hardcover Wrap Bleed

Interior pages and hardcover boards require **different** bleed sizes on Mixam:

| Asset | Trim Size | Required Bleed | Final PDF Canvas |
|---|---|---|---|
| **Interior (single pages)** | `8.50" × 11.00"` | `0.125"` on all 4 sides | **`8.75" × 11.25"`** |
| **Hardcover Front Cover** | `8.50" × 11.00"` | **`0.80"`** board wrap-around | **`10.10" × 12.60"`** |
| **Hardcover Back Cover** | `8.50" × 11.00"` | **`0.80"`** board wrap-around | **`10.10" × 12.60"`** |
| **Hardcover Spine** | `spine_w × 11.00"` (e.g. `0.58"`) | **`0.80"`** top & bottom | **`0.58" × 12.60"`** |

> **Why `0.80"` on hardcovers?** Hardcover sheet stock physically folds `0.80"` around the rigid cardboard cover boards on the top, bottom, and outer edges. Extend the solid cover background across the entire `10.10" × 12.60"` canvas and keep decorative borders and titles inset at least `0.50"` inside the `8.5" × 11"` trim box (`>= 1.30"` from the PDF canvas edge).

## 4. Achieving Physical Right-to-Left (R→L) Binding on a Standard L→R Printer

Traditional East Asian genealogy books open **Right-to-Left** (spine on the right when closed; pages turn right-to-left). If a printer’s order flow only offers standard Left-to-Right binding, you can produce an exact physical R→L book with two deterministic steps:

1. **Reorder the 156-page single-page interior PDF (reverse spread order while keeping facing pairs intact):**
   - In standard L→R binding, `M1` is the first single page (right recto), every subsequent pair `(M_even, M_odd)` forms a facing spread (`M_even` on the **Left**, `M_odd` on the **Right**), and `M156` is the final single page (left verso).
   - When you flip the finished book so the spine is on the **right**:
     - **`M156`** becomes the **very first interior page** (Left, inside the R→L front cover) → place your **Edition Title Page** here.
     - **`(M154 [L], M155 [R])`** becomes the first full opening → place **Foreword Pt. 1** on `M154` (Left) and **Blank** on `M155` (Right).
     - **`(M152 [L], M153 [R])`** → **Technical Notes Pt. 1** on `M152` (Left) and **Foreword Pt. 2** on `M153` (Right).
     - **`(M150 [L], M151 [R])`** → **Blank** on `M150` (Left) and **Technical Notes Pt. 2** on `M151` (Right).
     - **Every genealogy spread `k` from `72` down to `1`:** keep **`M_even = Left half`** and **`M_odd = Right half`** so every 2-page chart faces identically to the original book, with generation rails staying on the outer right edge.
     - **`(M4 [L], M5 [R])`** → Endnotes Appendix; **`M1–M3`** → trailing blank pages at the very back of the R→L book.
2. **Swap the Front and Back Cover upload slots:**
   - Upload your **Front Cover PDF** into the printer’s **Back Cover** slot (becomes the physical R→L Front Cover).
   - Upload your **Back Cover PDF** into the printer’s **Front Cover** slot (becomes the physical R→L Back Cover).
   - Upload the **Spine PDF** into the **Spine** slot unchanged.

## 5. Multi-Address Split Shipping CSV (Mixam US)

Mixam’s checkout supports multi-address delivery via CSV upload using their 13-column template:

```csv
First Name,Last Name,Address Line 1,Address Line 2,Address Line 3,City,State,Zip Code,Country,Phone Number,Company,Instructions,Email
```

Practical formatting gotchas verified against Mixam’s importer:
- **Where split shipping lives in Mixam’s UI:** Create a free pending (unpaid) order first (`Add to Cart` → `Continue`), then open the **`Details`** tab (not Checkout). After saving your billing address and 1st delivery address, reduce the copy count on the 1st address so unallocated copies remain, then click **`Add another delivery address`** to add additional destinations (up to 20 directly in `Details`).
- **Strip the trailing newline at EOF:** Mixam’s CSV parser flags a trailing `\n` at the end of the file as an invalid empty row at the bottom. Use plain Unix `\n` between rows and end the file immediately after the final character of the last row.
- **US domestic addresses only in US split-ship:** Keep all rows `Country = US` (route overseas copies to a US recipient address or assign extra quantity to one US address).
- **Clean street suffixes:** Avoid trailing periods on street abbreviations (e.g., `Ave` rather than `Ave.`).

## 6. Running the Press Exporter

```bash
python3 translation/english-edition/export_mixam_press.py
```

Outputs are written to the git-ignored `translation/english-edition/output.local/` directory (`Mixam_Interior_156p_8.5x11_RTL.pdf`, `Mixam_Front_Cover_8.5x11.pdf`, `Mixam_Back_Cover_8.5x11.pdf`, `Mixam_Spine_0.58x11.pdf`, and `Mixam_Spine_0.58x11.png`).
