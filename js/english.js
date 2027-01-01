// English view and availability check for the German detail page. Keep the public catalogue and stable IDs
// unchanged. Every fresh read (including print and ZIP) uses the same view.
(() => {
  const labels = {
    "essen-natur": "Food & nature", rettungshunde: "Rescue dogs", seasonal: "Seasons",
    natur: "Nature", alltag: "Everyday life", ausschneiden: "Cut and paste", autos: "Cars",
    babys: "Babies", baufahrzeuge: "Construction vehicles", berufe: "Jobs", blockwelt: "Block world",
    buchstaben: "Letters", deutschland: "Germany", drachen: "Dragons",
    einsatzfahrzeuge: "Emergency vehicles", farben: "Colors", haustiere: "Pets", kirche: "Church",
    "kuchen-suesses": "Cakes & sweets", lebensraeume: "Habitats", lesen: "Reading",
    maerchen: "Fairy tales", menschen: "People", schulanfang: "Back to school",
    tanzen: "Dancing", tierwissen: "Animal facts", verkehrsmittel: "Transportation",
    wetter: "Weather", wildtiere: "Wild animals",
    tiere: "Animals", fahrzeuge: "Vehicles", alphabet: "Alphabet",
    lernen: "Learning", figuren: "Characters & heroes", jahreszeiten: "Seasons & holidays",
    winter: "Winter", fasching: "Carnival", fruehling: "Spring", ostern: "Easter",
    muttertag: "Mother’s Day", sommer: "Summer", halloween: "Halloween", herbst: "Autumn",
    "sankt-martin": "St. Martin’s Day", advent: "Advent", nikolaus: "St. Nicholas Day",
    weihnachten: "Christmas", obst: "Fruit", gemuese: "Vegetables", dinosaurier: "Dinosaurs",
    bauernhof: "Farm", weltraum: "Space", blumen: "Flowers", meerestiere: "Sea animals",
    sport: "Sports", einhoerner: "Unicorns", monster: "Monsters", "zahlen-lernen": "Learning numbers",
  };

  // The runtime catalogue can override any initial title or withdraw it with null.
  const pictures = globalThis.AusmalEnglishTitles;

  function sharedTitle(entry, hasPages, count) {
    if (!Object.hasOwn(pictures, entry.id)) return null;
    const item = pictures[entry.id];
    const counting = Array.isArray(entry.topics) && entry.topics.includes("zahlen-lernen");
    if (typeof item === "string") {
      if (hasPages || counting || ["alphabet", "lernen"].includes(entry.category)) return null;
      return item;
    }
    if (entry.category !== item.category || counting !== Boolean(item.counting) ||
        hasPages !== Boolean(item.pages) || count !== (item.pages ?? 1)) return null;

    // These sheets were reviewed at their unversioned preview paths. Replacements
    // need a new review or an explicit catalogue translation.
    const sheets = hasPages ? entry.pages : [entry];
    const base = "/media/" + entry.id + "/preview";
    // A reviewed multi-page sheet may later be replaced at the INDEXED hashed
    // preview spelling from activity-media.js (canonical seven-digit ID,
    // multi-page, root-relative, full 64-hex hash) -- e.g. 6828876 page 3,
    // replaced by the owner on 2026-12-21. Accept exactly that grammar as
    // well as the original unversioned path. Single-page previews must
    // still match the reviewed unversioned path exactly.
    return sheets.every((sheet, i) => {
      if (sheet?.preview === base + (hasPages ? "-" + (i + 1) : "") + ".webp") return true;
      if (!hasPages || count < 2 || !/^[0-9]{7}$/.test(entry.id)) return false;
      const prefix = base + "-" + (i + 1) + "-";
      return typeof sheet?.preview === "string" && sheet.preview.startsWith(prefix) &&
        sheet.preview.endsWith(".webp") &&
        /^[a-f0-9]{64}$/.test(sheet.preview.slice(prefix.length, -".webp".length));
    }) ? item.title : null;
  }

  function localize(entry) {
    const id = entry?.id;
    if (typeof id !== "string" || id.length > 80 || /[\r\n]/.test(id) || !/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(id)) return null;
    const hasPages = Object.hasOwn(entry, "pages");
    const count = hasPages ? entry.pages?.length : 1;
    if (hasPages && (!Array.isArray(entry.pages) || !count || count > 12)) return null;
    let en = entry.translations?.en;
    if (!Object.hasOwn(entry.translations ?? {}, "en")) {
      en = { title: sharedTitle(entry, hasPages, count), artwork: "shared" };
    }
    if (typeof en?.title !== "string" || !en.title.trim()) return null;

    // A catalogue translation that carries only text (the shape the catalog
    // merger writes, e.g. {title}) declares no artwork of its own. Treat it
    // as a shared-artwork overlay: title (and character) come from the
    // translation, all media from the German record.
    const declaresMedia = Object.hasOwn(en, "artwork") ||
      ["thumb", "preview", "print", "pages"].some(key => Object.hasOwn(en, key));
    if (!declaresMedia) en = { ...en, artwork: "shared" };

    // Never inherit a missing English file from the German record.
    const shared = en.artwork === "shared";
    const source = shared ? entry : en;
    const media = globalThis.AusmalActivityMedia;
    function image(url, role) {
      return typeof url === "string" && !/[\r\n]/.test(url) &&
        new RegExp("^/?media/" + id + "/" + role + "(?:-[a-f0-9]{64})?\\.webp$").test(url);
    }
    if (!image(source.thumb, "thumb")) return null;
    const root = url => url.startsWith("/") ? url : "/" + url;
    const record = {
      ...entry, language: "en", title: en.title.trim(), character: en.character || "",
      thumb: root(source.thumb), preview: source.preview, print: source.print,
    };
    // Older entries use German registry terms to infer topics before display.
    if (!Array.isArray(entry.topics)) {
      record.legacyTopicText = `${entry.title || ""} ${entry.character || ""}`;
    }
    if (hasPages) {
      const pages = media.indexedPages({ id, pages: source.pages });
      if (pages.length !== count) return null;
      record.pages = pages;
      record.preview = pages[0].preview;
      record.print = pages[0].print;
    } else {
      if (Object.hasOwn(source, "pages") || !image(source.preview, "preview")) return null;
      record.preview = root(source.preview);
      record.print = media.printMedia(source.print, id, 1, 1);
      if (!record.print) return null;
    }
    if (!shared) {
      const original = hasPages ? entry.pages : [entry];
      const same = (a, b) => typeof b !== "string" || a === root(b);
      if (same(record.thumb, entry.thumb) || (record.pages || [record]).some((p, i) =>
        same(p.print, original[i]?.print) || same(p.preview, original[i]?.preview))) return null;
    }
    return record;
  }

  async function read(response) {
    if (response.redirected) throw new Error("Unexpected redirect");
    const data = await response.json();
    const path = new URL(response.url).pathname;
    if (path === "/catalog.json") {
      if (!Array.isArray(data)) throw new Error("Invalid catalogue");
      const seen = new Set();
      const duplicates = new Set();
      for (const row of data) {
        if (seen.has(row?.id)) duplicates.add(row?.id);
        seen.add(row?.id);
      }
      return data.filter(row => !duplicates.has(row?.id)).map(localize).filter(Boolean);
    }
    if (path === "/topics.json" || path === "/categories.json") {
      for (const item of data.topics || data.categories || []) {
        if (typeof item?.label === "string" && item.label.trim() && Object.hasOwn(labels, item.id)) {
          item.label = labels[item.id];
        }
      }
      return data;
    }
    if (path === "/category-topics.json") return data;
    throw new Error("Unexpected resource");
  }

  function categoryLabel(id) {
    return Object.hasOwn(labels, id) ? labels[id] : "Coloring pages";
  }

  globalThis.AusmalEnglish = Object.freeze({ read, localize, categoryLabel });
})();
