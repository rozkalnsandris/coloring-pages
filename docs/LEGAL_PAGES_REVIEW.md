# German legal pages — GoatCounter privacy assessment

**Current decision (2026-12-05): KEEP CONSENT / SERVER-SIDE PUBLIC RELEASE HOLD.**
Engineering-supported assessment completed for the current candidate; no legal certification, controller sign-off or runtime authority. This is the current section for PR #158; the historical October assessment below is retained for provenance only. Its old public-inactive, provider, route, settings, copy and rollout statements must not be used as current evidence. PR #158 remains a stale, conflicting Draft with old application/legal-page diffs; this assessment does not reconcile or authorize those diffs. Do not merge this branch as a release vehicle.

## 1. Evidence and actual processing boundary

- Application main [a4dfd7fc](https://github.com/rozkalnsandris/coloring-pages/tree/a4dfd7fc83edf327e194b651603b94b9036e3c38), exact main CI 3/3 success. RPi5_main [b518251c](https://github.com/rozkalnsandris/RPi5_main/tree/b518251c998c1e7c2632b5b80eea48ac7e0cac31), exact main CI 4/4 success. Source only, no new LIVE inspection.
- Existing consent transport: [#635](https://github.com/rozkalnsandris/coloring-pages/pull/635), current `js/goatcounter-simple.js` and `datenschutz.html`. A separate same-origin /count request after granted consent; browser-local choice (granted/denied) and owner exclusion. No external analytics script. The operator reported Sessions/Individual hits/UA/Size/Region/Language off, Referrer/Country on, native retention 365 days. This is not a new independent runtime readback. Ordinary connection metadata reaches Cloudflare and the origin. [#633](https://github.com/rozkalnsandris/coloring-pages/issues/633) documents stock v2.7.0 bot-UA persistence and session/logfile risks; the current notice acknowledges the bot-UA risk. Historical data is not automatically erased.
- Proposed server transport: [#636](https://github.com/rozkalnsandris/coloring-pages/pull/636), [#637](https://github.com/rozkalnsandris/coloring-pages/pull/637), [RPi5_main #1587](https://github.com/rozkalnsandris/RPi5_main/pull/1587) and [#1589](https://github.com/rozkalnsandris/RPi5_main/pull/1589). Ordinary eligible, completed origin GET/200 HTML requests only; exact allowlisted destinations, catalog-valid ID, coarse source and country. Nginx inspects ordinary request metadata transiently, emits bounded local Unix datagrams, receiver checks peer credentials and reconstructs private Count API body without client IP/UA/raw URL/query/cookie or persistent visitor identity. Recognized bot/prefetch/owner filtering is imperfect. All release prerequisites default false. No active caller wiring, installed candidate socket, verified separate site or protected reporting binding is demonstrated. Synthetic real-Nginx/receiver and stock GoatCounter proofs passed separately; they do not prove actual production privacy, coverage, legal basis, or site configuration.
- The candidate suppresses ordinary access/error output to avoid request-data leakage on failure. This does not establish the absence of logs at Cloudflare, tunnel, host, backup or other application layers; security logging has its own purpose and retention. Do not disable necessary security controls or infer zero data processing. Do not feed real raw logs, IP/UA, session IDs or visitor histories into GoatCounter.

## 2. Separate terminal-access assessment (TDDDG)

[§25 TDDDG](https://www.gesetze-im-internet.de/ttdsg/__25.html) governs storing/accessing terminal information, independently of whether it identifies a person. Analytics is not indispensable to requesting a coloring page. Existing client-side /count, storage reads and any analytics-directed browser instruction must not be treated as exempt merely because there are no analytics cookies. Retain the present consent gate for that flow; assess validity including GDPR Art. 8 when its conditions apply.

A narrowly limited server-only measurement of ordinary requests already necessary to serve pages can plausibly avoid an additional terminal-storage/access operation. [LfDI Baden-Württemberg FAQ §§3.1–3.2](https://www.baden-wuerttemberg.datenschutz.de/faq-zu-cookies-und-tracking-2/) distinguishes passive request data from directed access and describes conditional local minimized audience measurement. However, [EDPB Guidelines 2/2023 v2, §§2.5–2.6, 3.1–3.3](https://www.edpb.europa.eu/documents/guideline/guidelines-22023-on-technical-scope-of-art-53-of-eprivacy-directive_en) also cover analytics-directed URL/pixel tracking, local processing and certain IP-based techniques. Do not introduce tracking parameters, fingerprinting, additional browser signals, unique identifiers or instructions to send them to the server under this proposed passive basis. Content-identifying catalog IDs are not visitor IDs. Coarse attribution must be derived only from legitimate ordinary request data; an optional dimension that requires additional terminal access must be dropped or separately assessed/consented. Server-side location alone is no exemption. This is a conditional scope conclusion, not an approved legal exception or a decision about every existing site feature.

## 3. Legitimate interest assessment (GDPR Art. 6(1)(f))

Apply [GDPR Arts. 5, 6, 7, 8, 12, 13, 21, 25, 28, 32, 35, 44ff and recitals 38, 47](https://eur-lex.europa.eu/eli/reg/2016/679/oj/eng) and the adopted [EDPB Guidelines 1/2024 v2, 10 November 2026](https://www.edpb.europa.eu/documents/guideline/guidelines-12024-on-processing-of-personal-data-based-on-article-61f-gdpr_en), particularly the child-specific balancing in §4.1. All three conditions must be satisfied before relying on legitimate interests.

| Test | Current assessment |
| --- | --- |
| Specific legitimate interest | Identify which free learning/coloring resources are useful, maintain navigation and improve seasonal content for families and educators. This is a plausible real purpose that can benefit children. No advertising profiles, individual targeting, sale of information or cross-site/visitor tracking. Do not extend the purpose to identifying people or reconstructing their paths. |
| Necessity and less intrusive alternatives | Existing consented aggregates and Print/Like totals are less comprehensive but provide useful information; retain them until the change is justified. Origin page/category counts can measure demand including ordinary visits not covered by consented analytics without a dedicated analytics browser request. Coarse source and country can help improve German-language discoverability, but each dimension must be shown necessary for a specific editorial decision rather than collected for curiosity. If equivalent information already exists or a dimension is not necessary, omit it. No session or unique-person count, per-person history, raw log importer, detailed geography, arbitrary referrer URLs or extra telemetry. Do not increase coverage by disabling caches. Compare only appropriately authorized aggregates, not personal traces. |
| Child-sensitive balance | Low-interference design: immediate minimization, no persistent recognition, no individual hits or profiling, no effect on access, print or download, limited private aggregate reports, separation from engagement data and a simple objection control. Countervailing factors: preschool/child audience, existing promise of analytics only after opt-in, data already received by Cloudflare/host, sparse counts and combination risks, and currently unproven objection/retention/provider safeguards. Under the EDPB's current guidance, children's interests have high priority; service improvement alone does not override them. No favorable final balance on present evidence. Controller must approve a documented necessity/balancing decision for the actual flow. |

Even if the resulting aggregates cease to be personal data, the preceding request processing must have a lawful basis. The candidate's no_sessions flag does not disable site session collection; the separate site's actual Collect=18 and count-only credential must be verified. Retention 365 days is an owner preference; an annual seasonal comparison is a plausible rationale for **non-identifying aggregates**, not a justification for retaining raw request data. Require a separate actual retention/deletion/backups schedule for all potentially personal processing, including existing V1 data and security logs; avoid sparse combinations in reporting. Assess DPIA necessity under Art. 35 (including children's vulnerability and monitoring context) and processor/transfer obligations; document the result rather than infer an exemption.

## 4. Prior choices and rights — concrete release blocker

The current consent choice is in `localStorage["ausmalwiese.analytics-consent.v1"]`. The server-side Nginx producer has no visibility of that value and can count an ordinary request before any client script runs. The candidate's owner-network and bot exclusions do not implement a visitor's objection. Enabling it would risk counting browsers that declined or withdrew consent despite the current published promise. Do not switch legal basis retroactively or silently reinterpret prior denials. The proposed flow is prospective only. Preserve existing choices and provide an effective, simple server-visible suppression mechanism before considering activation. In particular, prove that a previously denied or withdrawn choice and a new objection suppress server counts **including the first eligible request**, without persistent visitor recognition or analytics-directed access without an appropriate TDDDG basis. A requested preference-only flag may be evaluated separately; it must not become a tracking ID. An asynchronous localStorage migration alone cannot prove first-request suppression. If this condition cannot be met, keep consent-only measurement or explicitly reassess a different lawful design; do not activate the present candidate.

The right to object to legitimate-interest processing under Art. 21 must be clearly communicated and readily exercisable. The operator should honor analytics objections without requiring proof of special circumstances; never condition access to content on agreement. Do not create identifiers solely to identify people in historical anonymous aggregates. Explain what data can or cannot be linked/deleted, preserve all applicable rights and complaint options, and distinguish consent withdrawal from an objection. If consent remains the basis, assess Art. 7 validity and Art. 8 applicability for direct offers to children; no blanket age gate is proposed.

## 5. Release decision and practical remaining gates

**KEEP CONSENT.** The current consent notice and application remain unchanged. The source assessment identifies a plausible future legal route, but not a sufficient basis to activate the candidate. A qualified German privacy-law review is recommended before any consent-free release; it need not be confused with source CI or GitHub approval.

1. Complete the documented controller assessment (purpose/necessity per dimension, child-specific balance, Art. 8 where applicable, DPIA screening, objection/previous denial semantics). Verify actual behavior of the suppression control before counting; do not add a new identifier or silently override old choices.
2. Establish actual ingress trust/header provenance and peer mapping, aggregate-only site settings and separate credential, effective minimization/storage/retention and separate security-log/backup/Cloudflare processor/transfer facts. Use synthetic proof first and only separately authorized public-safe runtime evidence. No raw-data reads or real counting merely for diagnosis.
3. Reconcile a fresh current-main source-only release PR for the actual flow and its short German Art. 13 notice; document the change in basis, purpose, categories, recipients/transfers, retention, rights and objection control before collection. Source-level integration must bind the real private sender/site and reporting without combining the two series or changing Drucken, Likes or QR. No unique-visitor claims, exact coverage promises, or assurances that the whole website is anonymous.
4. Only following positive documented assessment and tested safeguards, exact separate owner approvals for merge and the actual production configuration/activation. If any gate fails, retain current consent and no candidate deployment. No consent removal, settings, credentials, site/DB, Cloudflare, services, reporting or LIVE changes are authorized by this document.

### Conditional German wording for the future notice — NOT FOR PUBLICATION

> Wir möchten verstehen, welche unserer kostenlosen Ausmal- und Lernvorlagen genutzt werden, um das Angebot für Familien und pädagogische Einrichtungen zu verbessern. Dafür möchten wir ausschließlich geeignete, bereits zur Auslieferung der Website anfallende Seitenanfragen in einer zusammengefassten Statistik auswerten. Dabei sollen keine dauerhaften Besucherkennungen, individuellen Nutzungsverläufe oder Werbeprofile entstehen. Die Website bleibt auch ohne diese Auswertung vollständig nutzbar.

This is a purpose-language draft only, not a complete notice. Do not publish until the actual legal basis, flow, retention, provider/transfer details and tested rights control are settled. The current German consent notice must not be replaced by this paragraph. Historic PR #158 HTML and tests are obsolete relative to current main and must not be merged as-is.

## 6. Post-#638 refusal bridge and transition decision (2026-12-05)

**KEEP CONSENT / RELEASE HOLD.** Review baseline: [application main c4a79d9146173464a6c135c707818de5301e8480](https://github.com/rozkalnsandris/coloring-pages/tree/c4a79d9146173464a6c135c707818de5301e8480), merged [#638](https://github.com/rozkalnsandris/coloring-pages/pull/638), exact reviewed head `e0de203cdcff2dab4f2be1eac1acd4469abbbbff`. Four PR workflows passed; this proves the staged source contract, not a lawful transition. The prior authorized RPi5 read-only checks matched the deployed revision and image digest, container healthy, and actual loopback port 9191 returned HTTP 200 on /health and /ready. No new runtime observations are made here. No server counting activation follows from that receipt.

### What the bridge can and cannot guarantee

The existing script keeps the localStorage consent decision and mirrors known denials or legacy skipgc into the fixed, non-identifying, host-only Secure/SameSite=Lax preference cookie `__Host-aw-analytics-optout=1` (maximum age 400 days, refreshed on known denial). Unknown choices and stored grants do not set a positive marker. An explicit grant can remove the marker only when the legacy skip state is known false. The dormant Nginx candidate rejects the marker, malformed/ambiguous marker values and recognized DNT/GPC before emitting; its `prior_choice_transition_verified` prerequisite remains false by default. The current German notice still promises consent-only analytics.

| Case | Future candidate behavior if enabled | Release conclusion |
| --- | --- | --- |
| Valid refusal cookie or recognized DNT/GPC | Suppressed before datagram | Source fixture PASS; actual ingress/browser behavior still needs verification |
| Prior denied localStorage, first request before script | Indistinguishable from an unmarked new visitor | FAIL: cannot guarantee suppression |
| Cookie expired, blocked, deleted, other hostname, script unavailable | May lack a server-visible refusal | FAIL: absence of cookie is not evidence of no objection |
| No prior choice | Would be eligible in future opt-out mode | Cannot distinguish this from the preceding cases |
| Fresh explicit grant | Current V1 may count only under existing consent rules | No automatic authority to switch basis or count in both series |

This is an information-boundary problem, not a missing waiting period or CI assertion: two requests with identical observable server inputs can have different prior choices. A deterministic server-only policy cannot suppress one and count the other. A finite migration interval does not establish that every returning browser executed the script. Do not solve this by fingerprinting, persistent visitor IDs, forcing consent, transferring localStorage silently, changing hostnames or setting a release boolean to true.

### Practical next decision

Retain the deployed consent-gated V1 and preserve the refusal bridge. Do not deploy the candidate on unknown/unmarked requests under the current promise. A genuinely different prospective aggregate-only measurement may be considered only after an independent documented assessment of prior-choice scope, reasonable expectations, lawful basis and an effective objection mechanism; a new notice alone is not sufficient. If the controller cannot establish a lawful transition respecting previous choices, retain V1. Do not claim that a universal first-request migration can be engineered without additional information from the browser.

For any separate future proposal, start with the minimum page/day counts for catalogue editorial decisions; derive categories from the public catalogue. Add coarse acquisition source and country only if necessity and balancing are documented per field. No unique visitor/session count, individual navigation, raw IP/UA storage or alteration to existing Drucken, Likes, QR or historical Traffic. Keep separate series; origin HTTP 200 counts are not all page renders.

[§25 TDDDG](https://www.gesetze-im-internet.de/ttdsg/__25.html) separately requires a basis for terminal storage/access. Assess whether the narrowly scoped preference storage is strictly necessary for the user's explicitly requested refusal, including duration and refresh; this is not an analytics-cookie exemption. [LfDI BW FAQ, B 3.2](https://www.baden-wuerttemberg.datenschutz.de/faq-zu-cookies-und-tracking-2/) identifies ignored objections, standard browser signals and insufficient transparency as compliance problems. [EDPB Guidelines 1/2024 v2, 10 November 2026](https://www.edpb.europa.eu/documents/guideline/guidelines-12024-on-processing-of-personal-data-based-on-article-61f-gdpr_en) requires a concrete legitimate-interest, necessity and balancing assessment; the child audience and current promise remain relevant. No final controller legal decision, DPIA screening, actual ingress/log/backup/processor facts or separate aggregate site/credential/reporting validation is supplied by this update.

**Next gate:** obtain qualified review of the prospective transition and document a supported controller decision, or keep V1. Do not merge this stale PR as-is: its historical HTML/Dockerfile/tests are outside this documentation update. A future release needs a clean current-main scoped PR and independent exact owner merge/LIVE gates. No production settings, secrets, database, service or collection changes are authorized.

## 7. Transition alternatives — decision record (2026-12-05, NO-LIVE)

Baseline: application main `c4a79d9146173464a6c135c707818de5301e8480`; refusal bridge #638 is already merged. This documentation-only review does not modify the consent promise, runtime, release prerequisites, or historic PR application diffs.

### Verified legal references

- [EDPB Guidelines 05/2020, paras. 120–123, p. 25](https://www.edpb.europa.eu/system/files/documents/files/file1/edpb_guidelines_202005_consent_en.pdf): withdrawal must be respected, silent migration is not permitted, and a controller cannot retrospectively substitute another basis for consent. Notice of a basis change is necessary where applicable, not sufficient to make it lawful. This prevents a blanket switch of the current analytics operation simply because coverage is poor. It does not decide the legality of a materially different future processing operation.
- [LfDI BW FAQ, A 3.1–3.2 and B 3.2](https://www.baden-wuerttemberg.datenschutz.de/faq-zu-cookies-und-tracking-2/): a local minimized analysis of passively received ordinary requests may be possible without consent, subject to GDPR balancing, no unauthorized terminal access, transparency, third-party safeguards and effective objections. The authority specifically flags disregarding standard objection signals. Its example does not settle the effect of this site's earlier consent-specific promise.
- [TDDDG §25](https://www.gesetze-im-internet.de/ttdsg/__25.html) and [EDPB legitimate-interest guidance](https://www.edpb.europa.eu/documents/guideline/guidelines-12024-on-processing-of-personal-data-based-on-article-61f-gdpr_en) remain separate requirements. Do not equate aggregate output with anonymous input processing.

### Decision matrix

| Alternative | Prior-choice protection and coverage | Decision |
| --- | --- | --- |
| A. Keep V1, improve only already-consented reporting | Preserves current choices; cannot measure all origin requests. Existing purpose and processing still require valid consent and accurate safeguards. | Safe operational baseline; no new work required to retain it. |
| B. Server-side counting gated by a verified positive choice, unknown always excluded | Can preserve denials with a correctly reviewed, non-identifying preference signal and fresh consent where needed, but loses first-request coverage and cannot meet the owner's consent-free goal. | Not selected; avoid extra cookie/bridge or UI for no coverage gain. |
| C. Finite refusal-cookie migration followed by default-on | Returning browsers can still have only old localStorage, expired/blocked cookies or no script; same-purpose analytics would bypass unknown old denials. | Reject as a release proof. No elapsed time or successful synthetic fixture resolves this. |
| D. Materially different prospective minimal server aggregate | Stop the consent-based browser measurement at an approved cutover; count only ordinary completed eligible requests, with no recognition, persistent individual data, or tracking request. Start with day + canonical path; no country/referrer until separately justified. Honor known refusals and DNT/GPC; preserve old series. | Preferred candidate for qualified legal review, NOT approved. Whether historical broad refusals can lawfully be treated differently for this genuinely narrower operation remains unresolved. If first-request suppression for all previous refusals is required, this candidate cannot meet it under the current information boundary. |
| E. Existing independently lawfully generated anonymous operational aggregates | Reading aggregate-only outputs without adding new collection could be useful if original collection, purpose compatibility and actual anonymity are established. | Possible comparator, not a bypass or evidence of current provider entitlement/availability; no API/runtime access or new provider activation authorized. |

**Recommendation:** retain A now; pursue D as the only candidate that directly matches the owner's long-term GoatCounter goal, subject to an independent positive decision. Do not rename the same processing, invent a security purpose, reset prior choices, or call a new site/namespace a legal distinction. If D is not supportable, stay with A (or separately assess E). No further migration code or waiting-period experiment can resolve the legal scope question by itself.

### Concrete review question (German draft, not sent)

Wir betreiben eine kostenlose Website mit Ausmal- und Lernvorlagen für Familien, Kitas und Vorschulen. Derzeit erfolgt die optionale Reichweitenmessung nur nach Einwilligung; eine Ablehnung wurde bisher im lokalen Browserspeicher gespeichert und wird seit einer neuen Version zusätzlich als nicht individuelle Präferenz im Cookie gespeichert. Bei älteren Browsern kann diese Präferenz beim ersten HTTP-Aufruf noch fehlen.

Wir möchten die bisherige Browser-Messung künftig vollständig durch eine separate, auf gewöhnlichen erfolgreichen HTML-Anfragen beruhende, serverseitige Statistik ersetzen. Zunächst sollen ausschließlich Tages- und Seiten-Summen entstehen, ohne Sitzungen, Nutzerprofile, gespeicherte IP-Adressen oder User-Agents, zusätzliche Messaufrufe und Drittanbieter-Analyse. Cloudflare bleibt als technischer Dienstleister für die Auslieferung beteiligt; bekannte Ablehnungen und DNT/GPC sollen vor der Messung berücksichtigt werden. Der frühere Datenbestand bleibt getrennt.

Unter welchen Voraussetzungen kann diese tatsächlich andere Verarbeitung künftig auf Art. 6 Abs. 1 lit. f DSGVO gestützt werden, insbesondere hinsichtlich früherer Ablehnungen und Widerrufe, die beim ersten Server-Aufruf technisch nicht erkennbar sind? Ist eine solche Umstellung trotz der bisherigen Einwilligungszusage überhaupt möglich, oder müssen unbekannte Präferenzen dauerhaft von der Messung ausgeschlossen bleiben? Welche vorherige Information, Widerspruchsmöglichkeit, Nachweise zur Erforderlichkeit, Interessenabwägung bei einem auch von Kindern genutzten Angebot und Prüfung nach §25 TDDDG sind dafür notwendig?

### Release sequence if review supports D

1. Document written assessment and controller decision covering exact historical choice scope, necessity of page/day counts, child-sensitive balance, DPIA screening, preference storage, Art. 13 notice and Art. 21 controls. Otherwise HOLD.
2. Separately authorized sanitized actual-flow checks: exclusive ingress, processor/transfer and log/backup retention, trusted headers and owner exclusion, private aggregate-only GoatCounter site and restricted credentials. No raw-data or test traffic read/write under this document.
3. Clean current-main source PR(s), with default-disabled candidate, minimized page/day-only configuration, tested legally accepted transition, separate reporting and no duplicate counts. No changes to Drucken/Likes/QR, historical series or normal browse/print behavior. Existing stale #158 is an assessment record, not a merge vehicle.
4. Only then exact separate merge and LIVE approval, one bounded cutover with verification. All unresolved prerequisites stay false until evidence is accepted.

**STOP / external decision required.** No legal clearance inferred. No additional code, settings, credentials, data, host or LIVE changes.

## 8. Owner UI evidence and NRW assessment — 2026-12-06 (NO-LIVE)

Baseline remains application main `c4a79d9146173464a6c135c707818de5301e8480`. RPi5_main PR #1597 is merged at `57ee085c79ed472cdf65dea49ee504063c0d0882`; the LAN-only HTTP Settings access is an administrative access change, not a release of new public analytics.

The owner's authenticated Settings screenshots on 2026-12-06 show the existing private site's UI displaying retention 365 days, Referrer and Country selected, Individual pageviews, Sessions, User-Agent, Size, Region and Language deselected, and dashboard visibility restricted to logged-in users. The configured website link is ausmalwiese.de. This strengthens the earlier owner-reported UI evidence, but does not independently prove persisted database state after a reload, historical-data deletion, all ingestion paths, or the separately required aggregate-only candidate site/credential. No screenshot, account identifier, credentials, private LAN coordinates or database contents are included here. Do not equate the current site's selected settings with activation of the dormant server candidate.

### Local supervisory guidance and concrete assessment

- [LfDI Baden-Württemberg, FAQ A 3.1–3.2 and B 3.2](https://www.baden-wuerttemberg.datenschutz.de/faq-zu-cookies-und-tracking-2/) distinguishes minimized local audience statistics from individual recognition and describes a conditional path for processing ordinary passively received HTTP data without consent. It requires a case-specific GDPR assessment and effective objections. The example is not an approval of Ausmalwiese or a blanket exemption for every server-side technique; apply the current [§25 TDDDG](https://www.gesetze-im-internet.de/ttdsg/__25.html) separately.
- [LDI NRW, example privacy notice for simple private websites](https://www.ldi.nrw.de/datenschutz/medien-und-technik/websites-muster-fuer-datenschutzhinweise), sections I.2 and II, distinguishes delivery/security logging, applicable legal basis, recipients, retention (including backups), and objections. Its example periods are not verified Ausmalwiese retention periods or universal statutory maxima. Its delivery/security rationale does not automatically cover optional editorial audience analytics. Actual section 2 of current datenschutz.html describes operational connection processing but does not establish precise logging/backup retention or transfer safeguards; verify those facts before drafting release copy. Its sections 3–4 expressly promise opt-in GoatCounter analytics and future-effect withdrawal. Merely changing the analytics label or moving the same measurement to the server does not settle the earlier refusals.
- The [LDI NRW DPIA guidance](https://www.ldi.nrw.de/datenschutz/wirtschaft/datenschutz-folgenabschaetzung) requires assessment before likely high-risk processing and points to the applicable mandatory list. There is no general NRW whitelist of processing exempt from DPIA. No blanket age gate or mandatory DPIA follows solely from offering coloring sheets. For the proposed narrow design, absence of profiles, persistent recognition and sensitive-category inference reduces risk; the child audience, systematic measurement, scale, sparse aggregation and ability to combine with other data require documented screening against the actual flow. This is a preliminary risk assessment, not a final no-DPIA finding.
- [EDPB Guidelines 1/2024 v2, adopted 10 November 2026](https://www.edpb.europa.eu/documents/guideline/guidelines-12024-on-processing-of-personal-data-based-on-article-61f-gdpr_en) and [GDPR Arts. 6, 13, 21, 35 and recital 26](https://eur-lex.europa.eu/eli/reg/2016/679/oj) remain the applicable assessment framework. The guidelines' official landing page was verified; the PDF screenshot retrieval was unavailable in this review, so no new page-specific interpretation is asserted.

### Smallest decision package, not another migration experiment

1. **Keep the present consent-based series usable now.** UI evidence closes part of the current-configuration evidence gap; do not make further production settings changes to chase consent-free coverage. Pageviews are not unique people. Preserve Like/Print/QR and historical totals.
2. **For alternative D**, initially justify only day + canonical page totals for catalog editorial decisions. Category is derivable from the catalog. No source/country in this first proposed series: current site settings do not prove their necessity for the new operation. No new browser analytics request or tracking identifier, raw per-request analytics log, recognition, or joining of records. A genuinely anonymous output can fall outside GDPR, but the preceding personal-data processing/anonymization, if any, still needs a basis; immediate aggregation is not automatic authority to ignore prior objections. Distinguish the existing candidate's synthetic event transport from proof that only anonymous aggregates persist in actual operation.
3. **Record the narrow unresolved decision**: whether the genuinely different prospective operation may process unmarked ordinary requests given the earlier broad opt-in/withdrawal promise, or must exclude every request whose prior choice is unknown. A server cannot distinguish all historic refusals on the first request. No finite waiting period, additional CI, or site split resolves that by itself.
4. **Before any positive release decision**, complete actual processor/transfer, log/backup retention, trusted ingress, isolated site/credential, storage, DPIA and objection evidence. Obtain a qualified case-specific legal assessment of item 3 and document the controller's resulting decision. External legal counsel is not asserted to be a universal statutory prerequisite; guidance from the competent supervisory authority is an available route, not a guarantee of individual approval. The [LDI NRW contact page](https://www.ldi.nrw.de/kontakt) lists the central telephone +49 211 38424-0 and topic-specific contact routing. Section 7 contains the German review question ready for the controller to submit. No inquiry has been sent.

**Decision:** KEEP CONSENT / release HOLD. No additional application-code migration, public-copy publication, merge, LIVE changes or legal certification. The historic draft PR remains an assessment record and is not a merge candidate. Resume the consent-free lane only when new decision-relevant legal or actual-flow evidence exists; repetitive START/SYNC is not a resolution.

---

## Historical assessment — 2026-10-29 (superseded)

# German legal pages — current aggregate model review

Status: **DRAFT / SOURCE REVIEW ONLY / NO LEGAL CERTIFICATION**

Issue: #256  
Draft PR: #158  
Source reconciliation baseline: `a0c40232cc32eb8880868bd6bd5368fdf4491829`  
Last owner-provided LIVE application evidence: `a57e61e3ee022c07cb9dbd6adad29155ff8b885a`  
Review date: 2026-10-29

## GoatCounter public-release assessment

**Requires further review; public collection remains disabled.** This is an
engineering-supported compliance assessment, not legal certification. The
existing draft already contains the controller's supplied contact details and
aggregate Like/Print wording. Earlier cookie-design comments are historical;
do not restore the superseded age gate or persistent Like consent system.

### Verified facts and their limits

| Item | Evidence | Limit |
| --- | --- | --- |
| Private GoatCounter v2.7.0 installation | [RPi5_main #1269 receipt](https://github.com/rozkalnsandris/RPi5_main/pull/1269#issuecomment-6464118635), source `45eb529a8963ea65fc09a8511f78bc847c9ae9bc` | Installation-time health, CollectNothing=1 and count-only token; no public events sent |
| Exact tunnel-route operator | RPi5_main #1271 merged at `9b681d0f4b0f19125982efa94a7d54ee55fbd91a` | Source readiness, not exposure authority |
| Tunnel baseline | [Sanitized receipt](https://github.com/rozkalnsandris/RPi5_main/pull/1271#issuecomment-6469926967) | Exact two path routes absent, no transformer conflicts |
| Worker routes | [Sanitized receipt](https://github.com/rozkalnsandris/RPi5_main/pull/1271#issuecomment-6470127560) | Five routes, zero matching the two HTTPS pageview URLs; not proof about every edge feature |
| Superseded browser payload | #391 at `d8f0f6ea5116ec8188684d76bf4d2d75ff62ef6f` | Historical automatic page-ID-only fetch; superseded by the selected origin-request direction, not deployed |
| Retention configuration | [RPi5_main #1273 execution receipt](https://github.com/rozkalnsandris/RPi5_main/pull/1273#issuecomment-6490759307), source `ecdf39a2643ff6a5b4a9c52f1d1b19aa6e07ce1d` | Native `data_retention=365` persisted and read back on 2026-10-29; empty analytics and private service health verified; not a future deletion-cycle or backup-erasure proof |
| Collection direction | Owner selected automatic origin detail-request counting on 2026-10-29; architecture in [#419](https://github.com/rozkalnsandris/coloring-pages/pull/419) | No additional GoatCounter browser request; implementation, actual-flow assessment and public activation remain outstanding |

The superseded page-ID-only client omits fetch credentials and referrer and keeps its
per-page attempted-ID set only in memory. The adapter sends a new loopback
request with no client IP/UA/referrer forwarding. These are narrow source
properties. The browser-to-Cloudflare connection still processes transport
information; they do not establish that all request processing is anonymous.

### Applicable requirements and unresolved decisions

| Requirement | Assessment | Remaining action |
| --- | --- | --- |
| TDDDG §25 / ePrivacy Art. 5(3) | No cookie is not a sufficient exemption analysis | Assess the selected ordinary-request server flow and remaining browser telemetry; do not carry over a browser-candidate conclusion or assume that server counting is automatically cleared |
| GDPR Arts. 5/6 | Minimized aggregate target; personal-data processing at transport/edge remains relevant | Document purpose, necessity, alternatives and balancing for the actual flow; if consent is selected, assess its implementation and the child-user context |
| GDPR Art. 13 | Draft contact/rights text exists; no current public GoatCounter notice | Complete the actual purposes/basis, recipients/transfers and retention disclosure before collection |
| Retention | Owner's 12-month preference implemented as a 365-day native threshold under exact authorization | Disclose daily cleanup cadence, calendar/downtime limits and separate backup/restore treatment; future cleanup success still needs operational observation |
| GDPR Arts. 28/32 and transfers | Existing Cloudflare dependency, not a new GoatCounter SaaS recipient | Confirm applicable provider terms/transfer mechanism and actual logging/security settings; do not infer account state from generic documentation |
| Release governance | Private install, route checks and private retention operation completed | Remaining bounded processing evidence, public-gate decision, then exact separate merge/LIVE authorizations |

The [final EDPB Guidelines 2/2023, sections 3.1–3.2](https://www.edpb.europa.eu/system/files/documents/2024-10/edpb_guidelines_202302_technical_scope_art_53_eprivacydirective_v2_en_0.pdf)
cover tracking instructions and local processing beyond cookies. Applying their
scope to this particular first-party payload needs assessment; the document
does not itself decide the exception for this deployment. The German
[§25 TDDDG](https://www.gesetze-im-internet.de/ttdsg/__25.html) sets consent and
specified exceptions for terminal storage/access. A GDPR legitimate-interest
basis does not by itself settle that separate terminal-access question.

Under [GDPR Arts. 6, 8 and 13](https://eur-lex.europa.eu/eli/reg/2016/679/oj),
the basis and notice must fit the actual processing. Child interests matter to
balancing; Article 8's special consent conditions depend on its own triggers.
This is not a reason to reinstate a blanket 18+ browsing/printing restriction.
Qualified legal review is recommended for the unresolved automatic-collection
scope/exception and basis before public activation; no sign-off is asserted.

### Automatic-collection basis assessment — historical browser candidate

**Purpose (proposed):** understand which public templates are opened so the
operator can maintain and improve the catalogue. Count template opens, not
people; no advertising profile, cross-site tracking or identification is needed.
This is a specific operational interest, but stating it does not establish
necessity or override the rights of users, including children.

**Necessity and alternatives:** compare the new client request with aggregate
counts already available through the existing Stats/Cloudflare flow and with
counting an ordinary content request on the server. #391 currently leaves the
Stats view call in place. Before claiming the additional collection necessary,
document whether the systems count different events or whether GoatCounter will
replace the redundant metric. No old analytics endpoint or dataset is retired by
this PR. A server-side alternative is not automatically exempt either; evaluate
its actual data flow and accuracy rather than assuming a legal shortcut.

**Balancing safeguards:** page-ID-only body, no persistent recognition,
no client IP/UA/referrer forwarded to GoatCounter, aggregate-only storage target,
365-day native threshold, private admin/API and fail-open printing reduce intrusion.
Remaining evidence gaps are edge/origin processing, future cleanup observation,
request failure/log paths and effective rights handling. The preschool content
means foreseeable child use must be considered, not dismissed by calling the
site an adult service. A simple notice alone does not resolve these gaps.

**Two separate conclusions:** Article 6(1)(f) is a candidate GDPR basis to assess,
not an approved basis in this report. Independently, the optional automatic
JavaScript request requires a reasoned §25 scope/exception assessment. The
ability to browse/print without telemetry means a strict-necessity exception
cannot simply be inferred from the site's primary service. EDPB guidance on
scope does not establish a specific exception for this page-ID-only flow.
Retaining the automatic design is a product direction, not a waiver of either
assessment. Current conclusion: **basis not yet established for activation**.

### Concrete collection alternatives — source review on 2026-10-29

The owner selected **automatic origin detail-request counting** on 2026-10-29.
The [selected architecture and rollout plan (#419)](https://github.com/rozkalnsandris/coloring-pages/pull/419)
replaces the additional browser request with an internal Nginx mirror over a
private Unix socket. The transport proof in
[#424](https://github.com/rozkalnsandris/coloring-pages/pull/424) is now merged
source evidence (reviewed head `dbb14e441a6906e230e7f3a675d7ddf75fa2bb9b`,
squash merge `5a88082bcbdf97ee5280117c3eed3cf33a13db46`): it proves a
strict minimized wire/catalog contract against pinned real Nginx in synthetic
GitHub-hosted isolation. It does **not** wire the production Nginx config,
Dockerfile/Compose, RPi5 listener or GoatCounter sender, and collection remains
undeployed. The browser-candidate assessment above is historical and is not a
conclusion about the selected server flow. PR #391 is superseded and must not be
merged.

| Candidate | What it measures | Engineering implications |
| --- | --- | --- |
| Superseded #391 browser POST | One attempted event after a known detail entry resolves | Additional automatic client request; current TDDDG assessment remains unresolved. Stats view still runs alongside it. |
| Selected: origin-side counting of ordinary detail GETs | Eligible detail HTML requests received by the origin | No new analytics request from the browser. Does not prove rendering, includes automation, and can miss responses served entirely by browser/CDN caches. |
| Edge-side counting of ordinary detail GETs | Requests reaching the selected Cloudflare route | Can observe CDN-served requests, but adds a Worker/route/transport design and still misses browser-cache restores. This is a larger runtime change. |

At main `a0c40232cc32eb8880868bd6bd5368fdf4491829`,
`deploy/nginx.conf` sets `Cache-Control: no-cache` for HTML; that requests
revalidation rather than prohibiting storage. It is source evidence, not an
inspection of live edge overrides or actual request coverage.
[Cloudflare's cache documentation](https://developers.cloudflare.com/cache/performance-review/cache-analytics/)
distinguishes responses served without contacting the origin; its
[cache-control reference](https://developers.cloudflare.com/cache/concepts/cache-control/)
explains revalidation. Do not silently label origin requests as all rendered opens
or disable caching merely to inflate measurement coverage.

[GoatCounter documents backend API collection](https://www.goatcounter.com/help/backend).
[Nginx mirror](https://nginx.org/en/docs/http/ngx_http_mirror_module.html) can
create background subrequests. Merged #424 now supplies source-level evidence
for method/query eligibility, seven-digit current-catalog validation, a fixed
body/header shape, query stripping, bounded timeouts/fail-open behavior and a
private Unix-socket transport. Its real-Nginx probe also found two privacy
defects before merge: inherited original query arguments and main-connection
error logging that could expose original URL/referrer. The candidate explicitly
clears subrequest arguments and suppresses detail-route error logging. This is
still synthetic source evidence: final RPi5 peer identity/socket lifecycle,
service integration, actual origin access/error logs, GoatCounter processing,
backups and public activation require separate evidence and authorization.

The existing `POST /api/stats/view` has two effects in
`cloudflare/stats-worker.js`: it increments `daily_views` and, for an allowlisted
campaign, also records a `detail` campaign event. `overviewStats` reads the former;
campaign reporting reads the latter. Removing the client call without a
replacement decision would alter existing campaign reporting. #391's regression
test currently deliberately preserves that call. A future cutover must explicitly
resolve this coupling, the pageview read/display path and historical cutover
labels; do not implement an unreviewed endpoint removal in a legal-docs change.

**Legal assessment limit:** removing the dedicated browser request can reduce
the terminal-access issue associated with that additional script, but it is not
blanket legal clearance. Ordinary-request metadata, logs, purposes, recipients,
retention and any remaining browser telemetry still require assessment. The
[DSK OH Digitale Dienste v1.2, paragraphs 77–79](https://datenschutz.sachsen-anhalt.de/fileadmin/Bibliothek/Landesaemter/LfD/Informationen/orientierungshilfen/OH_Digitale_Dienste.pdf)
requires a concrete user-oriented function and technical necessity for the
exception; useful audience measurement is not automatically part of browsing
and printing. Keep the public hold until the selected flow is assessed.

### Release-copy staging

The public draft now says only that GoatCounter is being prepared and public
collection is not active. It must be replaced before activation, after the gates
above are resolved. The intended active notice should state, in plain German:

- which eligible origin detail HTTP request is counted, with its template ID in
  an internal server message; distinguish requests from successful renders and
  explain cache, bot, repeated-request and delivery-failure limits;
- that counts are page/time aggregates rather than unique-person counts;
- the verified absence of persistent visitor recognition in this feature;
- actual transport/security processing, its recipients and established basis;
- the **365-day threshold** implementing the owner's 12-month preference, daily
  cleanup and its calendar/downtime limits, distinct log/backup criteria and rights.

Do not publish a fabricated legal basis, claim guaranteed immediate deletion,
or infer completed log/backup checks from synthetic database tests. The owner's
retention preference alone is not runtime authorization. The separate exact
Composite Live operation completed the one native-setting update and service
stop/start on 2026-10-29. That authorization is consumed; it does not authorize
future database changes, deletion tests, backups or public tracking.

This documentation update was reviewed against application
`main=0d1e8222b90497b2a6a0f4574239f5124a012f82`. It does not claim that this
long-lived Draft PR has been fully rebased/reconciled with current main.
#391 and the public pageview ingress write remain superseded by #419; #424 is
merged source proof only, and public server collection still remains held.

## Current factual source/runtime model

- Public frontend `js/stats.js` uses `/api/stats/like-aggregate` and
  `/api/stats/print-aggregate` without a persistent browser visitor ID.
- Public page-total reads omit credentials. Aggregate Like/Print writes carry
  page ID and, for Print when allowlisted, a shared campaign ID.
- The deployed Worker uses `CF-Connecting-IP` only as the transient Rate
  Limiter key for aggregate Like/Print and does not write that IP into D1 as a
  reaction/print identifier.
- D1 aggregate counters are page/day/campaign summaries. They are not a unique
  person count.
- Internal traffic analytics query Cloudflare HTTP analytics; the retired daily
  IP-HMAC visitor metric is reported as unavailable, not zero.
- Owner-provided read-only RPi5 evidence on 2026-10-23 verified application
  source `a57e61e3ee022c07cb9dbd6adad29155ff8b885a`, immutable image
  `sha256:6feb0cf345b14eda00945ea7262d05d945213bfd964e435fddb771b021443410`,
  `/health=200`, `/ready=200`, and the public page-stats query using
  `archived_like_totals`.
- Legacy personalized Like/Print routes and historical pseudonymous D1 records
  are a separate transition concern. The current frontend does not call them,
  but this PR does not delete, migrate, disable or reclassify them.

## Public-copy decisions

The public notice is deliberately shorter than the historical draft.

- Remove the superseded 18+/adult-only Like gate, 180-day Like cookie,
  consent-settings UI and cookie-session claims.
- Do not claim that all HTTP processing is anonymous.
- Describe aggregate Like/Print behavior and transient IP-based abuse control
  factually.
- Use Art. 6(1)(f) DSGVO only for the documented operational/security/abuse
  purposes and include the Art. 21 objection right.
- Keep legacy data transparent as an unresolved transition instead of inventing
  a deletion date.
- Do not publish stale account-plan, Workers Logs/Traces, D1 Time Travel or
  Web Analytics retention snapshots as current facts.
- Keep provider-specific retention wording criterion-based where current
  account/runtime evidence is not frozen.

## Official references checked

- GDPR, especially Arts. 6, 13, 21 and 77:
  https://eur-lex.europa.eu/eli/reg/2016/679/
- DDG §5:
  https://www.gesetze-im-internet.de/ddg/__5.html
- TDDDG §25:
  https://www.gesetze-im-internet.de/ttdsg/__25.html
- Cloudflare Workers Rate Limiting:
  https://developers.cloudflare.com/workers/runtime-apis/bindings/rate-limit/
- Cloudflare HTTP headers / CF-Connecting-IP:
  https://developers.cloudflare.com/fundamentals/reference/http-headers/
- Cloudflare Data Processing Addendum:
  https://www.cloudflare.com/cloudflare-customer-dpa/

## Remaining gates

1. Source tests and exact-head CI/review for this reconciled Draft PR.
2. Separate source retirement of stale personalized write routes under #256.
3. No D1 cleanup, legacy-record deletion, Cloudflare settings change or manual
   LIVE action is authorized by this PR.
4. Any eventual merge requires exact owner MERGE authorization. Under the
   owner's current session instructions, runtime/deployment also requires a
   separate explicit authorization with the exact target and scope.
5. This engineering review is not legal certification; the owner remains
   responsible for the final published legal notice.
