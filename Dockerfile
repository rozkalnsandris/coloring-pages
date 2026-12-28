FROM nginxinc/nginx-unprivileged:1.29.1-alpine

USER root
RUN apk add --no-cache python3 py3-pillow
COPY tools/coloring-pages-import /usr/local/bin/coloring-pages-import
COPY tools/coloring_pages_categories.py /usr/local/bin/coloring_pages_categories.py
COPY tools/coloring_pages_topics.py /usr/local/bin/coloring_pages_topics.py
COPY tools/coloring-pages-regenerate-derivatives /usr/local/bin/coloring-pages-regenerate-derivatives
COPY tools/coloring-pages-print-master /usr/local/bin/coloring-pages-print-master
COPY tools/coloring-pages-legacy-id-compat /usr/local/bin/coloring-pages-legacy-id-compat
# Replacement is a separate, explicit one-shot entrypoint. The public nginx
# container still receives only the read-only public mount; no replacement route.
COPY tools/coloring-pages-replacement /usr/local/bin/coloring-pages-replacement
COPY tools/coloring_pages_replacement_dispatch.py tools/coloring_pages_replacement_writer.py tools/coloring_pages_replacement_history_v2.py tools/coloring_pages_replacement_runtime.py /usr/local/bin/
COPY tests/fixtures/rpi5-replacement/coloring_pages_replacement_reservation_v1.py tests/fixtures/rpi5-replacement/coloring_pages_replacement_publication_v1.py /usr/local/bin/
RUN chmod 0555 /usr/local/bin/coloring-pages-replacement \
    && PYTHONDONTWRITEBYTECODE=1 /usr/local/bin/coloring-pages-replacement --identity
COPY metadata/categories.json /usr/local/share/coloring-pages/categories.json
COPY metadata/topics.json /usr/local/share/coloring-pages/topics.json
COPY metadata/legacy-id-aliases.json /usr/local/share/coloring-pages/legacy-id-aliases.json
COPY deploy/existing-derivative-regeneration-v1.json /usr/local/share/coloring-pages/existing-derivative-regeneration-v1.json
RUN chmod 0555 /usr/local/bin/coloring-pages-import /usr/local/bin/coloring-pages-regenerate-derivatives /usr/local/bin/coloring-pages-print-master /usr/local/bin/coloring-pages-legacy-id-compat \
    && test -x /usr/local/bin/coloring-pages-regenerate-derivatives \
    && test -x /usr/local/bin/coloring-pages-print-master \
    && python3 -c 'import json; p="/usr/local/share/coloring-pages/existing-derivative-regeneration-v1.json"; d=json.load(open(p, encoding="utf-8")); assert d["schema"] == "rozkalns.coloring-pages.existing-derivative-regeneration.v1"; assert d["issue"] == 74' \
    && python3 -c 'from PIL import ImageFont; ImageFont.load_default(size=24)' \
    && python3 -c 'import importlib.machinery, importlib.util; p="/usr/local/bin/coloring-pages-print-master"; l=importlib.machinery.SourceFileLoader("cp_print_master", p); s=importlib.util.spec_from_loader(l.name, l); m=importlib.util.module_from_spec(s); l.exec_module(m); assert m.TARGET_SIZE == (2480, 3508); assert m.OUTER_WHITE_BORDER == 1; assert m.PRINT_SAFE_MARGIN_PX == 177; assert m.PNG_COMPRESS_LEVEL == 6' \
    && /usr/local/bin/coloring-pages-legacy-id-compat --aliases /usr/local/share/coloring-pages/legacy-id-aliases.json --render-nginx > /etc/nginx/legacy-id-aliases.conf

COPY deploy/nginx.conf /etc/nginx/nginx.conf
COPY index.html detail.html print.html /usr/share/nginx/html/
COPY tiere.html fahrzeuge.html alphabet.html lernen.html figuren.html jahreszeiten.html essen-natur.html herbst.html halloween.html weihnachten.html winter.html advent.html sommer.html fruehling.html ostern.html blumen.html sport.html einhoerner.html dinosaurier.html bauernhof.html obst.html gemuese.html meerestiere.html weltraum.html zahlen-lernen.html wildtiere.html buchstaben.html sankt-martin.html menschen.html haustiere.html blockwelt.html berufe.html ausschneiden.html tanzen.html autos.html drachen.html baufahrzeuge.html deutschland.html babys.html maerchen.html wetter.html einsatzfahrzeuge.html verkehrsmittel.html nikolaus.html kuchen-suesses.html lesen.html schulanfang.html /usr/share/nginx/html/
COPY stats.html traffic.html kita.html kalender.html impressum.html datenschutz.html /usr/share/nginx/html/
COPY kita-herbst.html /usr/share/nginx/html/
COPY kita-winter.html /usr/share/nginx/html/
COPY robots.txt sitemap.xml /usr/share/nginx/html/
COPY _headers /usr/share/nginx/html/
COPY google7e69cee667102729.html /usr/share/nginx/html/
COPY css /usr/share/nginx/html/css
COPY js /usr/share/nginx/html/js
COPY metadata/legacy-id-aliases.json /usr/share/nginx/html/legacy-id-aliases.json
COPY assets /usr/share/nginx/html/assets

# Render both locales from the same public templates, without runtime writes.
COPY tools/build_english.py tools/en.json tools/coloring-pages-sitemap /usr/local/share/coloring-pages/
RUN python3 /usr/local/share/coloring-pages/build_english.py /usr/share/nginx/html
# Cloudflare Pages guard for the detail routes (invalid ?id= -> real 404).
# Copied after the English build so the staging never treats these as pages;
# the Pages sync ships them in the payload root next to the static site.
COPY functions /usr/share/nginx/html/functions
COPY _routes.json /usr/share/nginx/html/_routes.json
USER 101

EXPOSE 8080
