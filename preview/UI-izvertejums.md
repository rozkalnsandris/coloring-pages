# Ausmalwiese · Ko paturēt jaunajā saskarnē

**Publiskā saskarne pārbaudīta 28. decembrī, privātā testa versija atjaunota 2026. gada 29. decembrī.** Testā ir 845 darbi, 855 drukājamas lapas, 7 kategorijas un 48 tēmas. Sākumlapas pamatdarbības ir atrast, apskatīt un drukāt.

## Secinājums

**Vienam zīmējumam pašreizējā tiešā druka ir pareizā izvēle.** Attēla lapa jau ir priekšskatījums. Izvēloties “Auf A4 drucken” vai “Print on A4”, lietotājam pietiek ar vienu darbību līdz sistēmas drukas dialogam. Vēl viens vietnes priekšskatījums būtu lieks. Lielākais šķērslis ir ceļš līdz zīmējumam un pašai drukas pogai.

Sākumlapas pirmajā ekrānā ir redzams, ka lapas ir bezmaksas. Turpat var meklēt, izvēlēties tēmu vai atvērt vienu no pirmajiem attēliem. Papildu darbības parādās tad, kad tās vajadzīgas. Šis princips atbilst [Nielsen Norman Group sākumlapu vadlīnijām](https://www.nngroup.com/articles/homepage-design-principles/) un [pakāpeniskai papildiespēju atklāšanai](https://www.nngroup.com/articles/progressive-disclosure/).

## Pārbaudītā pieredze publiskajā vietnē

Mērījumi veikti Chromium ar telefona skārienvadības emulāciju un datora skatu. “Sākums” tabulā nozīmē elementa augšējo malu CSS pikseļos, mērot no lapas sākuma. Tie ir konkrētā skata mērījumi. Tie neparāda, cik bieži cilvēki izmanto katru funkciju.

| Pārbaude | Novērojums | Ko mainīt |
| --- | --- | --- |
| Pirmā vizīte 320 × 568 | Statistikas panelis aizsedz meklēšanu un aizņem 325 px jeb 57% no augstuma. Arī pēc tā aizvēršanas pogai trūkst 40 px platuma. | Testā nelietot analītiku. Meklēšanas laukam jāspēj sašaurināties, saglabājot visu pogu. |
| Pirmā vizīte 390 × 844 | Pirmais zīmējums DE ir pie 1514 px, EN pie 1488 px. DE lapas kopējais augstums ap 9523 px. | Viena galerija uzreiz zem meklēšanas un tēmu rindas. |
| Dators 1280 × 800 | Pirmajā skatā redzamas tēmas, kategorijas, liela ilustrācija un divas meklēšanas iespējas. | Kompaktāka ilustrācija, viena meklēšana, galerijas sākums pirmajā ekrānā. |
| Dino Baby 390 × 844 | Drukas pogas sākums pie 818 px. Redzama tikai daļa pogas. | Virs attēla atstāt nosaukumu un būtiskos parametrus. Aprakstu novietot aiz darbībām. |
| Pūce angliski 390 × 844 | Drukas poga sākas pie 1109 px. Vāciski 360 × 640 tā sākas pie 1155 px. | Kompakts lapu pārslēgs. Uz drukas pogas skaidri rādīt lapu skaitu. Lielam skatam nodrošināt tālummaiņu. |
| Tēmas filtrs pēc atgriešanās | Tiere → Dinosaurier → Dino Baby → Atpakaļ. Pirms pārejas 19 rezultāti. Pēc atgriešanās rādīti 118 dzīvnieki, lai gan izvēlnē joprojām ir Dinosaurier. | Saglabāt filtru, meklējumu, atvērto kartīšu skaitu, ritinājumu un fokusu. |
| Meklēšana angliski | “cat” atgrieza 9 rezultātus. Pēc Enter fokuss palika meklēšanas laukā ārpus redzamās daļas. | Pārcelt fokusu uz rezultātu virsrakstu, atstāt iespēju rediģēt vaicājumu un pa vienam noņemt filtrus. |
| Drukas sagatavošanas kļūda | Bloķējot drukas skata kataloga ielādi, rezerves saite parādījās pie 673 px 640 px augstā ekrānā. | Sagatavošanas laikā parādīt statusu. Kļūdas gadījumā piedāvāt atsevišķu PNG lejupielādi un iespēju atkārtot druku. |

[Pārklājumi](https://developers.google.com/search/docs/appearance/avoid-intrusive-interstitials) un [redzams fokuss](https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum.html) ir īpaši būtiski pirmajā vizītē. Galvenajām pogām paredzētu ap 44–52 px lielu skāriena laukumu. [WCAG 2.2 AA kritērijs](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html) nosaka 24 × 24 CSS px minimumu ar izņēmumiem. Lielāks skāriena laukums ir šī projekta dizaina izvēle.

## Funkciju izvērtējums

| Pašreizējā iespēja | Ieteikums testam | Kāpēc |
| --- | --- | --- |
| Logo, sākums, valoda | Paturēt viegli sasniedzamus. | Pārslēdzot DE un EN, jāsaglabā atvērtais darbs, lapa un filtri. Atkārtots “Startseite” uz pašas sākumlapas nav nepieciešams. |
| Liela ilustrācija, daudzkrāsains virsraksts | Samazināt ilustrāciju, paturēt rotaļīgu identitāti un vienu spēcīgu pamatkrāsu. | Zīmējumi uz baltas pamatnes ir galvenais saturs. [Figma 2026](https://www.figma.com/resource-library/web-design-trends/) aprakstītā izteiksmīgā tipografika un krāsas noder virsrakstos. |
| Meklēšana, vācu rakstzīmes, sinonīmi | Paturēt. | “Kaetzchen”, “Kätzchen” un “Katze” nedrīkst kļūt par trim atšķirīgiem strupceļiem. Saglabāt arī angļu vārdus un daudzvārdu meklēšanu. |
| Populārās tēmas un kategoriju režģis | Apvienot īsā tēmu rindā ar skaidri nosauktu izvēli “Mehr” vai “More”. Pilnais saraksts ir viena soļa attālumā. | Pārbaudītajos datos ir 7 kategorijas un 48 tēmas. Visu sarakstu nav ērti iziet pirms pirmā attēla. |
| Kategoriju un tēmu lapas | Paturēt adreses. Rādīt rezultātus pirms garā ievada. | Tiere pirmais attēls pie 745 px, Dinosaurier pie 1116 px. Šīm lapām ir vērtība kā tiešiem meklētāja ieejas punktiem. |
| Vecums un grūtība | Apvienot zem vienas pogas “Filter”. Rādīt tikai pieejamās vērtības un rezultātu skaitu. | 29. decembrī 825 darbi vecumam 3–6, 20 darbi vecumam 4–8. 814 vienkārši, 31 vidējs, 0 detalizētu. Nav pamata piedāvāt tukšu izvēli vai izgudrot vecuma diapazonus. |
| Nejaušs attēls | Paturēt kā nelielu, sekundāru izvēli. | Noder, ja nav konkrēta meklējuma. Tam nav jāaizņem otra lielā poga zem meklēšanas. |
| Jauktā izlase, jaunākie, nedēļas attēls, populārākie un aktuālie | Viena galerija ar 12 sākuma kartītēm. Aiz tās paliek nedēļas zīmējums un seši populārākie ar izlases datumu. Izvēlnē ir īsceļi. | Pieci līdzīgi veidi izvēlēties zīmējumu pagarina sākumlapu. Drukas pogas nospiešana vēl neapliecina fizisku izdruku. |
| Kartīšu atvēršana un pievienošana | Viens liels attēla un virsraksta saites laukums, atsevišķa grāmatzīme vai “+” kolekcijai. | Pašreizējā “Hinzufügen” aizņem pilnu rindu. Sirsniņa pašreizējā vietnē nozīmē publisku reakciju. Neizmantot to reizē diviem mērķiem. |
| “Mehr anzeigen” | Paturēt. Iestrādāt īstas saites uz nākamajām lapām un saglabāt atvērtos rezultātus. | Skatīt [Google ieteikumus par lapošanu](https://developers.google.com/search/docs/specialty/ecommerce/pagination-and-incremental-page-loading). |
| Drukāt, PNG, vairāku lapu darbi | Saglabāt vienu primāro pogu. PNG saglabā konkrēto izvēlēto lapu. | Cilvēkam nav jāizdomā, vai drukās vienu lapu vai komplektu. Piemērs ar 5 lapām. |
| Kolekcija, secība, vāks un ZIP | Paturēt tikai vietējo atlasi līdz 5 lapām, secības maiņu un kopīgu druku. Vāks aizņem vienu lapu. ZIP telefonā pievieno lejupielādi un atarhivēšanu, tādēļ abus izlaidām. | 0/5 var tikt uztverts kā kopējais drukas limits. Kolekcijas 5 lapu robeža attiecas uz vienu komplektu. Pirmsskolas piedāvājumi izmanto šo iespēju. |
| Patīk, skaitītāji, analītika | Privātajā testā izlaist aktīvos statistikas pakalpojumus un piekrišanas pārklājumu. | Tas novērš testa notikumu nokļūšanu publiskajos datos. Par publiskās vietnes statistiku jālemj atsevišķi. |
| Saistītie attēli, kļūdas pieteikšana | Zem darbībām paturēt dažus saistītos darbus. Testā kļūdu var aprakstīt, kopējot darba ID un lapu, bez ziņas sūtīšanas. | Ir noderīgs nākamais solis un problēmas identificēšana. Nedrīkst rādīt neīstu veiksmīgas nosūtīšanas paziņojumu. |
| Kalendārs, Kita, 5 lapu komplekti | Saglabāt izvēlnē un atsevišķajās adresēs. | Tie risina konkrētu plānošanas uzdevumu vecākiem un pedagogiem. Katru komplektu var izdrukāt uzreiz. Esošo atlasi aizstāj tikai pēc apstiprināšanas. |
| Par mums, atbalsts, instrukcijas, sociālie tīkli | Saīsināt un pārvietot uz kājeni. Izlaist tekstu par vēl nepieejamu maksājumu iespēju. | Nav lietderīgi solīt darbību, ko šobrīd nevar veikt. Paturēt kontaktus, Impressum un Datenschutz. |

Saskaņotajā privātajā versijā reakcijas un statistika izslēgtas. [Iepriekšējā produkta izvēle](https://github.com/rozkalnsandris/coloring-pages/blob/de4579484c8bd97b463db7c3e1ca7998843e9f7d/docs/SIMPLE_PRIVACY_RULES_V1.md) paredz publiskās reakcijas. Lēmumu par to izmaiņām produkcijā šis audits nepārraksta.

## Otrais posms telefonam

Atskaites punkts ir [Muse pirmais posms](https://github.com/rozkalnsandris/coloring-pages/pull/826). Saglabājām lapsu, ķepiņas logotipu, divas valodas un tiešo drukas darbību. Lielāko uzlabojumu dod mazāk soļu līdz attēlam un saprotamāka rīcība pēc katra pieskāriena.

| Situācija | Kas tagad jādara |
| --- | --- |
| Bērns grib dinozauru | Sākumā pieskarties “Dinos”. Īsceļu skaits pielāgojas brīvajai vietai. “Mehr” atver septiņas kategorijas ar darbu skaitu un saiti uz visām 48 tēmām. Ja JavaScript ir atslēgts, saite ved uz tēmu direktoriju. |
| Meklējums nav īstais | Labot vārdu turpat virs rezultātiem. Filtru logā pirms apstiprināšanas redzams atbilstošo darbu skaits. Ja nav neviena rezultāta, ir paskaidrojums un iespēja atiestatīt filtrus, saglabājot vārdu. Izvēlēto vecumu un grūtības pakāpi var noņemt atsevišķi. |
| Darbam ir vairākas lapas | Vilkt pa attēlu sāniski vai izmantot numurētās pogas. Pieskāriens attēlam to palielina. PNG saite un valodas pārslēgs seko atvērtajai lapai. Drukas poga norāda, cik lapu izdrukās kopā. [W3C iesaka saglabāt vienkāršu alternatīvu žestiem](https://www.w3.org/WAI/WCAG22/Understanding/pointer-gestures.html). |
| Gribu izdrukāt dažādus darbus | Pieskarties grāmatzīmei. Saglabāto attēlu iezīmē apmale un ķeksītis. No paziņojuma var uzreiz atvērt atlasi. Poga drukai paliek sasniedzama, kamēr ritina garus nosaukumus. Kļūdaini izņemto lapu var atjaunot iepriekšējā vietā līdz kolekcijas loga aizvēršanai. |
| Ierīcei ir mazs ekrāns | Ļoti gari virsraksti aizņem mazāk vietas, saglabājot visus vārdus. Detaļlapā saglabāšanas paziņojums vairs neaizsedz drukas vai PNG pogu. Galvenajai darbībai paliek viss pieejamais platums. |

Valodas izvēle izmanto [pārlūka iebūvēto izvēlni](https://developer.mozilla.org/en-US/docs/Web/API/Popover_API/Using). Pieejama aizvēršana ar Escape un pāreja uz otru valodu arī tad, ja pārlūks šo iespēju neatbalsta. [Pārejas starp lapām](https://developer.chrome.com/docs/web-platform/view-transitions/cross-document) ieslēdzas jau dokumenta sākumā, ja lietotājs nav izvēlējies samazinātu kustību.

## Rezultāts testa versijā

| Elements 390 × 844 skatā | Publiskajā versijā | Sākotnējā testā | Pēc otrā posma |
| --- | ---: | ---: | ---: |
| Pirmā zīmējuma sākums DE | 1 514 px | 413 px | 399 px |
| Pirmā zīmējuma sākums EN | 1 488 px | 407 px | 393 px |
| “Dino Baby” drukas pogas sākums DE | 818 px | 675 px | 675 px |
| Pūces divu lapu darba drukas pogas sākums EN | 1 109 px | 688 px | 688 px |

Skaitļi rāda vertikālo atrašanās vietu CSS pikseļos. Tie ir izkārtojuma mērījumi. Faktisko ātrumu cilvēku telefonos var novērtēt tikai ar atbilstošiem [Core Web Vitals mērījumiem](https://web.dev/articles/vitals).

- **Telefona ekrāns.** Chromium un WebKit pārbaudījām 11 lapas 31 ekrāna izmērā. Visos skatītajos izmēros lapas ietilpa platumā. Atsevišķā pārbaudē vienā un tajā pašā virsraksta izkārtojumā ievietojām katras valodas 840 vienas lapas darbu nosaukumus. Papildus pārbaudījām visus piecus vairāku lapu darbus abās valodās, arī 320 × 568 skatā. Izņemot vienu lapu no kolekcijas, var atcelt šo darbību un turpināt drukāt.
- **Meklēšana un atgriešanās.** Pēc “Tiere → Dinosaurier → Dino Baby → Atpakaļ” atkal redzami 19 dinozauri. “einhoerner” abās valodās saglabā 18 rezultātus. Meklēšana pārvieto fokusu uz rezultātiem. Filtru var noņemt atsevišķi.
- **Valoda.** Detaļlapu pārslēdzot uz otru valodu, saglabājas izvēlētais darbs un lappuse. Vācu alfabēta vingrinājumā ar K uz papīra paliek “Katze” un “Käse”. Angļu virsraksts tagad parāda vācu vārdus, lai bērnam nebūtu jāmācās K no angļu vārdiem “cat” un “cheese”.
- **Druka.** Izvēlētās [PNG lapas tiek sagatavotas](https://developer.mozilla.org/en-US/docs/Web/API/HTMLImageElement/decode) un vietne vienreiz izsauc [sistēmas drukas dialogu](https://developer.mozilla.org/en-US/docs/Web/API/Window/print). Jauna cilne vai otra priekšskatījuma poga nav vajadzīga. PDF pārbaudēs ar 1, 2, 3 un 5 lapām saglabāta A4 orientācija, arī jauktajā Kita komplektā. Drukas kājene tagad atbilst dzīvajai vietnei: zīmols ar adresi, aicinājums “Noch mehr Ausmalbilder? Einfach scannen!” un modernais punktu QR, kura payload ir skaitītais redirects /q (EN: /en/q).
- **Kļūdas un atgriešanās.** Ja pūces darba otrās drukas lapas ielāde neizdodas, drukas dialogs neatveras un lietotājs redz abas lejupielādes saites. Pēc atkārtota mēģinājuma sagatavojas abas lapas. Pēc pārejas no paplašinātas galerijas uz zīmējumu un atpakaļ paliek visas 36 atvērtās kartītes un iepriekšējā ritinājuma vieta.
- **Ielāde.** Pirmās kartītes un to saites jau ir HTML. Telefona sākumskata pārbaudē ielādējās četri JavaScript moduļi. Pilns meklēšanas saraksts, kolekcijas dati, drukas kods un drukas PNG ielādējas tikai pēc vajadzības. Sk. [JavaScript sadalīšanu](https://web.dev/learn/performance/code-split-javascript) un [attēlu atlikto ielādi](https://web.dev/articles/browser-level-image-lazy-loading).
- **SEO.** Abās valodās ir savs virsraksts, apraksts, kanoniskā adrese, savstarpējās [hreflang saites](https://developers.google.com/search/docs/specialty/international/localized-versions), attēlu apraksti un strukturētie dati. Pārbaudīti visi 1 017 lapu pāri. Privāto testu apzināti aizsargā [noindex](https://developers.google.com/search/docs/crawling-indexing/block-indexing) un piekļuves ierobežojums lokālajā tīklā.
- **Pārnesamība.** Pārbaudītas 2 034 satura lapas un abas kļūdas lapas. Paredzamais pilnā eksporta apjoms ir 4 619 faili, tostarp 2 555 publiski attēlu faili. [Cloudflare Pages robežas](https://developers.cloudflare.com/pages/platform/limits/) pārbaudītas pēc failu skaita un lielākā faila apjoma. Ierobežotā eksportā ar 22 darbiem pārbaudīti arī maršruti un drukas attēli vietējā Pages emulatorā. [Izveides apraksts](README.md) atrodas pie koda.

## Kas jāvērtē, lietojot telefonu

Pārbaudēs lietota skārienvadības emulācija Chromium un WebKit, pārtverts drukas izsaukums un analizēti A4 PDF. Automātiskajā pieejamības pārbaudē 23 lapu un dialogu stāvokļos abos pārlūkos rīks neatrada pārkāpumus. Tas vēl neapliecina lietošanu ar īstu ekrāna lasītāju vai konkrēta printera darbību.

Pirmajā izmēģinājumā vērts vērot, vai cilvēks bez norādēm atver attēlu un atrod drukas pogu. Otrajā reizē var iedot uzdevumu izdrukāt divus dažādus darbus kopā. Vērts pārbaudīt, vai cilvēks atpazīst grāmatzīmi un pats atrod iespēju atjaunot kļūdaini izņemtu lapu. Pirms publiskas pārcelšanas īpaši jāpārbauda [iPhone drukas dialogs](https://support.apple.com/en-us/109349), Android drukas pakalpojums, papīra orientācija un reālie printera malu ierobežojumi.
