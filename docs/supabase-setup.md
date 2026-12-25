# Supabase einrichten (einmalig, ca. 10 Minuten)

Ohne diese Schritte bleibt die Cloud-Synchronisation aus: In `index.html` stehen `CLOUD.url` und `CLOUD.key` leer, die Karte «Облако» im Profil erscheint nicht, die App arbeitet wie bisher nur lokal.

## 1. Projekt anlegen

1. Auf https://supabase.com mit GitHub oder E-Mail anmelden (kostenloser Plan genügt).
2. «New project»: Name `iron-level`, ein starkes Datenbank-Passwort (im Passwortmanager ablegen, die App braucht es nicht), **Region: Central EU (Frankfurt)**. Die EU-Region ist wichtig für die DSGVO.
3. Warten, bis das Projekt bereit ist (ca. 2 Minuten).

## 2. Tabellen und Zugriffsregeln erzeugen

1. Links «SQL Editor» → «New query».
2. Den gesamten Inhalt von `supabase/schema.sql` einfügen und «Run» drücken. Das Skript darf beliebig oft laufen.
3. Unter «Table Editor» müssen jetzt `profiles` und `workouts` stehen, jeweils mit dem Hinweis «RLS enabled». Ohne diese Regeln würde jeder Nutzer fremde Daten sehen, deshalb nicht überspringen.

## 3. Anmeldung per Code einstellen

Die App meldet per **Code aus der E-Mail** an, nicht per Link (ein Link würde in Safari statt in der Home-Bildschirm-App öffnen).

1. «Authentication» → «Sign In / Providers»: «Email» ist aktiv, «Confirm email» kann an bleiben.
2. «Authentication» → «Email Templates» → «Magic Link»: Betreff und Text so ändern, dass die Mail den Code enthält. Die App gibt es auf Russisch, Deutsch und Englisch, die Mail ist deshalb für alle auf Englisch:
   - Subject: `Your Iron Level sign-in code`
   - Body:
     ```html
     <h2>Iron Level</h2>
     <p>Your sign-in code:</p>
     <p style="font-size:28px;letter-spacing:4px;font-weight:600">{{ .Token }}</p>
     <p>The code is valid for a short time and works only once. If you did not ask to sign in, just ignore this e-mail.</p>
     ```
   Das Template «Confirm sign up» genauso ändern (gleicher Betreff, gleicher Text), denn der erste Login läuft darüber. (Im Projekt am 2026-11-11 so eingetragen.)
3. «Authentication» → «URL Configuration»: Als «Site URL» `https://rs853211-dot.github.io/iron-level/` eintragen.
4. Hinweis zum Versand: Der eingebaute Mailversand von Supabase ist stark begrenzt (2 Mails pro Stunde, Stand Dezember 2026) und liefert nur an Adressen im Projektteam. Für dich als Besitzer reicht das. Damit sich auch andere per E-Mail anmelden können, Abschnitt 7 erledigen.

## 4. Schlüssel in die App eintragen

1. «Project Settings» → «API Keys» (oder «Data API»): **Project URL** (`https://xxxx.supabase.co`) und den **publishable key** (`sb_publishable_…`, älter: `anon`) kopieren.
2. In `index.html` die Zeile `const CLOUD={url:"",key:""};` ausfüllen.
3. **Nie** den `service_role`- oder `secret`-Key eintragen. Der publishable key darf öffentlich im Repo stehen, weil die Zugriffsregeln (RLS) die Daten schützen.

## 5. Prüfen

1. App öffnen → Profil → «Cloud» → E-Mail eingeben → «Code anfordern» → Code eintippen → «Anmelden» (auf Russisch: «Облако» → «Получить код» → «Войти»).
2. Eine Trainingseinheit speichern. In Supabase unter «Table Editor» → `workouts` erscheint nach wenigen Sekunden eine Zeile.
3. Auf einem zweiten Gerät (oder im Browser) anmelden: Die Daten erscheinen dort.
4. Eine Einheit auf Gerät A löschen: Sie verschwindet auf Gerät B nach der nächsten Synchronisation.

## 6. Gruppe einschalten (ca. 3 Minuten)

In der App unter «Fortschritt → Gruppe» sehen die Mitglieder einer Gruppe, wie die anderen trainieren. Wer beitritt, braucht nur den Gruppencode und keine E-Mail. Dafür im Supabase-Projekt einmal:

1. «SQL Editor» → «New query»: den ganzen Inhalt von `supabase/schema.sql` einfügen und «Run» drücken. Das Skript darf mehrfach laufen, vorhandene Daten bleiben. Neu darin sind die Gruppen und `delete_my_account()` für «Konto löschen».
2. «Authentication» → «Sign In / Providers» → «Allow anonymous sign-ins» einschalten und speichern. Damit bekommt ein Mitglied ohne E-Mail ein namenloses Konto, das nur auf seinem Handy gilt.
3. In der App mit der eigenen E-Mail anmelden, «Fortschritt → Gruppe → Gruppe gründen», dann «Einladen».

Was die Gruppe sieht: Name, Programm, Trainings der letzten 8 Wochen. Nicht: Körpergewicht, Größe, Alter, E-Mail. Der Gründer kann Mitglieder entfernen, der Code ändert sich dabei. Tritt er aus, löst sich die Gruppe auf. Höchstens 30 Personen.

## 7. E-Mail-Login für andere öffnen (nur bei Bedarf, ca. 10 Minuten)

Für die Gruppe ist das nicht nötig. Es lohnt sich, wenn auch andere ihre Daten in der Cloud sichern oder eine eigene Gruppe gründen sollen.

Ohne diesen Schritt bekommt nur das Projektteam einen Code. Alle anderen sehen den Hinweis, dass der Login noch nicht offen ist, und nutzen die App ohne Cloud. Verloren geht dabei nichts.

Der einfachste Weg ohne eigene Domain ist ein eigenes Gmail-Konto nur für die App (die Empfänger sehen diese Adresse als Absender, deshalb nicht das private Konto nehmen):

1. Gmail-Konto anlegen, zum Beispiel mit «ironlevel» im Namen, und unter https://myaccount.google.com/security die Bestätigung in zwei Schritten einschalten.
2. Auf https://myaccount.google.com/apppasswords ein App-Passwort «Supabase» erzeugen (16 Zeichen). Es kommt nur in Supabase hinein, nie ins Repo und nie in einen Chat.
3. Supabase → «Authentication» → «Emails» → «SMTP Settings» → «Enable Custom SMTP»:
   - Sender email: die neue Gmail-Adresse, Sender name: `Iron Level`
   - Host: `smtp.gmail.com`, Port: `587` (für kostenlose Gmail-Konten zuverlässiger als 465)
   - Username: die Gmail-Adresse, Password: das App-Passwort
4. «Authentication» → «Rate Limits»: Mails pro Stunde auf `100` setzen.
5. Prüfen: In der App mit einer Adresse anmelden, die nicht im Projektteam ist (auch im Spam nachsehen), dann «Konto löschen».

Wächst die Zahl der Nutzer, ist ein Maildienst mit eigener Domain (Resend, Brevo) zuverlässiger, weil Gmail die Zahl der Mails pro Tag begrenzt.

## Kosten

Kostenloser Plan: 500 MB Datenbank und 50 000 aktive Nutzer pro Monat, für diese App um ein Vielfaches mehr als nötig (ein Trainingsjahr wiegt unter 1 MB). Auf dem kostenlosen Plan wird ein Projekt nach einer Woche ohne Aktivität pausiert (die Daten bleiben, ein Klick im Dashboard weckt es auf). Pro-Plan ab ca. 25 USD pro Monat nur bei Bedarf. Preise vor der Entscheidung auf supabase.com/pricing prüfen.

## Wie die Synchronisation funktioniert (Kurzfassung)

- Die App arbeitet immer aus `localStorage` (auch offline im Fitnessstudio). Die Cloud ist eine zweite Kopie.
- Sync: Änderungen seit dem letzten Abruf holen, zusammenführen (eine neuere lokale Änderung gewinnt gegen die Server-Zeile, sonst gewinnt der Server), Geändertes hochladen. Eine gelöschte Einheit wird als «Tombstone» gespeichert, damit das Löschen auch andere Geräte erreicht.
- Zeitstempel auf dem Server setzt die Datenbank, nicht die Uhr des Telefons.
- Die Zusammenführung steht in `cloudMerge()` und ist durch `tests/cloud.test.js` abgesichert.
- Abmelden löscht keine lokalen Daten. Beim nächsten Anmelden wird neu zusammengeführt (Vereinigung beider Seiten).
