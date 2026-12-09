# Brief: INS+ does not publish its records (the notice follows the rule of Igor)

Written 2026-12-09 by Zeus (session `mcp-reviewer0`, Fable). For: the INS session. Size: two texts, their tests, one backlog note.

## Owner decision (2026-12-09)

Question to the owner: "INS+ tells clients that recorded calls 'may be published'. Igor promises 'Igor does not publish them; only counts and response times'. Which rule should INS+ have?"
Answer: **"Same as Igor."**

The owner had two other options and did not take them: keep "may be published", or "publish only after a review".

## Why

- Igor (`mcp.gov2.ro`) calls INS+ for its users. Igor promises: "A person may read them to improve the answers. Igor does not publish them." The same call is also in the log of INS+, under a notice that says the opposite.
- An argument can hold what a person typed. Nobody publishes anything from the log today. The notice is wider than the practice.

## What to change

1. `app/services/public_mcp.py`, `LOGGING_NOTICE`. Today:
   "This is a development server: every accepted tool call (arguments and result) is recorded and may be published to improve the answers. The record holds no IP address or client identity, …"
   Proposed:
   "This is a development server: every accepted tool call (arguments and result) is recorded. A person may read the records to improve the answers. INS+ does not publish them; it may publish only counts and response times. The record holds no IP address or client identity, …"
   Keep the rest of the notice. Keep the length limit of the instructions, if the server has one.
2. `app/static/ask.html`, the banner `ask-logging-banner`: "…are recorded (credentials are redacted) and may be published to improve the answers." It is the same promise for the Ask chat log.
   **Flag:** the owner answered about the MCP notice. Zeus proposes the same rule for the Ask banner, so that one server makes one promise. Confirm it with the owner in your session before you change the banner.
3. Each other place that repeats the promise (a Romanian or Hungarian copy of the banner, a privacy page, the docs of `TEMPO_MCP_LOG_CALLS` and `TEMPO_ASK_LOG_CHATS`). Search for it; Zeus found only the two places above and `docs/plans/ask-and-public-mcp/at-03-record.md`.
4. The tests that compare the notice text.

## The older decision

`docs/BACKLOG.md`, item "Publish the dev questions and answers (owner decisions, 2026-10-27)": manual approval, a page on the site. The decision of 2026-12-09 replaces it for the MCP records. Mark the item `[-]` with this reason, or keep the part that the owner still wants for Ask (see the flag in step 2). Do not delete the item.

## Not in this brief

- No change of what the server records, and no deletion of the log.
- Public statistics of INS+ (counts and times). Igor designs them for all the servers (Igor brief 09, part 5).

## Rules

- The deploy of INS+ needs the owner's yes in your session. This brief is a relay, not an approval.
- A client reads the server instructions at connect time. The new notice reaches a client only after the deploy and a reconnect.

## Report back

The commit, the places that you changed, the answer of the owner on the Ask banner, and the state of the deploy. Zeus checks them against git.
