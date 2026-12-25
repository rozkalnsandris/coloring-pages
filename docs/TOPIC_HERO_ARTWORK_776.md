# Wetter website Topic Hero artwork — issue #776

Owner approved the final Wetter Hero (second variant; "Der — publicē Wetter hero", 2026-12-26) in the Muse chat, following the supplied Halloween reference: same dog, same illustration style and composition. Simplified Muse flow approved by the owner 2026-12-24: artwork generated and approved in chat, no Drive staging / AUTO-RUN controller. Earlier drafts excluded.

## Exact artwork

- Reviewed RGB WebP master: 1755 × 896, 167,044 bytes, SHA-256 `ca1a8dc1e980b5a689dd1146687577a5b9dbf848bfea67f6915adedab52e8d80`. Pillow LANCZOS size adjustment to the canonical 1755 × 896 master (same preparation as the Halloween master in #705).
- Ausmalwiese dog in a yellow raincoat and rain boots splashing in a puddle, with a rainbow over green hills, a smiling sun behind a cloud, gentle rain from a small cloud, a tiny snowman with snowflakes and autumn leaves swirling in the wind; leafy tree at the top right; scene fades to a pale empty left side for hero text; lower-right brand mark. Owner approval is not independent pixel-perfect mascot/logo identity evidence.
- German alt: Ausmalwiese-Hund in gelbem Regenmantel und Gummistiefeln planscht in einer Pfütze, mit Regenbogen, Sonne, Regenwolke, Schneemann und Herbstblättern unter einem Baum.
- German browse intro: Wetter-Ausmalbilder für Kinder: Regenbogen mit Wolken, Kind mit Regenschirm, Entchen im Herbstregen und Zuordnungsaufgaben rund ums Wetter entdecken – wähle ein Motiv aus und drucke es kostenlos auf A4 aus.

## Source handoff and QA

Existing shared H1 pattern "Kostenlose Wetter-Ausmalbilder zum Ausdrucken"; no per-topic CSS/renderer exception. Runtime /topics.json owns membership (topic `wetter`, label "Wetter", evergreen; category `natur` in category-topics, breadcrumb via Essen & Natur). Catalogue depth at approval: 6 Wetter pages. Like Märchen in #773, this issue also adds the dedicated indexed route `/wetter` (+ `/en/weather` via the EN slug table) in the same change, following the #707/#709 landing pattern, because the topic is among the largest without a landing page. Sitemap source route is added to `tools/coloring-pages-sitemap` and the publisher handoff; host adoption of the new generator blob follows in the same owner-approved chain (RPi5_main repin + suite upgrade, 2026-12-26).
