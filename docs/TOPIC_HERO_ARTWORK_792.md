# Lesen website Topic Hero artwork — issue #792

Owner approved the final Lesen Hero ("Der — publicē Lesen hero", 2026-12-26) in the Muse chat, following the supplied Halloween reference: same dog, same illustration style and composition. Simplified Muse flow approved by the owner 2026-12-24: artwork generated and approved in chat, no Drive staging / AUTO-RUN controller. Earlier drafts excluded.

## Exact artwork

- Reviewed RGB WebP master: 1755 × 896, 169,894 bytes, SHA-256 `877548176e37ad347a8d29f93b6d6697d34b6665dab5c7482023efcc17e38572`. Pillow LANCZOS size adjustment to the canonical 1755 × 896 master (same preparation as the Halloween master in #705).
- Ausmalwiese dog reading a big open storybook under a leafy tree on a green meadow: a small green dragon and a sailboat rise from the pages amid sparkling stars, a stack of colourful books and a warm lantern beside the dog; scene fades to a pale empty left side for hero text; lower-right brand mark with a small grass gap below it. Owner approval is not independent pixel-perfect mascot/logo identity evidence.
- German alt: Ausmalwiese-Hund liest unter einem Baum in einem großen Bilderbuch, aus dessen Seiten ein kleiner Drache und ein Segelboot aufsteigen, daneben ein Bücherstapel und eine Laterne.
- German browse intro: Lesen-Ausmalbilder für Kinder: Kinder beim gemeinsamen Lesen und mit Buch entdecken – wähle ein Motiv aus und drucke es kostenlos auf A4 aus.

## Source handoff and QA

Existing shared H1 pattern "Kostenlose Lesen-Ausmalbilder zum Ausdrucken"; no per-topic CSS/renderer exception. Runtime /topics.json owns membership (topic `lesen`, label "Lesen"; category `lernen` in category-topics, breadcrumb via Lernen). Catalogue depth at approval: 3 Lesen pages. Like Kuchen & Süßes in #789, this issue also adds the dedicated indexed route `/lesen` (+ `/en/reading` via the EN slug table) in the same change, following the #707/#709 landing pattern, because the topic is among the largest without a landing page. Sitemap source route is added to `tools/coloring-pages-sitemap` and the publisher handoff; host adoption of the new generator blob follows in the same owner-approved chain (RPi5_main repin + suite upgrade, 2026-12-26).
