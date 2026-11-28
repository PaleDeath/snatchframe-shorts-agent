# 4. Posting to YouTube Studio

Posting runs through the **Playwright MCP** browser, signed in to the channel. Why not the YouTube Data API:
- An API upload costs 1,600 of the default 10,000 daily quota units (about 6 uploads a day).
- It needs an OAuth app.
- The browser has no quota and also handles thumbnails and copyright checks.

The `studio/*.js` files are Playwright "run code" bodies (`async (page) => {...}`). Run them with the MCP's `browser_run_code` tool by `filename`. Placeholders in `__CAPS__` are filled per Short; edit them or generate them with `studio/mk.py`.

Set your channel once: `sed -i "s/YOUR_CHANNEL_ID/UC.../" studio/*.js`.

## Upload a Short

1. Copy the final into the repo's workspace, e.g. `READY_TO_POST/<id>_FINAL.mp4`. Playwright MCP only uploads files under its workspace.
2. `open_upload.js`: goes to the channel's Shorts page, then **Create → Upload videos**, using role selectors because Studio's IDs change.
3. Click `#select-files-button`, then `browser_file_upload` with the file path.
4. Fill in the details. Either:
   - `python studio/mk.py k04 "<title>" "<desc>" "<Streamer>" <streamer channel url> <full stream url> "#gta6 #kaicenat"` writes `work/post/fill_k04.js`, or
   - copy `studio/fill_example.js`.

   Running it fills the title and description, sets Not made for kids, presses Next three times and returns the Shorts link.
5. Set the visibility:
   - **Public now:** click `tp-yt-paper-radio-button[name=PUBLIC]`, then poll the dialog text until **"Checks complete. No issues found."**, then `#done-button`.
   - **Scheduled:** `schedule.js` with `__DATE__` like `20 Nov 2026` and `__TIME__` like `01:30` from `python pipeline/next_slot.py --take <id>`. It waits for "No issues found" too.
6. Log it in `POSTED.md`: id, title, link, time, check result, campaign submission.
7. Delete the copy in `READY_TO_POST/`.

### Copyright check results

- **"No issues found":** publish.
- **"Copyright-protected content found" / a claim:** open the Claims page. If it covers most of the Short, don't publish; delete the draft (with the owner's OK). **Never "Publish anyway"**: a music claim blocks a Short globally.
- **Checks still running** (4K uploads take 4–30 min): close as a draft, then publish later with `publish_draft_id.js` (`__ID__`) or `publish_drafts.js`, which publishes every draft that passed.

## Thumbnails

Shorts do take custom thumbnails:
1. `set_thumb.js` (`__ID__`) opens the edit page and clicks Thumbnail → Upload file.
2. `browser_file_upload` with the JPG from `pipeline/thumb.py`.
3. `save_thumb.js`. It is **not** auto-saved: navigating away discards it (beforeunload prompt).

## Rescheduling and deleting

- `reschedule.js` (`__ID__`, `__DATE__`, `__TIME__`).
- `delete_video.js` (`__IDS__` = a JSON array). **Permanent:** only with the owner's OK for those exact IDs. A **draft's** confirm button says "Delete draft video" instead of "Delete forever"; tick the checkbox first. Draft rows have no `/video/` link, so find them by title text.

## Traps

- **Studio is a single-page app.** `goto` from one `/video/<id>/edit` page to another can keep the **old** video's editor, so edits land on the wrong video (one reschedule hit the wrong Short this way). Always go `about:blank` → `goto` → `reload`, and check that the page contains `youtube.com/shorts/<ID>` before changing anything.
- **Two dialogs.** Create → Upload can open the upload dialog **on top of** an edit page, giving two title boxes. Scope every selector to `ytcp-uploads-dialog`.
- **Survey iframe.** Remove `#google-hats-survey` if it shows; it eats clicks.
- **Daily upload limit.** A new channel is capped at **10 uploads a day** ("Daily upload limit reached"): a red bar at the bottom of the dialog, and the made-for-kids click fails. Phone verification does **not** lift it. "Increased daily video uploads" is an Advanced feature (Settings → Channel → Feature eligibility: ID or video selfie, or channel history), which the owner must do. Until then, queue finals.
- **Built-in browser panes** in some apps can't upload files. Playwright MCP can.
- **Generating fill scripts:** use `mk.py` or write the file directly. A `sed` replace with `\n` in the description put real newlines inside a JS string and broke the script.

## Timing

- Slots are hourly on the half hour (IST) for volume. Don't hold Shorts back for "peak" times.
- **Campaign Shorts must be submitted within 30 minutes of going public** (docs/06), so post those Public immediately, not scheduled.
- Post while the streamer is still live or right after the moment; the topic is hottest then.
