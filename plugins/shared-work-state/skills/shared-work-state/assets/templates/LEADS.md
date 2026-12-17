# Leads

> How to fill this in: record only leads produced by reviews the user asked for, and their later outcome. `<…>` marks placeholders; the code blocks show the format and are not real leads. If there are none, write only "As of <actual date>, no leads at setup". A new lead starts as "unchecked"; finding something suspicious does not make it "confirmed" or "ruled out". The user rules on it after verification.
> Append only. When a status changes, add a note in the update format below instead of overwriting the old record. If a lead blocks something, say which work it blocks.

## New lead format (reference; append real entries after this)

```markdown
## L-<number> [<issue / question / suggestion>, <blocking / non-blocking>] Status: unchecked (<date>)
Source: <which party, and which user-requested review and scope produced it>
Location: <file, section, entry or evidence link; explain if it cannot be pinned down>
Content: <the potential problem found; do not state guesses as facts>
Why it matters: <possible impact, and which work it blocks, if any>
How to verify: <evidence to look at or steps to run>
Reason: <why it is still unchecked and what information is missing>
```

## Status update format (append after the lead)

```markdown
### L-<original number> status update (<date>)
Status: <confirmed / ruled out / unchecked>
Reason: <the user's ruling and why; if still unchecked, say why>
Evidence: <verification result and source; if there is no evidence, say so explicitly>
```
