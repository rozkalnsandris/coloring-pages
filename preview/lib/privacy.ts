import { translate } from '../assets/shared.mjs';
import type { Lang } from './catalog.ts';

// Keep each paragraph alongside its translation. The old application has
// different analytics and controls, so its privacy page cannot be reused.
export function privacy(lang: Lang, contact: string): string {
  const t = translate(lang);
  return `<h1>${t('Datenschutzerklärung', 'Privacy policy')}</h1>
    <p>${t(
      'Du kannst ohne Konto Vorlagen suchen, herunterladen und drucken. Hier erfährst du, welche Daten dabei anfallen und was mit einer Fehlermeldung passiert.',
      'You can find, download and print activities without an account. Here we explain what data we process when you visit the site or report a problem.',
    )}</p>

    <h2>${t('1. Verantwortlicher', '1. Data controller')}</h2>
    ${contact}

    <h2>${t('2. Betrieb und Sicherheit', '2. Hosting and security')}</h2>
    <p>${t(
      'Wir nutzen Cloudflare, um Ausmalwiese bereitzustellen und vor Missbrauch zu schützen. Bei einem Aufruf werden unter anderem IP-Adresse, Zeitpunkt, angeforderte Adresse, HTTP-Status und Browserangaben verarbeitet. Für Sicherheitsprüfungen kann Cloudflare ein Cookie wie <code>cf_clearance</code> setzen.',
      'We use Cloudflare to deliver Ausmalwiese and protect it from abuse. When you visit, connection data such as your IP address, the time, the requested URL, the HTTP status and browser information are processed. Cloudflare may set a cookie such as <code>cf_clearance</code> for security checks.',
    )}</p>
    <p>${t(
      'Unser berechtigtes Interesse ist der sichere und zuverlässige Betrieb der Website (Art. 6 Abs. 1 lit. f DSGVO).',
      'Our legitimate interest is to keep the site secure and reliable (Article 6(1)(f) GDPR).',
    )}</p>

    <h2>${t('3. Besucherzahlen', '3. Visitor counts')}</h2>
    <p>${t(
      'Um zu verstehen, wie viele Menschen unser Angebot nutzen, zählen wir unterschiedliche Besucher pro Tag, Woche und Monat auf dem Server. Für diese Zählung verwenden wir keine Cookies und speichern nichts in deinem Browser.',
      'To understand how many people use the site, we count distinct visitors on the server each day, week and month. This count uses no cookies and stores nothing in your browser.',
    )}</p>
    <p>${t(
      'Aus IP-Adresse, Browserkennung (User-Agent) und Zeitraum erzeugen wir mit einem geheimen Schlüssel einen Prüfwert (HMAC-SHA-256). Die Zählung speichert in Cloudflare D1 nur den Prüfwert für den jeweiligen Zeitraum, keine IP-Adresse. Beim nächsten Abgleich nach Ende des Zeitraums löschen wir die Prüfwerte. Die Gesamtzahl bleibt erhalten.',
      'We use a secret key to generate a separate hash (HMAC-SHA-256) from your IP address, browser identifier (user agent) and each time period. For the count, Cloudflare D1 stores the hash for that period without the IP address. The next update after the period ends deletes those hashes and keeps the total.',
    )}</p>
    <p>${t(
      'Unser berechtigtes Interesse ist, das Angebot anhand seiner Reichweite zu verbessern (Art. 6 Abs. 1 lit. f DSGVO). Aus den Zählungen erstellen wir keine Werbeprofile.',
      'Our legitimate interest is to improve the site based on its reach (Article 6(1)(f) GDPR). We do not use the counts to build advertising profiles.',
    )}</p>

    <p>${t(
      'Darüber hinaus kannst du in eine optionale Besuchsstatistik einwilligen. Nur mit deiner Zustimmung erfassen wir mit unserem selbst betriebenen GoatCounter (gc.rozkalns.net), welche Seiten besucht werden, woher ein Besuch kommt (Referrer), aus welchem Land und in welcher Sitzung. GoatCounter verwendet keine Cookies, und wir geben diese Daten nicht an Dritte weiter. Rechtsgrundlage ist deine Einwilligung (Art. 6 Abs. 1 lit. a DSGVO); ohne sie findet diese Statistik nicht statt und die Website funktioniert vollständig.',
      'You can also consent to optional visitor statistics. Only with your consent do we use our self-hosted GoatCounter (gc.rozkalns.net) to record which pages are visited, where a visit comes from (the referrer), which country it is from and which session it belongs to. GoatCounter uses no cookies, and we do not share this data with third parties. The legal basis is your consent (Article 6(1)(a) GDPR); without it, these statistics are not collected and the site works in full.',
    )}</p>

    <h2>${t('4. Bildauswahl, Sammlung und Druck', '4. Picture selection, collection and printing')}</h2>
    <p>${t(
      'Damit du beim nächsten Besuch andere Bilder siehst, merkt sich dieser Tab im <code>sessionStorage</code> die Kennungen der letzten acht zufällig vorgeschlagenen Bilder. Beim Sprachwechsel bleibt die Auswahl gleich. Mit dem Ende der Tab-Sitzung wird diese Liste gelöscht.',
      'To show different pictures on your next visit, this tab keeps the IDs of the last eight randomly suggested pictures in <code>sessionStorage</code>. Switching languages keeps the same pictures. The list expires when the tab session ends.',
    )}</p>
    <p>${t(
      'Wenn du Vorlagen sammelst, merkt sich dieser Tab die Kennungen und Seitenzahlen von bis zu fünf Blättern im <code>sessionStorage</code>. So bleibt deine Auswahl auch nach einem Sprachwechsel erhalten. Du kannst sie in der Sammlung löschen. Sie endet mit der Sitzung des Tabs. Zum Drucken lädt dein Browser die gewählten Bilder und öffnet den Druckdialog.',
      'When you save sheets, this tab stores the activity IDs and page numbers for up to five sheets in <code>sessionStorage</code>. This keeps your selection when you switch languages. You can clear it in the collection. It expires when the tab session ends. To print, your browser loads the selected images and opens the print dialog.',
    )}</p>

    <p>${t(
      'Druckaktionen zählen wir als reine Summenzähler pro Vorlage, unabhängig von der optionalen Besuchsstatistik: Übermittelt wird nur die Kennung der Vorlage. Dafür verwenden wir keine Cookies, keine dauerhafte Browserkennung und kein Fingerprinting. Zur Missbrauchsbegrenzung verarbeitet der vorgeschaltete Ratenbegrenzer deine IP-Adresse nur kurzzeitig; sie wird nicht in der Zähldatenbank gespeichert. Rechtsgrundlage ist unser berechtigtes Interesse an einem zuverlässigen, missbrauchsgeschützten Betrieb und daran zu verstehen, welche Vorlagen genutzt werden (Art. 6 Abs. 1 lit. f DSGVO).',
      'We count print actions as plain aggregate totals per picture, independently of the optional visitor statistics: only the picture ID is transmitted. We use no cookies, no persistent browser identifier and no fingerprinting for this. To limit abuse, the upstream rate limiter processes your IP address only briefly; it is not stored in the counting database. The legal basis is our legitimate interest in reliable, abuse-protected operation and in understanding which pictures are used (Article 6(1)(f) GDPR).',
    )}</p>

    <h2 id="report">${t('5. Fehler melden', '5. Reporting a problem')}</h2>
    <p>${t(
      'Eine Meldung ist freiwillig. Erst wenn du auf „Melden“ drückst, erhalten wir über den E-Mail-Dienst von Cloudflare die Kennung der Vorlage, die Seitenzahl und den gewählten Grund. Bei „Anderer Fehler“ kannst du bis zu 200 Zeichen ergänzen. Bitte gib keine persönlichen Daten an, auch keine Namen von Kindern.',
      'Reporting a problem is optional. Only when you press “Report” do we receive the activity ID, page number and selected reason by email through Cloudflare. If you choose “Another problem”, you can add up to 200 characters. Please leave out personal information, including children’s names.',
    )}</p>
    <p>${t(
      'Wir nutzen die Meldung, um den Fehler zu prüfen und zu beheben. Das ist unser berechtigtes Interesse (Art. 6 Abs. 1 lit. f DSGVO). Sobald wir die Meldung bearbeitet haben, löschen wir die E-Mail aus unserem Postfach.',
      'We use the report to investigate and fix the problem. This is our legitimate interest (Article 6(1)(f) GDPR). Once we have dealt with the report, we delete the email from our mailbox.',
    )}</p>

    <h2>${t('6. Deine Rechte', '6. Your rights')}</h2>
    <p><strong>${t(
      'Du kannst der Verarbeitung auf Grundlage berechtigter Interessen aus Gründen, die sich aus deiner besonderen Situation ergeben, jederzeit widersprechen.',
      'You can object at any time to processing based on legitimate interests for reasons relating to your particular situation.',
    )}</strong></p>
    <p>${t(
      'Du kannst außerdem nach Maßgabe der gesetzlichen Voraussetzungen Auskunft, Berichtigung, Löschung, Einschränkung der Verarbeitung und Datenübertragbarkeit verlangen. Nutze dafür die Kontaktdaten in Abschnitt 1. Du kannst dich auch bei einer Datenschutzaufsichtsbehörde beschweren.',
      'Where applicable, you can also request access to your data, correction, erasure, restriction of processing and data portability. Please use the contact details in section 1. You can also lodge a complaint with a data protection authority.',
    )}</p>`;
}
