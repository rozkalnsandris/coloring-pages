# Fehler melden — reporting a problem with an activity

## Visitor contract

On a detail page, **Fehler melden** or **Report a problem** opens the five original reasons in the visitor's language. Sending is a separate, explicit action. The Pages UI uses the existing same-origin `POST /api/report` endpoint on the two production origins only. Closed builds and other origins disable sending.

- `id` identifies the activity.
- `page` is the currently displayed sheet, starting at 1. The Pages UI accepts the email link's `?id=…&page=2` and uses `?id=…#p2` for sharing the second sheet.
- `reason` is one of `print`, `image`, `craft`, `wrong` or `other`.
- Only **Anderer Fehler** or **Another problem** shows an optional note. The client includes `text` only for `other` and only when the trimmed note is nonempty. The limit is 200 UTF-16 code units, matching the textarea and Worker. Switching to another reason omits the note.

The interface asks visitors to leave out personal information. It does not request contact details or persist drafts in browser storage. A failed submission keeps the form open for correction or manual retry. A timeout does not establish whether the email arrived. The UI prevents parallel submissions and never retries automatically. Closing the dialog clears the form. Printing and PNG downloads remain separate actions.

The three-field request used by the legacy client still works. Sending a note requires the Worker version that accepts the optional fourth field (#852). It validates the note independently of the reason, trims whitespace and rejects embedded ASCII control characters except line feeds. Nonempty notes appear only in the plain-text body. The project owner deletes the report email from the mailbox after handling the issue. This is a manual retention policy. The site does not automate mailbox deletion.

## Worker contract

`cloudflare/report-worker.mjs` has one function only:

`POST /api/report` -> validate bounded JSON -> build one fixed structured plain-text email -> send it through `env.EMAIL.send({...})`.

The Worker:

- accepts only the exact same-origin apex/www request;
- rejects unsupported fields;
- limits JSON body size;
- builds the detail link from validated `id` and `page`;
- uses fixed sender `info@ausmalwiese.de`;
- uses fixed recipient `info@ausmalwiese.de`;
- never accepts sender or recipient from the visitor;
- returns `200 {"ok":true}` only after the Email Service binding resolves;
- returns `503 {"ok":false}` if the binding is missing or sending fails;
- on an Email Service send exception, writes exactly one structured error log with only `event: "report_email_send_failed"` and a sanitized provider `code`;
- accepts that code only when it is a bounded uppercase `E_[A-Z0-9_]+` token (maximum 64 characters), otherwise logs `UNKNOWN`;
- never logs the provider error message/stack, request payload, activity ID/page/reason, sender/destination, headers, IP or URL;
- has no Brevo, Turnstile, rate-limit, catalog lookup, D1 or Stats dependency.

## Email binding

`cloudflare/wrangler.report.json` declares one Cloudflare Email Service binding:

- name: `EMAIL`
- destination: `info@ausmalwiese.de`

The binding destination exactly matches the verified project destination observed in Cloudflare. The personal forwarding mailbox is intentionally not committed to GitHub.

The Worker uses Cloudflare's structured email builder with fixed `to`, `from`, `subject` and `text` fields. Cloudflare documents this structured `send()` form as the recommended API for new code; the legacy raw `EmailMessage` form remains supported only for backward compatibility. Because `destination_address` restricts the binding to one verified destination, visitor input cannot select any recipient. Verified-destination sends are documented as free on both Workers Free and Workers Paid plans; this flow does not enable arbitrary-recipient sending.

Cloudflare documentation reviewed 2026-10-19:

- https://developers.cloudflare.com/email-service/api/send-emails/workers-api/
- https://developers.cloudflare.com/email-service/configuration/send-bindings/
- https://developers.cloudflare.com/email-service/configuration/email-routing-addresses/
- https://developers.cloudflare.com/email-service/platform/pricing/
- https://developers.cloudflare.com/workers/observability/logs/workers-logs/

The Email Service Workers API documents thrown errors with machine-readable `code` and human-readable `message`. This Worker deliberately records only the sanitized code. Workers Logs recommends structured JSON objects so the fixed `event` and `code` fields remain queryable without storing provider messages or visitor-derived report data.

## Observability

`cloudflare/wrangler.report.json` explicitly pins the already-observed production state:

- Workers Logs: enabled
- Workers Traces: disabled

The config uses `observability.logs.enabled = true` and `observability.traces.enabled = false` so a later reviewed Wrangler deploy does not implicitly drift those settings. This source pin does not itself change LIVE state and does not authorize a deploy.

## Routes

Only these Worker routes are configured:

- `ausmalwiese.de/api/report`
- `www.ausmalwiese.de/api/report`

There is no `/api/report/config` endpoint and no wildcard route.

## LIVE gate

This source does not deploy or send real mail. A separate owner authorization is required to:

1. confirm `info@ausmalwiese.de` remains the verified destination for the binding;
2. deploy the exact reviewed Worker/config;
3. send at most one approved test report;
4. verify that the email actually arrives in the intended mailbox.

No Stats pre/post snapshot is part of this flow.

## Tests

Run:

`node --test tests/test_report_worker.mjs`

and:

`python3 -m unittest tests.test_report_wrangler_config -v`

The tests mock the Email Service binding and send no real email.
