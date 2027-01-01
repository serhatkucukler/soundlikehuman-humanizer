# Example 3: product update (English)

The text was invented for this repository. An AI produced the rewrite by applying the rules; your run may not match it word for word.

## Before

In today's fast-paced world, staying organized has never been more important. We're thrilled to announce that version 2.4 of our notes app is here. This isn't just an update, it's a whole new way of thinking about notes.

Search is now faster: in our own tests, a query over 10,000 notes took about 0.3 seconds, down from 1.1. Offline mode may still drop changes if you edit the same note on two devices, underscoring our ongoing commitment to transparency. We're working on a fix. Some older Android phones are not supported yet.

No clutter. No noise. Just your notes. Ultimately, the best tool is the one you actually use.

## After

*The `*` note and the divider lines of the real output are left out here.*

Version 2.4 of our notes app is here.

Search is now faster: in our own tests, a query over 10,000 notes took about 0.3 seconds, down from 1.1. Offline mode may still drop changes if you edit the same note on two devices. We're working on a fix. Some older Android phones are not supported yet.

## Change and Implementation Report

- **Type:** Blog, social media

- **Changes:**

| Before | After | Why |
|---|---|---|
| "We're thrilled to announce that version 2.4 of our notes app is here." | "Version 2.4 of our notes app is here." | Announcement warm-up |
| "on two devices, underscoring our ongoing commitment to transparency" | "on two devices" | Comment tacked onto the end |

- **Rules applied:** 1 false contrast, 2 aphoristic closing, 3 dramatic fragments, 4 warm-up sentence, 7 empty opening, 9 tacked-on comment
- **Deleted:** "In today's fast-paced world, staying organized has never been more important." · "This isn't just an update, it's a whole new way of thinking about notes." · from the last paragraph: "No clutter. No noise. Just your notes. Ultimately, the best tool is the one you actually use."
- **Kept:** 2.4, 10,000, 0.3 and 1.1, "about", "may still", "in our own tests", the Android limitation
- **Check script result:** `TAMAM`
- **Your call:** The whole last paragraph is gone. If "no clutter" refers to a real change in this version, name that change and put it back.
