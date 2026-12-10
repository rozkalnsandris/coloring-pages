# Ostern website Topic Hero artwork — issue #653

Owner approved the colorful Ostern Hero (“Der.”, 2026-12-10), following the supplied Weihnachten reference. ImageGen reference `875fab38-13b9-4a3f-82d7-8d42731b0523`. The optimized WebP preserves the approved composition; encoded pixels are not asserted identical.

## Exact artwork

- Original RGB PNG: 1755 × 896, 2,157,331 bytes, SHA-256 `f2756777fadcfd367f666ff6c05f9381d1351c87fadfbfc76835d56d3888c39d`.
- Reviewed asset `assets/ostern-topic-hero.webp`: native RGB WebP 1755 × 896, 211,394 bytes, Pillow quality 85/method 6, SHA-256 `dfdfe74b99d79ac98de52ba6b992d498957bf91ca6683498587b1f21232758ba`, Git blob SHA-1 `b4de6f148db03d179069bdf6a4cee40bd6069c37`.
- Golden-brown and white dog with red harness/backpack, white Easter bunny, decorated eggs and basket, tulips and blossoming trees, softly faded left/bottom and small brand mark. No heading or invented counts. Owner approval does not independently establish pixel-perfect mascot/logo identity.
- German alt: Ausmalwiese-Hund mit Osterhasen, bunten Ostereiern und einem Osterkorb auf einer Frühlingswiese.
- German browse intro: Entdecke fröhliche Malvorlagen rund um Ostern und drucke dein Lieblingsmotiv kostenlos auf A4 aus.

## Source handoff and QA

Private Drive → complete raw Base64 → connected GitHub blob flow verified using the #565/#645/#651 contract. Exact optimized bytes, SHA-256, native size and Git blob verified. No RDC, production media store or protected ingest folder involved.

Existing shared H1 “Ostern Ausmalbilder”; no per-topic CSS/renderer exception. Seasonal seed topic and 03-15–04-30 dates unchanged; runtime /topics.json owns membership. Browse-only `/?topic=ostern`; no /ostern indexed route, sitemap or canonical changes. GSC final Germany data 2026-11-09–2026-12-06, query contains `ostern`, `osterhase` and `osterei` separately, query/page dimensions: each Web 0 returned rows, Image 0 returned rows. Not proof of no demand; this is outside the seed seasonal window. Public /topics.json and /catalog.json inaccessible via web tool; actual membership unverified. No indexing/ranking or catalogue-count claims.

Tests cover exact asset, manifest, deterministic adapter/cache token, no new route and fixture Chromium 320/390/412/768/1440 CSS px, Thema selector/focus, Back/Forward, gallery/detail/Drucken link, unknown/unregistered/fallback behavior. Ostern case fixes Date at 2027-04-04 UTC within its existing seasonal window and uses atomic DOM geometry reads with unchanged 1px tolerance from PR #652. Native 200% zoom (#612), real-device print and LIVE identity remain separate. FULL grants no merge or deploy authority.
