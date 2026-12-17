# Design Note: Hosting a Private Living Web Edition

This note describes a low-cost architecture for turning a completed, translated genealogy book into a password-protected website where relatives can browse the original pages and add new descendants or family updates — **without ever overwriting the printed book's text**.

## Plain-English Summary

- **Goal:** Let relatives read the full family book on phones, tablets, and desktops, click a blank space on a chart to add a child, spouse, or correction, and attach an optional portrait photo.
- **Core rule:** The printed book's statements stay immutable. Family-submitted updates live in a separate overlay database and display with a distinct badge and attribution (`supplied_by`), so a reader can always tell what the original book said versus what a relative added later.
- **Privacy:** The built site bundle stays strictly out of git and public repositories (quarantined in a git-ignored `*.local/` directory). Every route — HTML, JSON data, spread images, and API endpoints — sits behind edge password middleware, with `X-Robots-Tag: noindex, nofollow`.

## Architecture Overview

| Layer | Role | Notes |
|---|---|---|
| **Static edge hosting** (e.g., Cloudflare Pages) | Serves HTML, JS, CSS, and lazy-loaded spread JPEGs | Split large single-file HTML editions so initial load stays under `~400 KB`. |
| **Edge middleware** (`_middleware.js`) | Enforces password access on every route (`/`, `/data/*`, `/img/*`, `/api/*`) | Separate **family password** (read + submit) and **admin password** (edit, soft-revert, restore, export JSON) stored as server-side secrets; HMAC-SHA256 signed `HttpOnly; Secure; SameSite=Lax` session cookie. |
| **Overlay SQLite database** (e.g., Cloudflare D1) | Stores live family submissions and small portrait thumbnails | Keeps `0` new tables in the canonical local SQLite database until updates are periodically synced back as `source_kind = 'family_testimony'` rows. |

## Overlay Database Schema (2 Tables)

1. **`family_submissions`**
   - `id`, `action`, `target_person_id`, `relation`
   - `display_en`, `hangul`, `hanja`
   - `birth_date`, `birth_lunar`, `death_date`
   - `spouse_en`, `spouse_hangul`, `spouse_hanja`
   - `bio_note`, `residence`, `photo_id`
   - `supplied_by`, `created_at_jst`, `updated_at_jst`, `status`
2. **`family_photos`**
   - `id`, `mime_type`, `bytes`, `uploaded_by`, `created_at_jst`
   - Resize images client-side to `400×400` WebP (`< 80 KB`) and strip EXIF metadata in the browser before upload. This avoids separate object-storage bucket setup while staying well inside small-database limits.

## Interaction Design for Right-to-Left Genealogy Charts

1. **Relationship-first entry popup:**
   - Clicking a blank spot on a chart tier (or an `+ Add / Update` button on mobile) pre-suggests the parent directly above that row while letting the user search any existing person (original or newly added).
   - Step 1 selects the relationship: `Son of`, `Daughter of`, `Spouse of`, or `Update existing person / self`.
   - Step 2 collects the name (English required; Hangul/Hanja optional), dates (solar default + optional lunar toggle), spouse, bio note, residence, optional portrait, and `Submitted by (your name)` (remembered in `localStorage`).
2. **Smart auto-placement and sibling order:**
   - Even if a relative clicks the wrong row or spread, compute `target_gen = parent.gen + 1` and place the entry on the matching tier (following continuation links or rendering a `↓ +N descendants` drawer below the bottom tier).
   - Sort siblings **right-to-left, oldest to youngest** by birth date, automatically shifting younger siblings left when an older sibling is added later.
   - After saving, scroll smoothly to the target spread and briefly highlight the new entry.
3. **Clean cards, rich inspector:**
   - Keep chart cards faithful to the printed book's typography (show only a tiny icon indicating a portrait is attached, and a muted non-red badge for family-supplied updates — in Korean cultural convention, never render personal names in red).
   - Clicking a card opens a detail popup showing the portrait, verbatim original text, attributed family updates, clickable parent/spouse/child links, and a shareable deep link (for example, `#p=N`).
4. **Moderation and rollback:**
   - Immediate live display encourages family participation; an admin-only log supports editing, soft-reverting, restoring, and exporting submissions as JSON, paired with a webhook or email alert whenever a new entry is submitted.

## Minimum Verification Before Sharing With Family

- Unauthenticated requests to `/`, `/data/*`, `/img/*`, and `/api/*` are rejected.
- `X-Robots-Tag: noindex, nofollow` is returned on all responses.
- Unit tests cover auto-placement, continuation routing, right-to-left sibling birth-order sorting, family-vs-admin auth isolation, and portrait size/type validation.
- Both desktop and mobile/tablet viewports (swipe, pinch-zoom, deep links) pass local dev-server testing.
