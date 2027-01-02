# Changelog

## 0.85.0
- **Neu – „Jetzt desinfizieren“** (Übersicht → Warmwasser): startet die Desinfektion sofort, zum Beispiel wenn zum Termin niemand zu Hause ist. Danach hast du 3 Stunden zum Spülen der Leitungen, wie nach einer Rückkehr. Vorsicht: Das Wasser wird bis etwa 76 °C heiß, und die Räume bekommen 35 bis 50 Minuten keine Wärme.
- **Der Termin danach entfällt**, wenn er höchstens 3 Tage später liegt und die Desinfektion gelungen ist. Das gilt auch nach einer nachgeholten. Die Kachel „Nächste Desinfektion“ zeigt dann gleich den Termin danach.

## 0.84.8
- **Behoben – zu lange Pausen trotz kalter Räume:** Lief der Brenner lange durch, sperrte HeatPilot den nächsten Start trotzdem für 25 Minuten, weil die Räume die Wärme angeblich nicht abnehmen. Jetzt zählt, wie lange der Brenner wirklich lief: Warten Räume auf Wärme, sind es 15 Minuten. Taktet der Kessel, bleibt es bei 25.

## 0.84.7
- **Behoben – kaltes Haus nach der Rückkehr:** Die nachgeholte Desinfektion begann sofort bei der Ankunft und nahm den Räumen 35 bis 50 Minuten die Wärme. Jetzt gehen die Räume vor: Fehlt ihnen im Mittel mehr als 1 °C, wartet die Desinfektion, höchstens 4 Stunden. Das gilt auch für den wöchentlichen Termin. Eine Mitteilung sagt dir, wann sie spätestens kommt – bis dahin möglichst nicht duschen oder baden.
- **Behoben:** Nach jeder Desinfektion hielt HeatPilot das Heizen zu lange an, weil der Schalter am Kessel eine volle Stunde an bleibt. Jetzt heizt es 3 Minuten nach dem Ende weiter.
- **Spülphase:** Kein zweites Aufheizen, solange das Haus kalt ist.

## 0.84.6
- **Einstellungen → Räume:** Thermostate, Fenster, Türen und Raumsensoren haben ein Suchfeld statt der langen Auswahlliste. Du suchst nach Bereich, Name oder Entität, siehst den aktuellen Wert und fügst das Gerät mit einem Tipp hinzu.
- Ohne Eingabe zeigt die Liste nur passende Geräte. Alle anderen findet die Suche.

## 0.84.5
- **Zwei Personen im selben Auto:** Der Abgleich der beiden Handys gilt nur noch, wenn beide in der letzten Stunde denselben Weg hatten. Zufällig gleich weit weg zu sein, reicht nicht mehr.

## 0.84.4
- **Ankunft laut GPS:** HeatPilot rechnet nie mehr mit über 130 km/h (Luftlinie), auch nicht nach einem Sprung oder einem falschen Standort. Hat ein Handy lange nichts gemeldet, zählt der Sprung über bis zu eine Stunde.
- **Zwei Personen im selben Auto:** Sind beide gleich weit weg, gilt die Ankunft des Handys, das öfter neue Standorte meldet. Ein Handy im Stromsparmodus löst so kein Vorheizen mehr aus.

## 0.84.3
- **Behoben:** Ein Update oder Neustart brach das Heizen im leeren Haus ab, wenn der kälteste Raum schon wieder über 15,5 °C lag. Läuft der Brenner gerade, macht der Heizlauf jetzt weiter, bis jeder Raum sein Soll hat.

## 0.84.2
- **Heizlauf im leeren Haus:** Die Ventile bleiben jetzt ganz offen, bis jeder Raum sein Soll erreicht hat. Bisher war schon bei 40 °C Vorlauf Schluss, oder die Ventile drosselten mitten im Aufheizen – dann schaltete der Kessel ab, obwohl der kälteste Raum noch zu kalt war.
- **Behoben:** Eine Fahrt zu einem anderen Ziel heizte Speicher und Räume, obwohl niemand heimkam. Zwei Ursachen: HeatPilot rechnete für den kalten Speicher mit einer Stunde Ladezeit, gebraucht werden rund 25 Minuten. Und ein Handy, das eine halbe Stunde nichts gemeldet hatte, sah nach seinem Sprung viel zu schnell aus.
- **Warmwasser vor der Ankunft** startet jetzt später: Es zählt, wie lange der Kessel aus einem ähnlich kalten Speicher wirklich gebraucht hat, plus 15 Minuten Puffer. Bis dahin gehört der Kessel den Räumen, die brauchen länger. Auf dem echten Heimweg ist das Wasser weiter rechtzeitig warm.

## 0.84.1
- **Behoben:** Der gemeinsame Heizlauf im leeren Haus brach sich selbst ab. Wird der Heizkörper warm, zieht er kalte Bodenluft am Thermostat vorbei, und die Anzeige fällt kurz. HeatPilot hielt den Raum dann für zu kalt und ging zurück zur gewohnten Regelung. Jetzt läuft der Heizlauf weiter, erst ab 2,5 °C unter Soll greift die Sicherheit.

## 0.84.0
- **Live:** Den Zeitraum stellst du jetzt mit einem Schieberegler ein – von 1 Stunde bis 7 Tage, auch 48 und 72 Stunden.
- **Live:** Ab 2 Tagen stehen Wochentage an der Achse, mit einer Linie um Mitternacht. Antippen nennt Tag, Datum und Uhrzeit.
- **Live:** Brenner, Pumpe und Ventile werden ab 2 Tagen gemittelt gezeichnet, Gas ab 4 Tagen je Tag.
- **Behoben:** Unter „Anwesenheit“ überdeckten sich bei 3 und 7 Tagen die Uhrzeiten an der Achse.

## 0.83.1
- **Protokoll berichtigt:** Nimmt der Kessel im leeren Haus statt 15 °C nur 30 °C an, steht dort jetzt „übernommen 30 °C“. Bisher erschien das rot als „nicht übernommen 15 °C“, obwohl alles in Ordnung war.

## 0.83.0
- **Spülphase nach langer Abwesenheit:** Ist die nachgeholte Desinfektion fertig, schickt HeatPilot „jetzt die Leitungen spülen“. In den nächsten 3 Stunden heizt der Kessel einmal sofort wieder auf 70 °C, wenn der Speicher beim Spülen oder Baden unter 60 °C fällt.
- **Desinfektion erst, wenn jemand da ist:** Auf der Heimfahrt heizt der Kessel nur die Räume und das Warmwasser auf Komfort. Bisher konnte die nachgeholte Desinfektion schon vor der Ankunft starten.
- **Behoben:** Die Mitteilung zur nachgeholten Desinfektion nannte 70 °C. Der Kessel heizt aber etwas weiter, jetzt steht dort „bis etwa 76 °C“.

## 0.82.1
- **Warmwasser im leeren Haus:** Macht der Kessel aus 15 °C von selbst 30 °C, bleibt es jetzt dabei. Bisher stellte HeatPilot das Soll danach wieder auf 35 °C. Mit 30 °C lädt der Kessel erst, wenn der Speicher unter 25 °C fällt.

## 0.82.0
- **Warmwasser im leeren Haus:** Ist niemand da, kühlt der Speicher ganz aus, statt auf 30–35 °C gehalten zu werden. Vor der Ankunft heizt HeatPilot rechtzeitig wieder auf.
- **Desinfektion:** Ist das Haus seit mindestens 24 h leer oder Urlaub, fällt der Termin aus. HeatPilot holt ihn bei der Rückkehr nach und schickt dazu eine Mitteilung, weil das Wasser dann bis 70 °C heiß wird.
- **Sicher:** Nimmt der Kessel das tiefe Soll nicht an, gilt wieder das eingestellte Minimum, ohne Fehlermeldung.

## 0.81.0
- **Gemeinsamer Heizlauf im leeren Haus:** Ist niemand da, heizen alle Räume zusammen, statt dass der Kessel taktet. Start, wenn der erste Raum 0,5 K unter dem Soll liegt, Schluss, sobald der Vorlauf 40 °C erreicht hat.
- **Sparsam:** Das Vorlauf-Soll liegt dabei immer nur 3 K über dem gemessenen Vorlauf, damit der Brenner nicht hochfährt. Ein Raum schließt höchstens 0,5 K über dem Soll.
- **Sicher:** Kommt jemand heim, fehlt eine Raumtemperatur oder fällt ein Raum mehr als 1 K unter sein Soll, regelt HeatPilot sofort wie gewohnt.

## 0.80.6
- **Kein Fehlalarm bei stillem Thermostat:** Ändert sich die Raumtemperatur stundenlang nicht, prüft HeatPilot den genaueren Temperatursensor desselben Thermostats. Meldet er weiter, ist alles in Ordnung. Bisher galt das Thermostat nach 6 Stunden als ausgefallen, HeatPilot öffnete das Ventil auf 40 %, und der Kessel sprang im leeren Haus an.
- **Erst anstoßen, dann melden:** Schweigt auch der Sensor, sendet HeatPilot denselben Ventilwert noch einmal, um das Thermostat zu wecken. Die Meldung aufs Handy kommt nur, wenn das nichts bringt.
- **Wirklich keine Raumtemperatur:** Das Ventil bleibt zu, solange der Raum nach dem letzten Messwert sicher warm genug ist. Erst danach gilt der sichere Wert 40 %.

## 0.80.5
- **Nachts niemand zu Hause:** Es gilt jetzt der niedrigere Wert aus Nacht- und Abwesenheitstemperatur. Bei 17 °C Nacht und 16 °C Abwesenheit hob HeatPilot ein leeres Haus zum Nachtbeginn von 16 auf 17 °C an.
- **„Nur jetzt“ Nacht und Abwesend** senken nur noch ab und heben ein schon niedrigeres Soll nicht mehr an. Vorschau und Ersparnis rechnen genauso.

## 0.80.4
- **Druckverlauf:** Eine Füllung steht nicht mehr zweimal in der Liste. Lief die Pumpe nach dem Füllen über 12 Stunden durch, zählte HeatPilot dieselbe Füllung beim ersten Ausschalten noch einmal (21.11., 07:25 und 21:25 Uhr).
- **Druckverlauf:** Nach einem Update mit neuer Erkennung ist die Liste gleich nach dem Start neu berechnet, nicht erst nach bis zu 5 Minuten.

## 0.80.3
- **Drehregler am Kessel:** Übernimmt der Kessel die Heiztemperatur nicht, akzeptiert HeatPilot seinen Wert jetzt dauerhaft – ohne neue Versuche bei jeder Grenze und ohne Meldung. Der Drehregler ist die Rückfallebene, wenn HeatPilot oder EMS-ESP ausfällt. HeatPilot fordert trotzdem nie mehr als deine maximale Vorlauftemperatur an.

## 0.80.2
- **Heizwasser begrenzen:** Gibt der Kessel seine Heiztemperatur selbst vor, z. B. am Drehregler, sagt die Meldung jetzt, was zu tun ist: den Drehregler von „Auto“ auf die maximale Vorlauftemperatur stellen. HeatPilot versucht das Senken dann nur noch einmal am Tag. Solange HeatPilot steuert, gilt deine maximale Vorlauftemperatur trotzdem.
- **Drehregler als Obergrenze:** Steht der Drehregler unter der maximalen Vorlauftemperatur, z. B. auf 53 °C, fordert HeatPilot nur noch so viel an. Sonst lehnt der Kessel das Vorlauf-Soll ab, und HeatPilot pausiert nach drei Versuchen.

## 0.80.1
- **Druckverlauf:** Die Liste zeigt nur noch echte Nachfüllungen. Bisher zählte manchmal auch das Anlaufen der Pumpe, weil es den Druck um bis zu 0,3 bar hebt. Jetzt muss der Druck danach höher bleiben. HeatPilot baut die Liste nach dem Update einmal neu auf. Kleine Füllungen erscheinen erst am Tag danach.
- **PDF:** Die Datei heißt jetzt `JJJJMMTT_druckverlauf.pdf`, z. B. `20261223_druckverlauf.pdf` – auch beim Teilen und Sichern aus der Ansicht.

## 0.80.0
- **Ventile reagieren sofort.** Nach einem Knopfdruck oder neuem Soll stellt HeatPilot die Ventile gleich. Zeigt ein Ventil den Wert nicht, sendet HeatPilot ihn nach 60 s erneut, bis er ankommt. Nach 15 min ohne Antwort kommt eine Meldung. Die einstündige Pause nach drei Fehlschlägen entfällt.
- **„Manual mode“** der Shelly TRV schaltet HeatPilot ein, wenn er aus ist. Ohne ihn regelt das Thermostat selbst und verstellt das Ventil.
- Ein von Hand gestelltes Ventil bleibt eine Stunde so, auch wenn noch ein Befehl von HeatPilot unterwegs war.
- Ventile springen nicht mehr mit jedem Wechsel des Kessel-Solls. HeatPilot glättet das Vorlaufziel dafür über eine Stunde.
- **Neu: Übersicht → Wartung.** Der **Auffüllmodus** öffnet 30 min alle Ventile auf 100 % und lässt die Heizungspumpe laufen. Bei zu wenig Druck führt die rote Meldung direkt dorthin.
- **Druckverlauf** mit allen Nachfüllungen, Abstand und Druckverlust, auch als PDF für den Heizungsbauer. HeatPilot erkennt jetzt auch langsames Nachfüllen und durchsucht einmal alle alten Messwerte.
- **Einstellungen → Kessel → Heizwasser begrenzen:** Die maximale Vorlauftemperatur ist hierher umgezogen (vorher Kesseldaten) und gilt nun auch als Heiztemperatur am Kessel. Neu ist die Grenze für die Ausschaltdifferenz. 0 lässt den Wert des Kessels stehen.

## 0.79.1
- Beim Hinzufügen eines Ventils regelt HeatPilot die anderen Räume ohne Unterbrechung weiter. Direkt nach dem Speichern zeigen HeatPilot und die Raumkarte wieder das gültige Raumsoll, auch wenn ein Shelly TRV lokal „Aus / 4 °C“ meldet.
- Der nächste 30-Sekunden-Takt berücksichtigt auch das neue Ventil. Speichern allein sendet keinen Stellbefehl. Laufende Fensterpausen, manuelle Vorgaben, Boosts und ausstehende Ventilbestätigungen der unveränderten Räume bleiben erhalten.

## 0.79.0
- Die gelernten Raumwerte und die Messhistorie bleiben beim Update und beim Thermostatwechsel erhalten. Nach einem Wechsel lernt HeatPilot die Heizwirkung des Heizkörpers schneller nach, wenn die Messungen wiederholt in dieselbe Richtung abweichen.
- **Übersicht → Räume → Raumname** zeigt den Lernfortschritt, die gemeldete Öffnung je Heizkörper und die Genauigkeit der Temperaturprognosen nach 30, 60 und 120 Minuten. Ein Fühlerwechsel unterbricht laufende Vergleiche.
- Bei direkter Ventilsteuerung berücksichtigt HeatPilot die gemessene Nachwärme vor Erreichen der Solltemperatur. Bleibt ein Raum trotz warmem Vorlauf zu kalt, kann der Regler früher nachstellen.
- Beim Halten der Raumtemperatur kann HeatPilot das Vorlaufziel in Schritten von 1 K um insgesamt bis zu 3 K senken. Unter **Übersicht → Kessel → Vorlauf** siehst du die Versuche je Außentemperaturbereich. Bei zu kalten Räumen oder zu kurzen Brennerläufen kehrt HeatPilot zur Grundkurve zurück.

## 0.78.6
- HeatPilot meldet veraltete Raumfühler nach sechs Stunden ohne neuen Messwert. Unter **Heizen → Raum** siehst du, welcher Fühler ausgefallen ist und woher die aktuelle Temperatur kommt.
- Solange ein ausgewählter Temperaturfühler aktuelle Werte liefert, zählt die Auswahl. Fallen alle aus, verwendet HeatPilot zuerst andere Raumfühler und danach Thermostate desselben Raums. Sobald die bevorzugten Fühler wieder melden, kehrt HeatPilot automatisch zur Auswahl zurück. Das gilt auch bei einem festen Fühler.
- Alte Feuchtewerte werden durch aktuelle Messungen im Raum ersetzt, sofern vorhanden. Ohne Ersatz bleibt der Wert unbekannt. Die Warnung erscheint auch in Home Assistant und geht an die eingestellten Benachrichtigungsziele.

## 0.78.5
- Nach der Nachtabsenkung und dem Frostschutz können direkt gesteuerte Heizkörper wieder öffnen, sobald Wärme fehlt. Bei geschlossenem Ventil sammeln sich keine weiteren negativen Reglerwerte durch Übertemperatur an. HeatPilot korrigiert übergelaufene Werte automatisch. Raumdaten und gelernte Modelle bleiben erhalten.
- Ab 0,2 °C über Soll schließt das Ventil weiterhin. Es öffnet danach erst wieder unter Soll. Unter **Heizen → Raum → Wie entsteht das Ventilziel?** siehst du, wenn HeatPilot auf das Abkühlen wartet.
- Im Diagnose-ZIP stehen die aktuelle Ventilrechnung und die Rückmeldungen je Gerät. Das Schreibprotokoll umfasst den gewählten Zeitraum, auch bei mehr als 200 Einträgen.

## 0.78.4
- Meldet ein Ventil innerhalb von 15 Minuten genau einen früheren Stellwert von HeatPilot zurück, gilt das als mögliche Verzögerung. Das Ventil bleibt in der Regelung. Auch eine fehlende Bestätigung löst keine zusätzliche Handpause mehr aus.
- Unter **Heizen → Raum → Geräte** siehst du den letzten Stellbefehl je Heizkörper und Hinweise auf verspätete Rückmeldungen. Eine unerklärte Änderung meldet HeatPilot als möglichen Handeingriff. Die Meldung endet mit der einstündigen Pause.
- **Wie entsteht das Ventilziel?** zeigt im Raum die Beiträge von Raummodell und Regler, den verwendeten Vorlauf und mögliche Begrenzungen. Die Berechnung der Öffnung bleibt unverändert.

## 0.78.3
- Unter **Einstellungen → Räume → Fenster und Türen** kannst du die Lüftungspause je Raum einschalten. Ein offener Kontakt genügt. Sobald alle wieder geschlossen melden, gilt das aktuelle Heizprogramm. Der Frostschutz bei 7 °C bleibt aktiv.
- Unter **Heizen** siehst du die Lüftungspause und schwache Batterien im jeweiligen Raum. **Einstellungen → Haus → Batterien** zeigt die Batteriestände der eingebundenen Geräte.
- HeatPilot warnt über die gewählten Benachrichtigungsziele bei höchstens 20 % oder wenn das Gerät selbst eine schwache Batterie meldet.

## 0.78.2
- Für Durchschnitt, Minimum und Maximum kannst du im Raum die Temperaturfühler einzeln auswählen und auch die Istwerte mehrerer Heizkörperthermostate einbeziehen. Bestehende Räume behalten die Automatik.
- Fenster- und Türkontakte haben eigene Einträge. Offene Kontakte erscheinen auf der Raumkachel.
- Bei direkter Ventilsteuerung zeigt die Übersicht das aktive HeatPilot-Soll und trennt gemeldete Ventilöffnung und Öffnungsziel. Unter Heizen siehst du die Rückmeldung jedes Ventils.
- Ab 0,2 °C über dem Raumsoll kann HeatPilot ein noch unbestätigtes Öffnen im nächsten Regeltakt durch Schließen ablösen. Auch kleine Öffnungen können sofort geschlossen werden. Hand- und Fehlerpausen bleiben erhalten.

## 0.78.1
- Mehrere Shelly TRV im selben Raum lassen sich gemeinsam ohne Raumregler steuern. Die Ventile bekommen dasselbe Öffnungsziel. HeatPilot prüft jedes Ventil getrennt und berücksichtigt manuelle Eingriffe pro Heizkörper.
- Für Shelly TRV über Zigbee2MQTT erkennt HeatPilot „Valve position“ am zugehörigen Gerät. Ist die Zuordnung mehrdeutig, bleibt die Auswahl von Hand möglich.
- Unter „Maßgebende Raumtemperatur“ stehen pro Raum ein fester Fühler, Durchschnitt, Minimum und Maximum zur Wahl. Die Einstellung gilt für Anzeige, Regelung und neue Messwerte.

## 0.78.0
- **Feste Räume** bleiben auch ohne Geräte erhalten. Unter Einstellungen → Räume kannst du im Wohnzimmer ein Tado entfernen und ein Shelly TRV hinzufügen. Messwerte, Raummodell, Komforttemperatur und Fußbodengrenzen bleiben erhalten. Nur das Ventil lernt neu.
- **Raumsensoren** lassen sich einzeln zuordnen. Temperatur und Luftfeuchte haben Vorrang vor den Werten am Heizkörper. CO₂, Luftqualität und Fensterkontakte erscheinen in der Raumansicht.
- Beim ersten Speichern übernimmt HeatPilot die bestehenden Räume und Gruppen. Neue Thermostate fügst du gezielt einem Raum hinzu.
- Die Regelung adressiert die aktuell zugeordneten Geräte. Die frühere Historie eines neu zugeordneten Geräts fließt nicht rückwirkend in den Raum ein. Tests für Migration, Neustart, Gerätewechsel und Schreibziele stehen in `tests/test_fixed_rooms78.py`.

## 0.77.2
Anlass: Diagnose-Paket vom 07.12.2026 (48 h).
- **Behoben: Kessel heizte nach „Heizen abschalten“ aus minutenlang mit voller Leistung** (`boiler_control._dhw_setpoint`, I-021): Nach der Freigabe um 06:45 zeigte der Kessel seine eigene Heiztemperatur (90 °C) als Soll und brannte mit 100 %. HeatPilot hielt das für ein Warmwasser-Lade-Soll (Speicher 45,5 °C unter 50 °C) und schrieb 5 min nichts – der Schutz „über der Grenze“ griff nicht, bis der Kessel das Soll verwarf und der Brenner ausging. Jetzt gilt ein hohes Soll ohne „lädt“-Meldung nie als Ladung, wenn es die eigene Heiztemperatur des Kessels ist (`heatingtemp`), und sonst höchstens 90 s (eine echte Ladung meldet der Kessel gleich mit). Ladungen mit Meldung bleiben wie bisher
- **Behoben: Ventilgeführter Raum bekam beim Heizen fast nichts** (`valve_pid`, `valve_pid_control`, I-023): Flur 06./07.12. – Ventil 99 % bei ruhendem Kessel (Vorlauf 29–45 °C), 5–12 % sobald er heizte (55–83 °C), Raum 1 K unter Soll. Die Vorsteuerung rechnete mit dem Vorlauf des ruhenden Kessels (knapp über dem Raum → 100 %), das Anti-Windup zog dafür den I-Anteil auf −41,5. Jetzt rechnet die Vorsteuerung mit HeatPilots Vorlauf-Ziel (mit diesem Vorlauf kommt die Wärme an; ohne Ziel wie bisher gemessen), und am Anschlag hält der I-Anteil, statt zurückgerechnet zu werden. I-Anteil und gelernte Verstärkung beginnen nach dem Update einmal neu (die Verstärkung war wegen des Fehlers auf 2,0 gestiegen)
- **Behoben: Warnungen „Sensor … nicht gesetzt: HTTP 400“** (`card_bridge`): Meldete ein Thermostat keine Temperatur (z. B. „unavailable“), schickte HeatPilot den Raum-Sensor ohne Zustand, Home Assistant lehnte ab – Arbeitszimmer 1259 Warnungen im Log bis 05.12. Jetzt steht dann „unknown“ im Sensor
- Doku: Abschnitte Ladung (Kessel über HeatPilot) und Ventilführung
- Tests: neu `tests/test_boiler772.py`, `tests/test_valve_pid772.py`, `tests/test_card_bridge772.py`

## 0.77.1
- **Diagnose-Paket als ZIP** (`diag_zip`, Diagnose → Dateien, Hauptknopf, `GET api/diagnostics/zip?hours=48`): Eine Textdatei zählt im Chat ganz als Eingabe und sprengt die Token-Grenze, eine ZIP-Datei wird nur gezielt gelesen. Das Paket enthält alles in einzelnen Dateien: `00-kurzbericht.txt` (zuerst lesen), `01-inhalt.txt` (was wo steht), `log.txt` (Log im Speicher, eine Zeile je Meldung), `logdatei/` (die Log-Dateien, zusammen bis 12 MB), `30s-werte.csv`, `anlagen-protokoll.csv`, die Tabellen als CSV (Messwerte, Räume, Personen, Stunden, Tage, Brenner, Schreib-Protokoll, Trockenlauf, Ventile) und `diagnose.json` mit dem Rest. Adressen und Zugangsdaten aus den Einstellungen sind in allen Dateien ersetzt (`<emsesp_host>`). Im Test 48 h ≈ 80 kB
- **Kurzbericht zum Hochladen in einen Chat** (`diag_short`, Diagnose → Dateien, `GET api/diagnostics/short?hours=6`): Die Diagnose-Datei hat rund 2,6 MB und sprengt jeden Chat-Verlauf. Der Kurzbericht ist eine Textdatei mit höchstens 80 kB (etwa 25 000 Tokens), Zeitraum 1–48 h wählbar: Version und Einstellungen (ohne Adressen und Zugangsdaten), rote Fehler, offene Meldungen, Selbsttest ohne „ok“, Kessel jetzt (EMS-ESP-Werte, Entscheidung von „Kessel über HeatPilot“), Anlagen- und Schreib-Protokoll, Räume jetzt, Log (Warnungen, Fehler, Kessel und Warmwasser; gleiche Meldungen einmal mit Anzahl) und der Verlauf aus den 30-s-Werten – nur Zeilen, an denen sich Brenner, Pumpe, Betrieb, Soll, Ziel oder Grund von HeatPilot ändern, sonst eine Zeile je Raster. Passt nicht alles hinein, fallen die ältesten Verlaufszeilen weg. Ohne Personen und Anwesenheit; am Handy direkt „Teilen“ bzw. „Kopieren“
- Diagnose → Dateien: oben Diagnose-Paket (Hauptknopf) und Kurzbericht, der Fehlerbericht für GitHub darunter
- Tests: neu `tests/test_diag_short771.py`, `tests/test_diag_zip771.py`

## 0.77.0
Anlass 07.12.2026: „Heizen abgeschaltet“ blockierte die ganze Anlage. In EMS-ESP war „Heizen abschalten“ (`heatingoff`) an – nicht durch HeatPilot (das schaltet es nie ein), sondern von außen (EMS-ESP selbst, Regler oder Home Assistant). Die Oberfläche zeigte nur „Kessel: gesperrt“ mit orangem Punkt unter Übersicht → Status, einen Knopf zum Einschalten gab es nicht, eine Meldung kam nur, wenn HeatPilot vorher geschrieben hatte.
- **Schwere Fehler oben** (`heat_stop`): Was das Heizen ganz verhindert, steht rot über allen Reitern – mit Uhrzeit, Ursache und Abhilfe: „Heizen ist abgeschaltet – kein Raum wird warm“, „Kessel gestört“ (Störcode), „Kessel heizt nicht“ (nimmt das Vorlauf-Soll seit 15 min nicht an) und „Zu wenig Wasser“ (unter 0,8 bar). Neu `GET api/heat_stop`; die Fehler kommen auch mit `api/heat`
- **Knopf „Heizen einschalten“**: direkt am roten Block, in der Kessel-Zeile unter Übersicht → Status (Punkt jetzt rot) und in „Bereit für die Steuerung?“. Er schaltet in Home Assistant „Heizen abschalten“ von EMS-ESP aus (`POST api/heat_stop/release`); `Control` lässt auf diese eine Entität nur `switch.turn_off` ohne Daten zu, nie einschalten, nie eine andere Entität. Danach „wird ausgeschaltet …“, bis EMS-ESP den neuen Stand meldet (höchstens 90 s). Ohne „Kessel über HeatPilot“ sagt der Text, dass der Kessel dann nach Regler bzw. seiner eigenen Heiztemperatur (Obergrenze in EMS-ESP, oft 90 °C) heizt. Ohne Schalter in Home Assistant nennt die Abhilfe den Weg in EMS-ESP. Auch in der Gast-Ansicht (Dashboard)
- **Wer hat es eingeschaltet?** Die Ursache nennt die Herkunft aus Home Assistant: von Hand, von einer Automation oder nicht über Home Assistant (EMS-ESP selbst, z. B. Startwert nach einem Neustart, oder der Regler im Sommerbetrieb)
- **Meldung aufs Handy**: „Heizen abschalten“ seit 1 min an → Meldung mit Herkunft und Eintrag im Anlagen-Protokoll; wieder aus → „Heizen wieder eingeschaltet – war N min an“. Bisher kam eine Meldung nur über „Kessel seit 15 min gesperrt“ und nur, wenn HeatPilot schon geschrieben hatte
- **Meldungsstufen geprüft**: Fehler rot oben (siehe oben); Warnungen orange mit ⚠ (Pause, Schreibfehler, fremder Schreiber, abgewiesen, Kesselwerte unbekannt, Raum nicht beschreibbar – bisher teils rot); Hinweise grau ohne ⚠ („HeatPilot schreibt nicht mehr, Regler wieder anschließen“ nach dem Zurückschalten, Wächter fehlt bzw. aus – bisher Warnung). Neu `hints` in den Kessel- und Warmwasser-Daten
- **Aufgeräumt**: die Kessel-Schreibwege (Vorlauf-Soll, Heizbetrieb, „Heizen einschalten“) stehen in `boiler_write.py`, `control.py` wieder unter 600 Zeilen
- Doku: neuer Abschnitt „Schwere Fehler oben“ mit den Stufen der Meldungen
- Tests: neu `tests/test_heat_stop77.py`, `tests/test_ui_heat_stop77.py`; angepasst `tests/test_guest52.py`, `tests/test_ui_v38.py`, `tests/test_ui_v41.py`, `tests/test_ui_v43.py`, `tests/test_boiler41.py`, `tests/test_dhw_control38.py`

## 0.76.3
- **Live: Kachel „Gaszähler“** (`live.gas_now`): aktueller Zählerstand des eingestellten Gassensors (Einheit aus dem Sensor in der Bezeichnung, eine Nachkommastelle ohne Tausenderpunkt – passt auch am Handy in eine Zeile) und darunter, was seit Mitternacht verbraucht wurde, in m³ und kWh (Brennwert × Zustandszahl; zählt der Sensor kWh, nur das). Die neunte Kachel füllt das 3×3-Raster
- Tests: neu `tests/test_live_gas763.py`

## 0.76.2
- **Temperatur-Feld springt nicht mehr** (`.stepper b`): Im Boost-Dialog brach „18,5 °C“ in zwei Zeilen um, „19 °C“ nicht – das ganze Feld sprang beim Drücken von −/+ hin und her. Jetzt steht der Wert immer in einer Zeile, mit fester Breite und gleich breiten Ziffern; gilt für alle −/+-Felder

## 0.76.1
- **Behoben: Add-on nicht bedienbar, „Live-Daten nicht ermittelbar“** (`room_reading`): Meldete das Thermostat eines Raumreglers (Wohnzimmer) keine Raumtemperatur (`current_temperature` fehlt, z. B. offline), brach jede Rechnung mit den Raumwerten ab (TypeError) – Live, Heizen, Übersicht, Diagnose, Karten-Sensoren und Kessel über HeatPilot standen. Jetzt gilt dann das Mittel der übrigen Geräte des Raums, ohne solche bleibt die Temperatur leer
- Tests: neu `tests/test_room_reading761.py`

## 0.76.0
Aus der Diagnose vom 21.11.2026: Der Anlagendruck lag zwei Tage bei 0,1–0,2 bar (mit laufender Pumpe 0,4–0,5 bar). Um 01:10 ging der Kessel auf Störung und heizte bis 07:20 nicht – bis nachgefüllt war. HeatPilot schrieb sechs Stunden lang jede Minute das Vorlauf-Soll, der Kessel verwarf es jedes Mal (zeigte 7 °C), gemeldet wurde nichts; Störungscode und Uhrzeit waren nirgends festgehalten.
- **Anlagen-Protokoll** (`boiler_health`, Tabelle `boiler_events`): Jeder Wechsel des Kesselstatus (Servicecode mit Nummer, neu die Rolle `service_num`), jeder neue Eintrag unter „letzter Fehler“, Störung und ihr Ende (mit Dauer), Nachfüllen und Druck unter 1,0 bar stehen mit Uhrzeit und Anlagendruck im Protokoll
- **Störung melden:** Alles außer den Betriebsmeldungen (`-H`, `=H`, `0A`, `0H`, `0Y` …) gilt nach 60 s als Störung bzw. Sperre – Warnung im Log, Meldung mit Code, Nummer und Druck („Kessel meldet Störung CE (207) und heizt nicht – Anlagendruck 0,1 bar“), „wieder in Betrieb“ mit Dauer. Ein neuer Fehlereintrag ohne laufende Störung kommt einmal als Meldung
- **Anlagendruck:** Meldung unter 1,0 bar seit 10 min (unter 0,8 bar „der Kessel schaltet bald auf Störung“), erledigt ab 1,2 bar. Nachfüllen erkannt am Anstieg um 0,4 bar gegenüber dem letzten Wert mit gleichem Pumpenzustand (die Pumpe hebt die Anzeige um 0,2–0,3 bar). **Druckverlust:** stündlich die Gerade durch den Ruhedruck (Pumpe aus) seit dem letzten Nachfüllen; ab 0,05 bar/Tag über mindestens 3 Tage und 0,2 bar Meldung mit der Zeit bis 1,0 bar. Nachgespielt mit dem 19.–21.11.: Warnung am 19.11. 08:25, Nachfüllen am 21.11. 07:20 erkannt
- **Kessel nimmt das Vorlauf-Soll nicht an** (`boiler_watch._dropped`): Verwirft der Kessel das geschriebene Soll 15 min lang jedes Mal (zeigt seinen Ruhewert), heizt er nicht – Warnung, Eintrag im Anlagen-Protokoll und Meldung mit Anlagendruck und Kesselstatus; „wieder in Ordnung“, sobald ein Soll übernommen wird. Bisher galt jedes Verwerfen einzeln als harmlos
- **Aufgezeichnet:** Heizungspumpe an/aus (`pump_on`) und Warmwasser-Zapfung (`tap`, neue Rolle `tap_active`) in den Messwerten
- **Diagnose:** neuer Teil `anlagendruck` – Zustand, Protokoll und je Stunde (30 Tage) Druck (min/max, Ruhedruck), Pumpe, Brenner, Warmwasser, Zapfung, Vor-/Rücklauf, Außentemperatur und Ventil/Temperatur der Fußboden-Räume – um zu sehen, wobei der Druck fällt. Selbsttest zusätzlich mit Störung, Druckverlust und letztem Nachfüllen
- **Weniger Log:** Das Erneuern des Vorlauf-Solls im Minutentakt („→ 55 °C“ und „übernommen“, rund 2600 Zeilen am Tag – der Log-Puffer reichte nur noch 28 h) steht nur noch bei neuem Wert oder Grund, sonst höchstens stündlich im Log
- Hinweise-Karte: Meldungen der Anlage in der Gruppe „Kessel“
- Tests: neu `tests/test_anlage76.py`; angepasst `tests/test_ui_v391.py` (zwei Rollen mehr)

## 0.75.4
- **Knopf wirkt sofort am Thermostat** (`heat_actions._write_now`, `Engine.control_now`): Boost, Soll und Betriebsart eines geführten Raums standen sofort in HeatPilots eigenem Climate, ans Thermostat ging das neue Soll aber erst mit dem nächsten Takt – bis zu 5 min später („Tado übernimmt den Boost nicht“). Jetzt bestimmt HeatPilot die Wunschzustände gleich nach dem Knopf neu und schreibt; gespeichert und gelernt wird dabei nichts. Gilt für die Seite und die Karten
- Tests: `tests/test_room_modes72.py`

## 0.75.3
- **Soll über die Raumkachel der Karte** (`card_bridge.CARD_ACTIONS`): Das Pop-up der Raumkachel (HeatPilot Card ab 0.6) schickt für −/+ den Befehl `temp` – den nahm der Helfer seit 0.56.4 nicht mehr an. Die Karte zeigte „Wird gesendet …“ und nach 20 s „Keine Antwort von HeatPilot“, das Soll blieb. Jetzt führt HeatPilot ihn aus wie −/+ im Reiter Heizen
- **Räume als Nummer** (`card_bridge._climates`): Der Helfer `input_text.heatpilot_befehl` fasst 255 Zeichen – ein Befehl für mehrere Räume mit langen Entitäten (Tado: über 50 Zeichen je Raum) passte nicht hinein. Die Karte (ab 0.8.2) nennt Räume jetzt mit ihrer Nummer (`order` des Raum-Sensors); Entitäten gehen weiter
- Tests: `tests/test_cards564.py`

## 0.75.2
Aus den Lerndaten vom 25.10.–08.11.: Das Badezimmer (Fußboden am RTL-Ventil, Komfort 21,5 °C) hielt den Heizbetrieb dauernd an („Badezimmer hält 21,5 °C (Fußbodenheizung) – Heizbetrieb bleibt an“, Vorlauf 35 °C) und lag die halbe Zeit mehr als 1 K über dem Soll (im Mittel +1,1 K).
- **RTL-Raum am Soll hält den Heizbetrieb nicht an** (`preview._other_need`, `floor_rtl`): Ist der Boden warm, macht das RTL-Ventil selbst fast dicht – die übrigen Räume heizen ungehindert, ohne Bedarf geht der Heizbetrieb aus. Erst unter dem Soll (mehr als 0,3 K) bleibt er seinetwegen an. Mit Mischer und direkt am Kessel wie bisher; die Grenze (`floor_max_flow`, beim Bad 55 °C) gilt unverändert
- Tests: neu `tests/test_floor_rtl752.py`

## 0.75.1
- **Ventil schließt nicht – gegen die Nachbarn** (`valve_leak.excess`): Bisher verglich HeatPilot, wie schnell ein Raum bei 0 % mit und ohne laufende Heizung warm wird. Läuft die Heizung, werden aber auch die übrigen Räume warm, die Bewohner sind wach, es wird gekocht – „ohne Heizung“ sind vor allem Nächte. So sah fast jeder Raum undicht aus (30.10.–02.11.: +0,12 bis +0,45 K/h; gemeldet Küche und Flur, beide mit zu kleinen Heizkörpern, der Flur wird übers Wohnzimmer mitgeheizt). Jetzt zählt nur, wie viel schneller der Raum warm wird als der Median der anderen Räume mit zugleich geschlossenem Ventil (Küche +0,11, Flur −0,03 K/h), und das mit mindestens 0,5 K/h an mindestens 3 Tagen der letzten 7 – ein einzelner Backtag reicht nicht. Die beiden offenen Meldungen schließen still
- **Hinweise mit Gruppe** (`card_bridge.group_of`): Lüften, Ventile, Kessel, Warmwasser, Thermostate, Sonstiges – die Karte „HeatPilot Hinweise“ blendet je Dashboard Gruppen aus (HeatPilot Card 0.7.1, `hide`)
- Tests: `tests/test_valve70.py` (Ventil schließt nicht neu), `tests/test_mold75.py`

## 0.75.0
- **Schimmelschutz** (`mold`): Grenze der Raumfeuchte nach Außentemperatur – 50 % + 1 % je Grad, zwischen 40 und 60 % (bei +10 °C 60 %, bei 0 °C 50 %, bei −10 °C 40 %; DIN 4108-2 nachgerechnet: kälteste Wandstelle unter 80 %). Feuchte je Raum aus dem eigenen Fühler, geglättet über 1 h (Kochen, Duschen sind Spitzen), sonst der Hauswert (Median der Räume mit Fühler – Shelly-Thermostate messen keine Feuchte); zurück erst 3 % unter der Grenze
- **Zu feuchte Räume nur 1 K absenken:** Nacht und Abwesenheit höchstens 1 K unter Komfort statt auf die Nacht- bzw. Abwesenheitstemperatur – wärmere Luft hat weniger relative Feuchte, die Wände bleiben wärmer. Im Urlaub nicht, eigene Betriebsarten gehen vor; Vorschau und Vorlauf rechnen ebenso (`room_modes.planned`). Anlass: am 02.11. Wohnzimmer 58–62 %, kleines Bad 62–64 % bei 8 °C draußen
- **Hinweise statt Meldungen:** `sensor.heatpilot_hinweise` (Zahl, Attribut `items`) mit „Wohnzimmer: 62 % Luftfeuchte – bitte lüften (Grenze heute 58 %)“ und den offenen Problemen – für die neue Karte „HeatPilot Hinweise“ (HeatPilot Card 0.7.0, `custom:heatpilot-hints-card`). Aufs Handy geht dafür nichts
- Tests: neu `tests/test_mold75.py`; angepasst `tests/test_card_bridge56.py`

## 0.74.2
Aus den 30-s-Werten vom 02.11. (12 h, 28 Brennerstarts, Läufe meist 1–3 min): Das Haus nahm tagsüber im Mittel nur 0,6 kW ab, die kleinste Brennerleistung ist 5,8 kW – fast nur die Küche wollte Wärme. Die Pumpe lief in den Pausen schon durch, die Räume kühlten nicht schnell aus (Küche ganztags 20,0–20,1 °C); getaktet wird im Wasserkreis, den Rhythmus gibt die Antipendelzeit.
- **Kürzeste Sperre (5 min) nur noch, wenn sie hilft** (`boiler_period.want`, `quick`, `raised`): wenn die offenen Räume die Wärme abnehmen oder das Soll eines wartenden Raums in den letzten 30 min um mindestens 0,5 K stieg – heimkommen, hochdrehen, Nachtende. Dann sofort, ohne die 15 min Haltezeit (`decide(urgent=…)`). Bisher reichte „ein Raum wartet“: Morgens lief der Kessel für die Küche allein alle 5 min für 2 min an (06:49–07:19: 5 Starts)
- **Längere Sperre bei sehr kurzen Läufen** (`EXTRA_MIN` 45 min, mindestens der Grundwert): Blieben die Brennerläufe der letzten Stunde im Mittel unter 5 min und hängt kein Raum am Soll, nehmen die Räume kaum Wärme ab – halb so viele Starts, jeder Lauf etwas länger. Das Soll je Raum steht dafür in `Target.targets`
- **Tado „aus“ wird überschrieben** (`controlloop._decide`, `OFF_GRACE_S` 30 min): Arbeitszimmer und Katzenzimmer standen ab 08:01 auf „aus“, ohne dass HeatPilot oder jemand im Haus das wollte – bisher galt das als Hand bis zum nächsten Phasenwechsel. Jetzt stellt HeatPilot nach 30 min (Zeit zum Lüften) still den Wunschzustand wieder her, ohne Meldung; im Protokoll steht „Thermostat stand auf aus“. Steht es danach noch aus, frühestens nach weiteren 30 min erneut. Ausschalten geht über HeatPilots eigenes Climate („Aus“)
- **Eigene Betriebsart zählt für den Vorlauf** (`room_modes.planned` in der Vorschau): Ein Raum, der über HeatPilot aus ist, braucht keinen Vorlauf; Manuell und Boost zählen mit ihrem Soll. Bisher rechnete der Bedarf mit dem Plan („Arbeitszimmer heizt auf 20 °C“)
- Einstellungen → Kessel: Erklärung der Antipendelzeit mit 5 und 45 min
- Tests: neu `tests/test_takt742.py`; angepasst `tests/test_keepalive481.py`, `tests/test_ui_v48.py`, `tests/test_v40_review.py` („aus“ blieb dort bis zum Phasenwechsel)

## 0.74.1
- **Desinfektion als Taster:** HeatPilot schaltet den Schalter „Desinfizieren“ zum Termin nur noch ein – der Kessel heizt und setzt ihn am Ende seines Programms selbst zurück. Bisher prüfte HeatPilot den Schalter nach 60 s (fiel er zurück: Fehlschlag), schaltete ihn 15 min nach dem Erfolg aus und meldete „Schalter steht nach dem Ausschalten noch an“, wenn der Kessel ihn hielt (01.11.). Jetzt kein Prüfen, kein Ausschalten (`switch.turn_off` auf den Schalter ist hart gesperrt) und keine Meldungen zum Schalter; eine noch offene schließt das Update still
- **Ergebnis nur am Speicher:** Desinfektionstemperatur − 3 K erreicht (lag er schon beim Einschalten darüber: die volle) → gelungen, sonst nach Ladedauer + 60 min „nicht gelaufen“. Weg W und Weg B bleiben draußen, solange der Ablauf läuft und solange der Kessel selbst „desinfiziert“ meldet
- `Control.set_disinfect` heißt jetzt `start_disinfect` (nur einschalten); Einstellungen → Kessel ohne „Ausschalten wartet“, Protokoll ohne „läuft“, „ausgeschaltet“ und „Schalter prüfen“
- Tests: `tests/test_disinfect42.py`, `tests/test_v42_review.py`, `tests/test_ui_v42.py` angepasst und neu

## 0.74.0
Funde aus zwei Tagen 30-s-Werten (30.10.–01.11., Schichtbetrieb, Homeoffice, neues Flur-Ventil). Richtig lagen u. a. die GPS-Ankünfte (18:23 statt 18:25), Komfort am Homeoffice-Tag, das Absenken nach Entfernung, die Warmwasser-Ladung kurz vor dem Vorheizen und das Zurücknehmen des Flur-Ventils am Morgen. Behoben:
- **Vorheizen lernt nicht aus Eingriffen** (`heatup.track`, `hands`): Ein Boost auf 22 °C während des Vorheizens sah wie Überschwingen aus – der Abstand der Küche wuchs von 1,0 auf 1,5 K. Ein Vorheizen mit Boost, eigener Betriebsart oder „nur jetzt“ lehrt jetzt nichts
- **Vorheiz-Soll nie unter einem Raum, der noch Wärme braucht** (`heatup.preheat_sp`): Am 01.11. bekam die Küche 18,5 °C bei 18,6 °C Ist – Tado heizte gar nicht, um 06:30 waren es 18,6 statt 20 °C. Liegt der Raum schon über dem abgesenkten Soll, aber noch über 0,3 K unter dem Ziel, gilt das Ziel selbst
- **„Anwesend“ und „Tag“ nachts bis zum Nachtende** (`override`): „Anwesend“ endete um 05:15 mit dem ersten Raum, der vorzuheizen begann; Arbeitszimmer und Katzenzimmer fielen zurück auf 18 °C, obwohl alle wach waren. Vorheizen zählt außerdem nicht mehr als „der Plan ist von selbst so weit“
- **Ventil-PID über dem Soll zu** (`valve_pid.OVER_K` 0,2 K): Die Vorsteuerung hielt das Flur-Ventil 4–13 % offen, obwohl der Raum über dem Soll war – 206 min Heizbetrieb nur für den Flur (151 min davon über Soll + 0,3 K), dazu ein Takt-Boost +6 K um 07:13. Über dem Soll ist das Ventil jetzt zu; der I-Anteil wird dabei nur kleiner
- **Ventilräume fordern nur unter HeatPilots Soll Wärme an** (`boiler_flow._readings`, `_open`): Weg B maß sie am Soll des Shelly (5 °C) und zählte jeden Spalt Ventil als „Thermostat fordert Wärme an“ – fürs Einschalten des Heizbetriebs, den Takt-Boost und das sofortige Senken. Jetzt mit HeatPilots Wunsch-Soll, und über ihm gilt das Ventil nicht als offen – nur wo HeatPilots PID das Ventil stellt; ohne „macht mit“ gilt weiter das Soll am Thermostat
- **Shelly-Schritte ab 5 %** (`valve_pid.DEAD_PCT` 3 → 5, Prüfung ±5 % statt ±1 %): 17 Fehlschläge der Ventilprüfung in zwei Tagen, meist bei Schritten von 3–7 %, die der Shelly nicht ausführt bzw. nicht genau meldet. Ganz zu geht immer (einmal – meldet das Ventil danach einen Rest, passt das)
- **Neuer Raum ohne Raummodell: mindestens 45 °C** (`boiler_flow._new_rooms`): Der Flur bekam nach dem Thermostatwechsel 20 min lang 31 °C Vorlauf bei 93 % Ventil und kühlte von 21,5 auf 20,4 °C aus – ohne plausibles Raummodell fehlte sein Bedarf. Wartet ein solcher Raum mit dem Ventil ab 80 % mindestens 0,2 K unter Soll, gilt mindestens 45 °C (höchstens die Obergrenze)
- **30-s-Werte mit der Betriebsart des Thermostats** (`live_log`, Spalte `… modus`): fehlte für die Auswertung. Ältere Punkte bleiben lesbar (leere Zelle)
- **Warmwasser: kein Wechsel im ersten Takt nach dem Start** (`dhw_control.plan`): Der Heizstart der Räume fehlt dann noch, das Soll sprang kurz auf „Nacht“ (31.10., 05:35 und 05:57 nach Updates)
- Tests: neu `tests/test_review74.py`; angepasst `tests/test_live_log492.py`

## 0.73.5
- **Ventilräume auf der Kachel wie alle anderen:** statt „Ventil · Vorheizen 19,5° · 30 %“ nur der Betriebszustand („Vorheizen → 19,5°“); Betriebsart und „Manuell“ des Shelly-Climates fließen nicht mehr ein. Die Ventilstellung steht im Raum-Dialog. Ein eigener Boost zeigt seinen Text („Boost 24° bis …“) vor dem Soll des Thermostats
- **„Zeitplan“ und „Ausschalten“ zählen nach dem eigenen Climate:** „0 von 7 Räumen“ zählte Thermostate in ihrer Automatik – seit Tado auf manuell bleibt, immer 0. Jetzt „6 von 7 im Plan“ bzw. „alle im Plan“ und „1 von 7 aus“ nach HeatPilots Betriebsart
- HeatPilot Card 0.6.1: Ventilräume ebenso

## 0.73.4
- **Fix: Ventilraum hing in der 60-min-Wartezeit fest.** Shelly BLU meldet die Ventilstellung über das Gateway verzögert. Zeigte das Ventil 2 min nach dem Schreiben noch den alten Wert, hielt HeatPilot das für „von Hand verstellt“ und wartete 60 min – danach schrieb er wieder, das Ventil meldete wieder zu spät, und es ging von vorn los. Ebenso zählte die Prüfung nach 60 s den alten Wert als Fehlschlag (nach dreien 1 h Pause). Jetzt merkt sich HeatPilot den Wert von vorher (`before`): Meldet das Ventil bis zu `ARRIVE_S` (15 min) noch diesen, ist das Geschriebene nur noch nicht angekommen – keine Hand, kein Fehlschlag. Ein wirklich totes Ventil fällt damit nach rund 45 min statt 4 min auf
- Tests in `tests/test_valve_pid51.py` (angepasst und neu), `tests/test_room_modes72.py`

## 0.73.3
- **Fix: Räume blieben im Boost, „Zeitplan“ übernahm nicht.** Ein Boost, der noch in `Control` stand (Tado-Timer bzw. lokal, etwa von vor 0.73), hält die Regelschleife für diesen Raum an – „Zeitplan“ (auch „alle Räume“) räumte seit 0.73 aber nur das eigene Climate auf. Jetzt beendet jede Bedienung über das eigene Climate auch einen solchen Boost (`room_modes._set`); HeatPilots nächstes Soll löst den Timer am Thermostat ab
- **Fix: eigene Boosts unsichtbar.** Boost-Sensor (`sensor.heatpilot_boost`, Karte), Raum-Sensoren und der Reiter Heizen kannten nur Boosts aus `Control`; ein Boost über das eigene Climate fehlte dort und ließ sich nicht über „Stopp“ beenden. `room_modes.boosts` liefert sie im selben Format dazu
- Tests in `tests/test_room_modes72.py`

## 0.73.2
- **Fix: Übersicht → Räume breiter als der Bildschirm.** Die Tabelle mit fünf Spalten brauchte auf dem Handy mehr Platz, als die Karte hatte; die aufgeklappten Einzelheiten (Ventilverhalten, Grafik) liefen mit ihr seitlich weg. Unter 520 px fehlt jetzt die Spalte „Trägheit“ (steht in den Einzelheiten), „Ist → Soll“ bleibt einzeilig. Karten haben keine Mindestbreite mehr und brechen lange Wörter (Entitätsnamen) um, statt die Seite zu verbreitern

## 0.73.1
- **Fix: Betriebsart sofort sichtbar.** Nach „Manuell“, „Aus“ oder „Zeitplan“ blieb der Knopf in der App (und auf der Karte) bis zum nächsten Takt auf dem alten Stand – die Anzeigedaten des Raums kamen erst mit dem Plan. `room_modes._set` trägt Betriebsart und Soll jetzt gleich in die Anzeige ein (nach „Zeitplan“ das Soll des Plans, `plan_sp`)
- Test in `tests/test_room_modes72.py`

## 0.73.0
- **Eigenes Climate je geführtem Raum** (`room_modes`, bisher `valve_modes` nur für Ventilräume): Räume mit „macht mit“ haben bei „HeatPilot steuert“ HeatPilots eigene Betriebsarten – Zeitplan (HeatPilots Plan), Manuell (bis zum nächsten Phasenwechsel), Aus (Frostschutz 7 °C) und Boost. Der Stand liegt im Zustand der Regelschleife (`own`), `room_modes.desired` legt ihn im Takt über den Wunschzustand; Tado bekommt daraus nur Temperaturen, ein Ventilraum nur die Öffnung. Das Thermostat-Climate dient nur noch der Einrichtung
- Damit entfallen die Sonderwege aus 0.71 (Boost ohne Tado-Timer per `Control.boost(own=…)`, „Zeitplan“ mit Wunsch-Soll per `Control.schedule(desired)`, `ControlLoop.desired_setpoints`): geführte Räume laufen nur noch über `room_modes`, `Control` bedient nur noch nicht geführte
- **Raumkacheln färben nach dem Soll** statt nach „heizt gerade“ – bei „HeatPilot steuert“ nach HeatPilots Soll (`tileSoll`), sonst nach dem des Thermostats; aus = grau. Der Raum-Dialog zeigt bei geführten Räumen HeatPilots Soll und die eigenen Betriebsarten
- Raum-Sensoren für die Karte mit `own` (`card_bridge`); **HeatPilot Card 0.6.0**: Kacheln nach Soll, Antippen öffnet HeatPilots Climate (Soll −/+, Zeitplan · Manuell · Aus, Boost), das Thermostat-Pop-up nur noch über „Thermostat (Einrichtung)“
- Tests: `tests/test_room_modes72.py` (bisher `test_valve_modes71.py`); angepasst: `test_control34`, `test_card_bridge56`, `test_ems_lock363`, `test_ui_v363`, `test_ui_v43`

## 0.72.0
- **Nachts keine Meldungen in Home Assistant:** Während der Nacht laut Plan behält der Notifier seine Warteschlange (`Notifier.quiet`, gesetzt in `main.build`); am Morgen geht raus, was noch gilt – Problem und „wieder in Ordnung“, die sich über Nacht erledigt haben, fallen beide weg. Tagsüber wie bisher; der Problem-Sensor zeigt offene Probleme auch nachts, die Testnachricht geht immer
- **Shelly nur übers Ventil:** Ein Shelly-Thermostat mit Ventil-Entität ist immer ventilgeführt (`discovery._lead`), und `Control` sperrt jedes Soll und jede Betriebsart an Shelly-Thermostaten (`stage3` um die Shelly-Plattform erweitert, `room_lead.SHELLY`) – nur die Öffnung in Prozent geht hin
- Tests: in `tests/test_tag71.py`

## 0.71.0
- **Stufe-3-Räume: nie eine Betriebsart am Thermostat.** Bei einem Ventil, das HeatPilot direkt in Prozent stellt, schaltet eine Betriebsart (auch „auto“) oder ein Soll am Thermostat dessen manuelle Ventilsteuerung ab – passiert am 30.10. beim neuen Flur-Thermostat über den Knopf „Betriebsart“. `Control` sperrt jetzt jeden `climate`- bzw. `tado`-Aufruf auf diese Thermostate (`stage3`)
- **Eigene Betriebsarten für ventilgeführte Räume** (`valve_modes`, Zustand `own` je Raum): Die Knöpfe Betriebsart, Soll, Boost und Zeitplan (Seite und Karten, `heat_actions`) wirken bei diesen Räumen auf den PID – **Aus** hält nur den Frostschutz 7 °C, **Manuell**/Soll bis zum nächsten Phasenwechsel, **Boost** für die gewählte Dauer, **Zeitplan** zurück zum Plan. Gemischte Auswahl wird aufgeteilt; ohne „HeatPilot steuert“ eine Fehlermeldung. Die Raumkachel zeigt die eigene Betriebsart („Ventil · Aus (Frostschutz) · 0 %“)
- **Tado bleibt auf manuell:** Räume, die HeatPilot führt („macht mit“ bei „HeatPilot steuert“), standen oft in der Tado-Automatik – drei Ursachen: Der Knopf „Zeitplan“ setzte Tado auf „auto“, ein Boost über den Tado-Timer fiel danach in die Automatik, und sprang Tado von selbst zurück, ließ HeatPilot das stehen, wenn das Soll zufällig gleich war. Jetzt: „Zeitplan“ und die Betriebsart „Automatik“ heißen dort HeatPilots Plan (Wunschzustand, `Control.schedule` mit `desired` auch für Tado), Boost ohne Tado-Timer (`Control.boost(own=…)`, HeatPilot stellt am Ende selbst zurück), und eine Automatik am Thermostat stellt `controlloop._decide` im nächsten Takt wieder auf manuell. Bei „Beobachten“ bleibt alles wie bisher
- **Knopf „Tag“ unter „Nur jetzt“** (`override`, Modus `tag`): beendet die Nacht sofort – etwa samstags früh zur Arbeit, wenn sich Tados Automatik als Ausweg nicht mehr anbietet. Räume in Nacht oder Vorheizen bekommen, was tagsüber gälte: Komfort, wenn jemand zu Hause ist, sonst die Abwesenheitstemperatur; endet, wenn der Plan von selbst am Tag ist, am nächsten Schaltpunkt oder mit erneutem Tippen. Auch auf der Karte (HeatPilot Card 0.5.0)
- **Die Knöpfe lehren nichts:** Jeder Override steht mit Beginn und Ende im kv `control.override.log` (60 Tage, `override.periods`); eine Nacht, in der einer aktiv war, zählt für die Nachterkennung nicht (`sleep.learn`, Grund „Knopf „nur jetzt““)
- Tests: `tests/test_valve_modes71.py`, `tests/test_tag71.py`; angepasst: `test_card_bridge56`

## 0.70.0
- **Reihenfolge, wenn ein Raum nicht warm wird: Deckel → Abgleich → Vorlauf.** Bisher blieb ein ventilgeführter Raum mit Abgleich-Deckel gedeckelt, auch wenn er selbst fror (Deckel stiegen erst nach 3 ruhigen Tagen). Jetzt fällt sein Deckel nach 15 min am Deckel unter Soll sofort (`balance_auto.RELEASE_S`, Zustand `released`); dann drosselt der Abgleich die leichten Räume; mehr Vorlauf gibt es erst, wenn das Ventil auf 100 % steht – gedeckelte Räume zählen für den Zuschlag „kommt nicht hoch“ nicht (`balance_auto.capped`, `boiler_flow._stall_rooms`)
- **Gelernte Wirkungsgrenze der Ventile** (`valve_range`, ventilgeführte Räume): ab welcher Öffnung der Raum nicht mehr schneller warm wird – je Öffnungsklasse (20 %) der Anstieg in K/h je K Vorlauf über Raum aus 14 Tagen, stündlich neu. Der PID wird darauf begrenzt (weicher Deckel, kein sinnloses Aufziehen bis 100 %), die Grenze ruht aber, sobald der Raum daran nicht warm wird – nie ein Grund für mehr Vorlauf. Unter 60 % gilt sie als unplausibel (Ventil falsch kalibriert): keine Grenze, sondern eine Meldung
- **Meldung „Ventil schließt nicht“** (`valve_leak`, alle Räume mit Ventil in %, ohne Fußbodenheizung): wird ein Raum bei 0 % mit laufender Heizung um mindestens 0,3 K/h schneller warm als ohne (je ≥ 2 h in 7 Tagen), meldet HeatPilot es mit Hinweis auf Ventiladapter, Kalibrierung und Unterlegscheibe; repariert schließt die Meldung still. Stündlich am Ende des Takts (`main.run`)
- Tests: `tests/test_valve70.py`

## 0.69.0
- **Keine falsche Heimkehr mehr bei Fahrten zwischen zwei Zielen:** Am 27.10. um 10:15 fuhr jemand von einer Baustelle zur nächsten, ein Stück Richtung Zuhause. HeatPilot erwartete die Ankunft um 10:57, heizte alle Räume vor und lud Warmwasser – 20 min später war klar: kein Heimweg. Bisher reichte jedes Näherkommen mit halbem Heimfahrt-Tempo. Jetzt (`PersonLearner.eta`): Läge die GPS-Ankunft mehr als `UNEXPECTED_H` (2 h) vor der gewohnten Heimkehr, zählt erst eine bestätigte Heimfahrt (`steady_return`: 30 min am Stück näher, 15 km); bis dahin gilt die Gewohnheit. Zur gewohnten Zeit (oder ohne gelernte Gewohnheit) reagiert HeatPilot wie bisher sofort
- Tests: `tests/test_presence69.py`

## 0.68.0
- **Warmwasser nachts passend zum Heizstart statt zur festen Zeit:** Der Speicher fällt nachts auf das Minimum und lädt so spät, dass er **5 min vor dem frühesten Heizstart der Räume** fertig ist (`dhw_target.heat_start` aus den Wunschzuständen des Regelkreises, `HEAT_GAP_H`); ohne Heizstart vor dem Nachtende. Die Ladedauer rechnet ab der **aktuellen Speichertemperatur** mit der gelernten Ladegeschwindigkeit (bisher ab dem Minimum plus 30 min Puffer vor dem Nachtende – deshalb jede Nacht um ~3:00). Beispiel: Vorheizen ab 4:13, Wasser braucht 23 min → Laden ab 3:45. Vor einer Ankunft bleibt es bei der halben Stunde Puffer
- **Fix: Kesselsteuerung pausierte nach einer Warmwasser-Ladung.** Während der Ladung zeigt mancher Kessel „Heizbetrieb an“; HeatPilot schaltete dreimal aus, wertete das als Fehlschlag und pausierte („3 Fehlschläge in Folge“) – am 27.10. fiel dadurch das Vorheizen von 03:30 bis 05:09 aus. Jetzt bleibt der Heizbetrieb während einer Ladung unangetastet (`decide_heating(charging=…)`), und die Ladung zählt auch, wenn nur der Messpunkt sie erkennt (`dhw_now`)
- **Fix: Geschriebenes Soll ging verloren, wenn das Thermostat kurz nicht erreichbar war.** Am 28.10. war der Flur 03:30–05:07 weg; das 20 °C von 04:30 kam nie an. Als er wieder den Wert von vorher (19 °C) meldete, galt das als Handänderung – bis 10:04. Jetzt schreibt HeatPilot in diesem Fall einmal erneut (`controlloop._decide`, Merker `again`); steht danach immer noch der alte Wert dort, gilt es wie bisher als Hand
- **30-s-Werte mit Anwesenheit:** Der Export (`live_log`) soll alles enthalten, was ein großes Modell zum Nachtrainieren der kleinen Modelle braucht – bisher fehlte die Anwesenheit (ein vermeintlicher Heimweg am 27.10. um 10:15 war so nicht nachvollziehbar). Neu: `home_count`, `vacation` und je Person (Spalten nach der Entität, im Fehlerbericht anonymisiert) zu Hause, Entfernung, erwartete Ankunft und deren Quelle (gps/gewohnheit) – ohne Koordinaten
- **Fehlerbericht ohne Daten je Person:** `report.build` lässt in der Langzeit-Datei Anwesenheit und Personenmodelle weg (`PERSON_KEYS`) und in den 30-s-Werten die Spalten je Person (`csv_text(persons=False)`). Die internen Exporte (Diagnose-Datei, Gelernte Werte, 30-s-Werte) behalten alles – die Entwicklung soll sehen, was HeatPilot weiß
- Tests: `tests/test_dhw_heatstart68.py`; angepasst: `test_dhw_hyst46`, `test_dhw_v462`, `test_v32_dhw_review`, `test_report592`

## 0.67.1
- **Fix Seitenleiste der Übersicht:** In der schmalen Seitenleiste (ab 900 px Breite) lief der Wert über den Titel („Gewohnheiten“ unter „1 von 2 zu Hause“). Ist das Menü schmaler als 320 px, steht der Wert jetzt klein unter dem Titel (Container-Abfrage auf `.set-menu`)
- **Kacheln der Einstellungen:** lange Titel („Gewohnheiten erkennen“, „Karten für Home Assistant“) brechen um statt mit „…“ abgeschnitten zu werden

## 0.67.0
- **Gelernte Gewohnheiten sichtbar:** Übersicht → Gewohnheiten (bisher „Anwesenheit“) zeigt oben je Wochentag und Stunde, was HeatPilot gelernt hat – **schlafend** (Nachtzeiten aus Hausleistung und Sensor-Eimer, wo für den Tag belastbar, sonst der eingestellte Wochenplan), **abwesend** (laut Gewohnheit der Personen ist wahrscheinlich niemand zu Hause, unter 30 %) und sonst **wach**. Je Tag steht dabei, ob die Zeiten gelernt oder eingestellt sind und wie sicher die Aufwachzeit ist. Neu: `habits.py`, `GET api/habits` – nichts wird neu gerechnet, nur Vorhandenes zusammengesetzt
- **„Strom & Aktivität“ heißt jetzt „Gewohnheiten erkennen“** (Einstellungen → Haus) und verweist auf die neue Anzeige
- **Fix Sensor-Eimer: Gruppen wählbar.** Die Auswahl kannte den Bereich `group` nicht; Gruppen von Lampen oder Meldern zählen jetzt als „wach“, solange sie an sind
- Tests: `tests/test_habits67.py`

## 0.66.0
- **Einstellungen höchstens zwei Klicks tief** (Konzeptpapier 5 / Styleguide 2): Einstellungen → Räume (1. Klick) → Wohnzimmer (2. Klick). Jede Seite zeigt nur noch Kacheln – je Abschnitt eine (Räume: je Raum eine, dazu „Räume verwalten“); ein Klick öffnet eine Unterseite mit nur diesem Abschnitt bzw. Raum (`setSections`, `setSub`, `showSub`), „‹ Räume“ führt zurück (`setBack`). In der Raum-Unterseite ist nichts mehr aufzuklappen
- **„Experte“ ist kein Aufklapper mehr:** seine Teile (gelesene Entitäten, Regler, Erweitert) sind schlichtere Kacheln am Ende der Seite unter „Experte – selten nötig“
- **Strom & Aktivität vorn:** die Gruppe mit Leistungssensoren und Sensor-Eimer steht als eigene Kachel auf der Seite Haus statt unter Experte (`MAIN_GROUPS`)
- Sprünge aus Übersicht und Diagnose öffnen direkt den passenden Abschnitt; „Erweitert“ hat die Kennung `set-adv`
- Tests: `tests/test_ebene2_66.py`

## 0.65.1
- **Fix Sensor-Eimer: Lampen und Mediaplayer wählbar.** Die Auswahl in den Einstellungen (`GET api/entities`, `PICK_DOMAINS`) kannte die Bereiche `light` und `media_player` nicht – im Feld „Aktivität (Lampen, Bewegungsmelder …)“ erschienen deshalb nur Schalter und Melder
- Test in `tests/test_sensor_bucket63.py`: alle Bereiche des Sensor-Eimers stehen in der Auswahl

## 0.65.0
- **Räume, die keine sind, dauerhaft ausblenden:** In der Raumansicht (Einstellungen → Räume, Kachel antippen) „Ausblenden – kein Raum“. Bisher ließ sich ein Raum nur abwählen und blieb als blasse Kachel stehen. Ausgeblendetes steht in `hidden_rooms`, verschwindet aus den Kacheln (unten „x ausgeblendet – zeigen“ zum Wieder-Einblenden) und wird von der Erkennung übergangen – auch nach Updates und neuer Suche
- Tests: `tests/test_hidden_rooms65.py`

## 0.64.0
- **Ersparnis gegenüber festem Zeitplan** (Konzeptpapier, Abschnitt 8, `savings_compare.time_saving`): Stunden je Woche weniger geheizt als mit dem eingestellten Wochenplan – gelernte Nachtzeiten (nur mit „Gelernte Zeiten verwenden“, sonst „möglich“) und Stunden, in denen niemand zu Hause war (außerhalb der festen Nacht). Immer sichtbar, auch ohne Gasdaten
- **Ersparnis gegenüber früher, witterungsbereinigt** (`savings_compare.compare`): Heizgas je Gradtag (G 20/15, nur volle Heiztage unter 15 °C, ohne Warmwasser-Anteil) der letzten 30 Tage gegen einen **selbst gewählten Vergleichszeitraum** (kv `savings.ref`, höchstens ein Jahr, je Zeitraum mindestens 7 Heiztage) – so bleiben Zeiten mit früheren Automationen oder Tado-Zeitplänen draußen
- Übersicht → Haus → Ersparnis zeigt beides unter der Modell-Schätzung; `GET api/savings`, `POST api/savings/ref` {from, to}
- Tests: `tests/test_savings64.py`

## 0.63.0
- **Sensor-Eimer für die Nachtzeiten** (Konzeptpapier, Abschnitt 6): neue Einstellung `activity_sensors` (Einstellungen → Haus → Experte → Strom & Aktivität) – Lampen, Schalter, Bewegungs-/Türmelder, Mediaplayer. Je Messpunkt die Zahl der Entitäten, die an sind (Spalte `activity_n`); ein Abschnitt ist wach, wenn die Hausleistung über der Schwelle liegt oder eine Entität an ist. Geht auch ohne Leistungssensor. Plausibilität: kurze einzelne Aktivität nachts (Toilette) unterbricht nur; Beginn und Ende setzt, was länger anhält (2 von 3 Abschnitten) oder mehrere bestätigen. Je Nacht steht die Quelle (`src`: strom, eimer, beide)
- **Sicherheitsangabe:** je Wochentag „sehr sicher“ (ab 5 Nächten, Streuung bis 30 min), „sicher“ oder „unsicher“ (`sure_start`, `sure_end` im Plan); unter dem Wochenplan die Zeile „Aufwachen werktags 04:50, sehr sicher · Wochenende 08:10, sicher“
- Gelernt wird weiter die Aufwachzeit (Nachtende); den Heizstart rechnet das Vorheizen je Raum zurück
- Tests: `tests/test_sensor_bucket63.py`

## 0.62.0
- **Override „nur jetzt“** (Konzeptpapier, Abschnitt 7, `override.py`): **Nacht**, **Anwesend** oder **Abwesend** für das ganze Haus – im Reiter Heizen unter den Kacheln und als Karte `custom:heatpilot-mode-card` (HACS „HeatPilot Card“ 0.4). Eine einzige Art, gedacht für Ausnahmen: setzt Nacht-, Komfort- bzw. Abwesenheitstemperatur für alle Räume mit „macht mit“ (bei „HeatPilot steuert“) und endet von selbst am nächsten Schaltpunkt des normalen Plans (höchstens 24 h), wenn der Plan von selbst dort ist, bei „Abwesend“ wenn jemand heimkommt, bei „Anwesend“ wenn alle weg sind. Noch einmal tippen beendet es. Ein Boost geht vor; gelernt wird weiter wie sonst
- Neu: Aktion `override` {mode: nacht|anwesend|abwesend|aus} in `POST api/heat/override` und im Befehl der Karten, `sensor.heatpilot_modus` (Zustand auto/nacht/anwesend/abwesend, Ende `until`), `override` in `api/heat` → control
- Fix aus 0.60: die neuen Raum-Kacheln der Einstellungen nutzten die Klasse `.room-tiles` des Reiters Heizen mit – jetzt `.rt-grid`
- Einstellungen → Haus → „Karten für Home Assistant“ nennt auch die Karte „Nur jetzt“
- Tests: `tests/test_override62.py`

## 0.61.0
- **Kessel und Haus auf einen Blick** (Konzeptpapier, Abschnitt 5): oben auf den Seiten Kessel und Haus die eingestellten Aktoren und Sensoren als Gerätekarten (Wert mit Einheit, Entität, „nicht erreichbar“ rot, „nicht gewählt“ blass) – Kessel: was HeatPilot schreibt (Vorlauf-Soll, Heizbetrieb, Antipendelzeit, Warmwasser-Soll, Desinfektion) und was es liest (Vorlauf Ist/Soll, Rücklauf, Brenner, Leistung, Speicher, Ladung); Haus: Außen (Außenfühler, Wetter), Verbrauch (Gaszähler, Anforderung, Leistung), Anwesenheit (Personen, Urlaub). Werte übersetzt (an/aus, zu Hause, Wetterzustand). Geändert wird weiter unten bzw. unter „Experte“
- Tests: `tests/test_glance61.py`

## 0.60.0
- **Einstellungen → Räume als Kacheln** (Konzeptpapier, Abschnitt 5): alle Räume nebeneinander mit Name, Ist/Soll und einer **Qualitätsanzeige** – Thermostatstufe (1 indirekt, 2 Soll, 3 Ventil), Raumfühler vorhanden, Lernfortschritt des Raummodells („Modell plausibel“ / „lernt“ / „neu“); gelb, wo sich Nachrüsten oder Warten lohnt. Abgewählte Räume blass („lernt nicht“)
- **Raumansicht:** Ein Klick auf eine Kachel öffnet darunter den Raum – oben die Geräte als Karten (Thermostat mit Ist, Soll und Ventil, Raumfühler, Feuchte, Ventil/Heizleistung, Ventilstellung; „nicht erreichbar“ rot; fehlt der Raumfühler: „dringend empfohlen“), darunter die bisherigen Einstellungen. Die Zeilen „automatisch gefunden“ je Raum (`roomStates`) entfallen – die Gerätekarten zeigen dasselbe
- **tado: „indirekte Regelung, träge (ca. 5 min)“** an der Thermostat-Karte (Abschnitt 3)
- Kacheln und Gerätekarten werden mit dem Status alle 30 s aktuell
- Tests: `tests/test_room_tiles60.py`

## 0.59.2
- **Fehlerbericht** (Konzeptpapier, Abschnitt 8 „Diagnose und Logs“): neuer Knopf oben in Live → Diagnose → Dateien, `GET api/report?hours=12|24` (`report.py`). ZIP mit `info.json` (Version, Kesselmodell aus der Geräteregistry von Home Assistant, Thermostatstufe 1–3 je Raum, Schalter, Selbsttest), `langzeit_30_tage.json` (das Gelernte mit Stundenwerten, `diagnostics.export`) und `kurzzeit_<h>h.csv` (30-s-Werte). **Anonymisiert:** Raum-, Bereichs-, Personen- und Ortsnamen, Gerätenamen, Raumkennungen und Entitäten ersetzt („Raum 1“, `climate.raum_1`, `sensor.e1` …), Koordinaten, EMS-ESP-Adresse und Benachrichtigungsziele entfernt; EMS-ESP-Entitäten bleiben lesbar
- **„Fehler auf GitHub melden“:** öffnet das neue Issue-Formular `.github/ISSUE_TEMPLATE/fehler.yml` – vorher eine ausdrückliche Rückfrage zum Datenschutz (auch anonymisiert zeigen die 30-s-Werte, wann jemand zu Hause ist und schläft); das Formular verlangt dieselbe Bestätigung als Pflicht-Häkchen
- **Volle Daten eingeklappt:** Diagnose-Datei, Gelerntes und 30-s-Werte stehen jetzt unter „Volle Daten – Achtung, sensible Daten“
- Tests: `tests/test_report592.py`

## 0.59.1
- **Klimaanlagen sind keine Räume** (Konzeptpapier, Abschnitt 8 „Automatische Raumerkennung“): climate-Entitäten mit den Betriebsarten `cool`, `dry`, `fan_only` oder `heat_cool` schlägt die Erkennung nie mehr als Raum vor – weder im Betrieb ohne gespeicherte Räume noch in den Einstellungen (`discovery.is_air_conditioner`), auch nicht von Tado oder HomeKit
- Schon vorhanden und in der Doku klargestellt: Räume kommen automatisch aus den Climate-Entitäten, mehrere Thermostate im selben Home-Assistant-Bereich bilden einen Raum, und abgewählte Räume bleiben abgewählt, sobald Räume gespeichert sind (auch nach Updates und neuer Suche)
- Tests: `tests/test_rooms_ac591.py`

## 0.59.0
- **Rückfall-Vorlauf gestrichen** (Konzeptpapier UI & Rollout, Abschnitt 8): Ohne Wärmeabnahme fällt der Kessel ohnehin zurück, und fällt der Raspberry Pi aus, greift ein Wert aus Home Assistant nicht. Einen festen Vorlauf stellt nur der Drehschalter am Kessel ein. Entfernt: die Einstellung `boiler_fallback_flow` (alte Werte werden ignoriert), das einmalige Schreiben beim Zurückschalten auf Aus/Beobachten (`BoilerControl.fallback`), der Rückfall-Vorlauf ohne rechenbares Ziel (jetzt: nichts schreiben, nach 15 min Meldung), die Erkennung „Eingriff des Wächters“ (`_watchdog_hit`), das Attribut `rueckfall_vorlauf` am Heartbeat und die Zeile in „Bereit für die Steuerung?“
- **Wächter meldet nur noch:** Die vorgeschlagene Automation (YAML und Klick-Anleitung) schickt nach 60 min ohne Heartbeat nur eine Meldung aufs Handy („Kessel prüfen; wenn es kalt wird, Drehschalter am Kessel auf Festwert stellen“) und schreibt nichts mehr. Bestehende Wächter mit Schreib-Aktionen bitte in Home Assistant durch das neue YAML ersetzen
- **Doku: Notfallanleitung** „Notfall: HeatPilot fällt aus“ – Add-on neu starten, sonst Drehschalter am Kessel auf Festwert
- Tests angepasst (`test_boiler41`, `test_v41_review`, `test_watchdog_yaml55`, `test_ui_v41`, `test_ui_v44`, `test_ui_v48`, `test_boiler_period48`)

## 0.58.1
- **README und DOCS: Support-Umfang** (Konzeptpapier UI & Rollout, Abschnitt 8): getestet an einer Anlage, alles andere „Community / ungetestet“ ohne Anspruch auf Hilfe; Kessel nur mit EMS-Bus über EMS-ESP; Thermostate in drei Stufen (1 tado V3 indirekt und träge, 2 Zigbee mit Soll, 3 Ventil direkt per PID wie Shelly TRV), tado X ungetestet; externer Raumfühler dringend empfohlen
- **Voraussetzung am Kessel gut sichtbar:** externe Regler, die Vorlauf-Soll oder Heizbetrieb schreiben (z. B. ES73), vor dem Steuern abbauen oder abschalten
- README: Abschnitt Oberfläche auf den Stand 0.58

## 0.58.0
- **Einstellungen nach dem UI-Styleguide (`docs/ui-styleguide.md`):** Startseite mit drei Kacheln **Räume** (Räume, Räume steuern, Nachtzeiten), **Kessel** (Kesseldaten, Kessel steuern, Warmwasser steuern, Temperaturen und Desinfektion) und **Haus** (EMS-ESP, Haus, Gas & Kosten, Anwesenheit & Urlaub, Benachrichtigungen, Karten für Home Assistant) – höchstens zwei Ebenen statt zehn Unterseiten. Seltenes (gelesene Entitäten, Regler, Erweitert) steht am Ende jeder Seite im ausklappbaren Bereich **Experte**; die Zahl fehlender Entitäten steht an der Kachel
- **Diagnose im Reiter Live:** Selbsttest, Bereitschaft, Modelle, Protokoll, Sensoren, Log und Dateien stehen am Ende von Live (geladen beim ersten Öffnen); alle Sprünge („Einzelheiten ›“, Protokoll) führen dorthin
- **Einheitliche Schrift und Karten:** Schriftgrößen nur noch Titel 16, Text 13, Klein 12 px plus Zahl (24) und große Zahl (40) als CSS-Variablen; Karten mit gleichem Innenabstand 16 px, Eckenradius 12 px (Bedienelemente 8 px)
- **Übersicht → Jetzt grafisch:** je Raum ein Balken bis zur Ist-Temperatur (orange, solange das Thermostat heizt) mit Strich beim Soll, Ist / Soll rot unter Soll −0,3 K; Kessel als drei Kacheln Brenner (an/aus, Leistung bzw. „lädt Warmwasser“), Vorlauf und Warmwasser je Ist/Soll aus den 30-s-Werten (`api/live`, alle 30 s mit dem Status). Die Textzeilen „x von y am Soll“ und Wetter entfallen – das Wetter steht nur noch in der Karte Wetter. Dort heißt der Balkenteil „Stündlich“ (nicht mehr wie die Karte „Nächste 24 Stunden“); unter Bereiche zeigt Warmwasser die gemessenen Ladungen statt der Temperatur, die schon unter Jetzt steht
- **Karte „Modelle“ unter Live → Diagnose** statt in der Übersicht (eine Stelle, direkt über „Modelle – Einzelheiten“); `openModels` entfällt
- Verweise in Oberfläche, Meldungen, DOCS und README auf die neuen Orte umgestellt („Einstellungen → Kessel“, „→ Haus → Experte“, „Live → Diagnose“); alte Seitennamen ohne Alias entfernt

## 0.57.1
- **Antipendelzeit 5 statt 10 min, wenn Räume auf Wärme warten:** Der Kessel zählt die Sperre ab dem Schreiben neu (26.10.: Arbeitszimmer hochgesetzt um 18:41, Sperre auf 10 min gesetzt, Brenner erst 18:53). Mit 5 min springt er deutlich früher an; taktet er (ab 6 Starts je Stunde), gilt weiter die lange Sperre

## 0.57.0
- **Warmwasser-Ladung ist keine fremde Änderung mehr:** Der Kessel schaltet beim Laden auch den Heizbetrieb an. Stand er bei HeatPilot auf „aus“, zählte das als fremder Schreiber bzw. Fehlschlag – Meldung „konnte nicht ausschalten“ (26.10. 16:26) und nach zwei solchen Ereignissen Pause „Kessel über HeatPilot“ (27.10. Ladung 03:05 → morgens keine Heizung). Jetzt gilt während einer Ladung wie beim Vorlauf-Soll auch beim Heizbetrieb: keine Prüfung, kein fremder Wert
- **30-s-Protokoll mit Schreibvorgängen:** neue Spalte `hp_geschrieben` – alles aus dem Protokoll seit dem vorigen Punkt (geschrieben, nicht übernommen, fremde Änderung, Pause, Räume, Warmwasser)
- Tests: `tests/test_dhw_heating57.py`

## 0.56.9
- **Vorheizen gemeinsam beginnen:** Heizt ein Raum schon vor, fangen die Räume, die zum selben Ziel binnen 45 min selbst anfingen, gleich mit an (`heatup.start_together`) – der Kessel heizt ja schon, und nur offene Thermostate holen die Wärme ab. Fall 25.10.: Vorlauf 55 °C ab 17:25, die Thermostate erst ab 18:30 offen, bei der Ankunft 18:45 alle Räume 0,4–1,4 K zu kalt
- **Vorheizdauer nie kürzer als das Raummodell:** die gelernte Geschwindigkeit (0.50.5) darf das Vorheizen nur noch verlängern, nicht mehr verkürzen – so beginnen Räume und Kessel zur selben Zeit
- Tests: `tests/test_preheat_together569.py`

## 0.56.8
- **Desinfektion: warten, bis das Vorlauf-Soll des Kessels wieder niedrig ist** (statt „Brenner einmal aus“): HeatPilot startet die Desinfektion nur und ändert weder Vorlauf noch Warmwasser; Weg B schreibt erst wieder, wenn der Kessel sein hohes Lade-Soll verlassen hat (unter dem eigenen bzw. höchsten Vorlauf + 5 K), höchstens 4 h
- **Kurzes Changelog für Home Assistant:** `ems_heatpilot/CHANGELOG.md` mit den letzten Versionen in Stichworten – das zeigt Home Assistant beim Update an (dieses ausführliche bleibt im Repository)

## 0.56.7
- Taster-Erkennung aus 0.56.6 wieder entfernt (unnötig). Es bleibt die einfache Regel aus 0.56.5: Während und nach einer Desinfektion schreibt Weg B kein Vorlauf-Soll, bis der Brenner einmal aus war

## 0.56.5
- **Desinfektion: Weg B wartet, bis der Brenner einmal aus war.** Beim Halten der Temperatur fällt die Meldung „Desinfektion“ bzw. „lädt“ zwischendurch weg, der Kessel heizt aber mit seinem eigenen Soll weiter. HeatPilot hielt das für fertig, schrieb sein Vorlauf-Soll, der Kessel nahm es nicht an („nicht übernommen“) – und der Brenner ging in die Taktsperre. Jetzt gehört das Vorlauf-Soll nach einer Sonderladung dem Kessel, bis der Brenner einmal aus war (höchstens 4 h); kein Schreiben, keine Prüfung, kein Fehlschlag
- Tests: `tests/test_disinfect_hold565.py`

## 0.56.4
- **Einstellungen → Erweitert → „Karten für Home Assistant“:** zeigt, ob der Befehls-Helfer da ist (sonst können die Karten nur anzeigen), die Einrichtung über HACS mit Link und das YAML der drei Karten (Räume mit deinen Raum-Sensoren, Steuerung, Wetter mit deiner Wetter-Entität) zum Kopieren. Neu: `GET api/cards`
- Klare Aufteilung: das Soll eines Raums stellt die Raumkachel über das Thermostat-Pop-up von Home Assistant; die Karten senden nur noch `boost`, `schedule` und `mode` (der Befehl `temp` entfällt)
- Tests: `tests/test_cards564.py`

## 0.56.3
- **Raum-Sensoren heißen nach dem Raum:** `sensor.heatpilot_raum_<raumname>` nach dem Raumnamen in HeatPilot (z. B. `sensor.heatpilot_raum_kleines_bad`, Umlaute ohne Punkte, gleiche Namen mit _2) statt nach dem Thermostat (`…_tado_smart_thermostat_su…`). Nur die Räume, die HeatPilot nutzt; Sensoren mit altem Namen entfernt HeatPilot von selbst – in Karten die neuen Namen eintragen

## 0.56.2
- **Karten-Sensoren vollständig:** `sensor.heatpilot_raum_*` tragen jetzt alles, was die Raumkachel braucht (HeatPilot steuert, manuell bis, Pause, erreichbares Soll, Vorheizen mit Vorlauf, Wunsch-Öffnung und „von Hand“ bei ventilgeführten Räumen, Reihenfolge wie in HeatPilot); `sensor.heatpilot_boost` nennt je Boost die Gesamtdauer (Fortschrittsbalken). Karten: Repository `heatpilot-card` (HACS, Typ Dashboard)

## 0.56.1
- **Wetter jetzt in der Übersicht:** oben in der Karte „Wetter“ wie eine Wetter-Karte in Home Assistant – Symbol nach Zustand, große Temperatur, Zustand auf Deutsch, gefühlt, Spanne der nächsten 24 h, dazu Wind mit Richtung und Böen, Luftfeuchte, Luftdruck, UV und Wolken; darunter wie bisher die Stundenbalken. `api/weather` liefert dafür `now` (aus der Wetter-Entität)
- Tests: `tests/test_weather552.py` erweitert

## 0.56.0
- **Grundlage für die HeatPilot-Karten in Home Assistant** (HACS-Repository `heatpilot-card` folgt): je Raum `sensor.heatpilot_raum_<raum>` mit den Werten der Raumkachel (Ist, Soll, Betriebsart, heizt, Ventil, Luftfeuchte, Phase, nächster Wechsel, Boost), `sensor.heatpilot_boost` mit den laufenden Boosts und dem Ergebnis des letzten Befehls, alle 30 s und direkt nach einem Befehl aktualisiert
- **Bedienen ohne Admin-Rechte und ohne Port:** HeatPilot legt den Helfer `input_text.heatpilot_befehl` an; die Karten schreiben Befehle (Boost, Zeitplan, Soll, Betriebsart) als JSON hinein, HeatPilot führt sie aus wie die Knöpfe im Reiter Heizen (`heat_actions.py` – eine Stelle für Seite und Karten), leert das Feld und meldet das Ergebnis
- Tests: `tests/test_card_bridge56.py`

## 0.55.2
- **Wetter · 24 Stunden in der Übersicht:** unter „Jetzt“ je Größe eine Zeile mit 24 Stundenbalken (etwa 1 cm hoch): Temperatur, Regen (blass dahinter die Wahrscheinlichkeit), Wolken, Sonne (UV-Index), Wind (blass dahinter die Böen), links die Spanne. Aus der stündlichen Vorhersage, die HeatPilot ohnehin abruft; was die Wetter-Integration nicht liefert, fällt weg. Neu: `GET api/weather` (`web_weather.py`)
- Tests: `tests/test_weather552.py`

## 0.55.1
- **Wächter als YAML zum Kopieren:** „Anleitung Wächter“ (Einstellungen → Kessel) zeigt die fertige Automation mit deinen Entitäten, dem Rückfall-Vorlauf und deinen Benachrichtigungszielen (Handy-App direkt, notify-Entität über `notify.send_message`, ohne Ziel eine Meldung in Home Assistant) und einen Knopf „YAML kopieren“; die Klick-Anleitung ist darunter aufklappbar. Ohne gewählte Vorlauf-Entität oder bei Rückfall unter 35 °C gibt es kein YAML
- Tests: `tests/test_watchdog_yaml55.py`

## 0.55.0
- **Übersicht neu: schneller Überblick statt Textwand.** Drei Karten oben: **Jetzt** (Räume „x von y am Soll“ und wer darunter liegt, neu das Wetter mit Außentemperatur, Wind und Spanne der nächsten 12 h, Warmwasser, Kessel, zuletzt geschrieben), **Nächste 24 Stunden** (was HeatPilot vorhat, als Zeitleiste aus der Vorschau: Raumphasen mit Soll, Warmwasser-Soll, Desinfektion, Heizbetrieb an/aus, Vorlauf-Spanne) und **Modelle**
- Empfehlungen je eine Zeile, der Beleg klappt beim Antippen auf; die Ersparnis ist eine Zeile mit Sprung nach Haus, wo jetzt auch die Ersparnis-Karte und der Lernstand stehen; die Erklärsätze unter „Räume“ sind weg
- `api/summary` liefert den Wind von jetzt (`wind`, m/s)

## 0.54.0
- **Wind im Raummodell:** Bei Sturm kühlt das Haus schneller aus – bisher war das Auskühlen je Raum eine feste Zahl. Jetzt lernt jedes Raummodell zusätzlich, wie stark der Wind auskühlt (Auskühlen = Grundrate + Anteil je m/s Wind, nie negativ): ein zugiger Raum lernt viel, ein geschützter „kaum Wind“. Der Wind kommt aus der Wetter-Integration (`wind_speed`, jede Einheit) und wird ab jetzt mit aufgezeichnet
- Steuerung, Vorheizen, Vorschau und Kessel rechnen mit dem Wind von jetzt: bei Sturm früher vorheizen und etwas mehr Vorlauf, damit die Räume nicht absacken
- **Gelerntes bleibt:** Modelle älterer Versionen laden unverändert, der Wind-Anteil beginnt bei 0. Gelernt wird er erst ab jetzt (die Historie hat keinen Wind) – sicher wird er nach einigen windigen und ruhigen Tagen. Übersicht → Modelle zeigt je Raum „Wind: kühlt bei 10 m/s um … % schneller aus“
- **Tests:** neu `tests/test_wind54.py`

## 0.53.0
- **Raummodell genauer – Form des Heizkörpers gelernt:** Bisher rechnete jedes Raummodell die Heizkörperwärme linear als (Vorlauf − Raum) × Ventilöffnung. Nachgerechnet an einem 7-Tage-Export (6 Räume, Vorhersage über 1 h): Beim Heizen war es durchweg zu langsam, bei mehr als 50 °C Vorlauf um 0,5–1 K/h (daher das Überschwingen beim Vorheizen). Jetzt gilt Wärme ∝ (Vorlauf − Raum)^n × Öffnung^p:
  - **Ventilkennlinie p = 0,5:** Schon ein wenig geöffnetes Ventil bringt viel Wärme (die gemeldete Heizleistung ist nicht der Durchfluss) – Fehler beim Heizen −20 %
  - **Exponent n = 1,3 / 1,6 / 2,0:** zusammen mit p −26 %, bei > 50 °C fast ohne Versatz. Die Daten wählen meist 2,0 – steiler als der Lehrbuchwert 1,3 (Thermostat am Heizkörper, Hydraulik)
  - **Je Raum gewählt:** Alle 8 Formen (n × p ∈ {1; 0,5}) lernen mit, die mit dem kleinsten Vorhersagefehler in Schritten mit Heizbetrieb gilt – erst ab ~48 solchen Schritten und nur, wenn sie die gültige um 2 % schlägt. Start ist die lineare Form wie bis 0.52: Ein Ventil, das wirklich linear wirkt, bleibt unverzerrt. Mit dem echten Code nachgerechnet (Neulernen über die 7 Tage): alle 6 Räume genauer, Fehler je 30-min-Schritt mit Heizbetrieb 0,80 → 0,72 K/h
  - Geprüft und **nicht** übernommen, weil ohne messbaren Gewinn: Totzeit bzw. Speichermasse des Heizkörpers, eigener Term für den Messort am Heizkörper, Mittel aus Vor- und Rücklauf
- **Gelerntes bleibt:** Modelle älterer Versionen laden unverändert als lineare Form (die übrigen Formen umgerechnet: gleiche Wirkung bei 20 K und halber Öffnung). Beim ersten Start wird der alte Stand unter `model.room.pre053.<Raum>` gesichert und der Raum aus den gespeicherten Daten neu gelernt – der erste Start dauert dadurch etwas länger. Der gespeicherte Stand enthält weiter die lineare Form unter `rls` (ältere Versionen laden ihn)
- Mitgezogen: Gleichgewicht, Aufheizzeit und Halte-Vorlauf rechnen die gewählte Form (numerisch, wo nötig), ebenso die Abnahme der Kesselleistung und die Vorsteuerung ventilgeführter Räume. Diagnose: Heizwirkung bei 20 K über Raum und offenem Ventil (vergleichbar über alle Formen), dazu Exponent und Ventilkennlinie
- **Tests:** neu `tests/test_model_form53.py` (synthetischer Raum mit ΔT^n- und Öffnung^0,5-Physik: das lineare Modell liegt bei hohem Vorlauf bzw. kleiner Öffnung > 0,4 K/h daneben, das neue < 0,1 K/h; Wahl der Form; linearer Raum bleibt linear; Umrechnen und Neulernen alter Modelle)

## 0.52.4
- **Boost-Dialog:** Der Schieberegler zeigt neben der Dauer gleich das Ende – „Dauer 1:30 h · bis 18:44“

## 0.52.3
- **Boost mit Endzeit:** Heizen zeigt beim laufenden Boost die Restzeit und das Ende als Uhrzeit – Kachel „läuft · noch 2:00 h bis 18:44“, je Raum „Boost · 23° · 2:00 bis 18:44“

## 0.52.2
- **Abgebauter Regler ist kein Fehler mehr:** Seine Werte (Betriebsart, Vorlauf des Reglers, Heizkurve, Termine) fehlen zu Recht. Entitätenseite und Diagnose → Alle Sensoren zeigen sie als „Regler abgebaut – nicht gebraucht“ statt „nicht verfügbar“/„fehlt“ und zählen sie nicht mehr als Problem – wenn „Regler ist abgebaut“ angehakt ist oder EMS-ESP antwortet und kein Gerät „thermostat“ meldet. Live: „Regler –“ und die leere Linie „Vorlauf-Soll (Regler)“ verschwinden ohne Regler
- **Aufgeräumt:** ungenutzter Code entfernt, Fahrplan im README um Ventil-PID (0.51) und Gast-Ansicht (0.52) ergänzt
- **Tests:** neu `tests/test_revision522.py`

## 0.52.1
- **Test-Suite entschlackt:** Die in fast jeder Feature-Testdatei wiederholten Strukturprüfungen (Module ≤ 600 Zeilen mit Docstring, Funktionen ≤ 60/65 Zeilen, Version/CHANGELOG konsistent) macht jetzt eine zentrale Datei `tests/test_struktur.py` für das ganze Paket – mit Bestandsschutz für 24 ältere, längere Funktionen, die nicht weiter wachsen dürfen. 14 doppelte Tests entfernt, keine Änderung am Add-on selbst

## 0.52.0
- **Gast-Ansicht für Lovelace:** Der Reiter „Heizen“ lässt sich als Webpage-Karte ins Dashboard einbinden, damit alle im Haushalt (auch ohne Admin-Rechte) die Heizung bedienen können – Boost, Soll, zurück zum Zeitplan. Dazu in den Add-on-Einstellungen → Netzwerk den Port 8099 freigeben (Standard aus) und `http://<ha-adresse>:8099/` als Karte einbinden
- Wer über den Port kommt (statt über Ingress), ist Gast: Der Server erlaubt nur die Heizen-Endpunkte – Einstellungen, Diagnose, Export und die Pause sind hart gesperrt (403); die Oberfläche blendet die übrigen Reiter aus. Der Port hat keine eigene Anmeldung: nur im eigenen Netz freigeben, nie ins Internet weiterleiten
- **Tests:** neu `tests/test_guest52.py`

## 0.51.0
- **Ventilgeführte Räume (z. B. Shelly BLU TRV):** Je Raum neu die Führung „Temperatur“ (Soll ans Thermostat, wie bisher) oder „ventilgeführt“ – dann stellt HeatPilot die Ventilöffnung in Prozent selbst, über eine PID-Regelung mit Vorsteuerung aus dem Raummodell. So schließt das Ventil, bevor der Raum über das Ziel schießt. Die Verstärkung lernt je Raum (pendelt der Raum, runter; bleibt er träge unter Soll, hoch). Einstellungen → Räume → Einzelheiten: „Führung“ und „Ventilstellung“ (die number-Entität des TRV, 0–100 %)
- **Harter Schreibweg:** Ventil-Prozente gehen nur über `Control.set_valve` auf die eine zugewiesene Entität, nur ganze Prozent 0–100, innerhalb der Grenzen der Entität – alles andere wird abgewiesen. Höchstens ein Schreiben je 5 min (Sprünge ab 15 Punkten sofort, Änderungen unter 3 Punkten nie – schont Motor und Batterie); 60 s nach dem Schreiben wird zurückgelesen, nach 3 Fehlschlägen pausiert der Raum 1 h mit Meldung. Wer von Hand dreht, behält das Ventil 1 h. Ohne Raumtemperatur stellt HeatPilot nach 30 min einmal den sicheren Wert 40 %
- **Automatischer hydraulischer Abgleich** (ventilgeführte Räume): Bleibt ein Raum am Anschlag unter Soll, während ein anderer sein Soll mit wenig Öffnung hält, senkt HeatPilot dem leichten Raum den Öffnungs-Deckel um 5 Punkte je Tag (nie unter 40 %); nach 3 ruhigen Tagen gehen die Deckel zurück Richtung 100 %. Der handgeführte Abgleich (Empfehlungen zur Voreinstellung) bleibt für temperaturgeführte Räume
- Die Soll-Schiene und die Ventilführung (Stufe 2) fassen ventilgeführte Räume nicht an; gelernt wird der Raum weiter (das gestellte Prozent ist sein Ventilwert). Raumkarte zeigt „Ventil · komfort 21° · 45 %“
- **Tests:** neu `tests/test_valve_pid51.py`, `tests/test_balance_auto51.py`

## 0.50.6
- **Live:** Zeitraum „1 h“; Vorlauf-Soll ohne den Ruhewert (7 °C) gezeichnet – der Chart ist nicht mehr gestaucht; Linien lassen sich über die Legende aus- und einblenden
- **Kachel Rücklauf** mit Spreizung und abgenommener Wärme (kW je K aus den Brennerläufen im Zeitraum)
- **Kachel Warmwasser:** wann der Speicher die Einschaltschwelle (Soll − Hysterese) erreicht, aus dem Gefälle der letzten Stunde

## 0.50.5
- **Sofort senken, wenn kein Ventil mehr offen ist:** Nimmt kein Raum mehr Wärme ab, senkt HeatPilot den Vorlauf gleich – ohne die 10 min Haltezeit und ohne auf den laufenden Brenner zu warten. Heute früh blieb er nach dem Vorheizen noch 10 min auf 53–58 °C, obwohl alle Ventile zu waren
- **Vorheizen knapp unter dem Ziel:** Beim täglichen Vorheizen bekommt das Thermostat zuerst das Ziel minus 0,5 K – die Restwärme des heißen Heizkörpers bringt den Rest; mit dem Ende des Vorheizens das echte Soll. Heute früh schossen die Räume um 0,7–1,5 K über
- **Vorheizen lernt je Raum:** Nach jedem Vorheizen vergleicht HeatPilot geplante und tatsächliche Dauer (Geschwindigkeit 0,5–3 × Raummodell → der Beginn rückt passend) und die Spitze mit dem Ziel (Abstand 0–1,5 K). Vor dem Ende eines Urlaubs wird nicht gelernt
- **Tests:** neu `tests/test_heatup505.py`

## 0.50.4
- **Aufheizen und Vorheizen aus den Raummodellen statt fest +5 K:** Heizt ein Raum auf, nimmt HeatPilot den niedrigsten Vorlauf, mit dem er laut Raummodell in etwa 1 h sein Soll erreicht (mindestens 35 °C bzw. Halten, höchstens der höchste Vorlauf)
- **Tägliches Vorheizen mit einem gemeinsamen Vorlauf:** für alle Räume, die zum Ziel (z. B. Nachtende) aufheizen müssen – so hoch, dass der langsamste es in etwa 1 h schafft und die Räume zusammen die Mindestleistung des Kessels abnehmen. Jeder Raum beginnt so spät, dass er bei diesem Vorlauf rechtzeitig fertig ist (ein Raum, der 0,2 h braucht, 12 min vorher). Vor dem Ende eines Urlaubs bleibt es sanft
- Im Raum: „Vorheizen ab 05:48 (46 °C)“
- **Tests:** angepasst; das Testhaus hat ein realistischeres Raummodell (Halten 41 °C, Aufheizen 46 °C in 1 h)

## 0.50.3
- **Vorheizen mit Aufheiz-Vorlauf nur täglich** (Nachtende, Heimkehr). Vor dem Ende eines Urlaubs bleibt es sanft: früh mit niedrigem Vorlauf ab 35 °C
- Reicht die Zeit bis zum Ziel nicht (z. B. nur 1 h), rechnet HeatPilot wie bisher mit einem höheren Vorlauf – bis zum höchsten

## 0.50.2
- **Nach einem Boost zurück in den HeatPilot-Plan:** Endet ein Tado-Boost bzw. -Timer, folgt Tado wieder seinem eigenen Zeitplan („auto“). HeatPilot hielt das für eine Handänderung und ließ den Raum bis zum nächsten Phasenwechsel stehen. Jetzt schreibt HeatPilot sofort sein Soll zurück
- **Live → Je Raum einzeln:** unter jedem Raum der Plan wie im Reiter „Heizen“ (Phase, Soll, „Vorheizen ab 05:10“)

## 0.50.1
- **Vorheizen nach der Nacht nicht mehr fast immer 3 h vorher:** Das sanfte Vorheizen (0.46.5) suchte den niedrigsten Vorlauf ab 35 °C, der es innerhalb des Deckels schafft – und begann deshalb fast jede Nacht schon den ganzen Deckel vorher. Jetzt rechnet es mit dem Vorlauf, den der Raum beim Aufheizen ohnehin bekommt (Halten + 5 K); reicht der nicht, wie bisher höher
- **Räume zeigen, wann das Vorheizen beginnt:** „HeatPilot · Nacht 18° · Vorheizen ab 05:10“

## 0.50.0
- **Zuschlag „Raum kommt nicht hoch“:** Im 30-s-Protokoll blieben Küche, Flur und Wohnzimmer eine Stunde mit offenem Ventil unter Soll, während HeatPilot den Vorlauf auf 35–37 °C hielt – die Raummodelle hielten das für genug. Jetzt gilt unabhängig vom Takten: Steht ein Raum mindestens 0,3 K unter Soll mit dem Ventil ab 80 % und ist er in 30 min nicht um 0,2 K gestiegen, hebt HeatPilot den Vorlauf um 2 K je 15 min bis zur Obergrenze. Steigt der Raum wieder, bleibt die Stufe; am Soll geht es in 2-K-Schritten zurück. Andere Räume werden nicht überheizt (ihre Thermostate machen zu), Fußbodenräume zählen nicht. Im Ziel und in der Statuszeile: „Zuschlag +4 K (Flur, Wohnzimmer kommen nicht hoch)“
- **Takt-Boost nur noch am Takten:** an bei mindestens 3 Starts in der letzten Stunde mit Läufen unter 10 min und einem offenen Ventil, zurück in 2-K-Schritten 10 min nach dem Takten. Bisher brauchte er zusätzlich einen wartenden Raum – und sprang bei langen Pausen (zu tiefer Vorlauf, also wenige Starts) gerade dann nicht an, endete aber beim Takten nie, solange ein Raum sein Soll nicht erreichte
- **Nicht mitten im Brennerlauf senken:** Läuft der Brenner seit weniger als 10 min, wartet HeatPilot mit dem Senken des Vorlauf-Solls, bis er von selbst ausgeht oder 10 min gelaufen ist (das gehaltene Soll wird weiter jede Minute erneuert). Vorher schaltete das Senken von 47 auf 37 °C den Brenner nach 4,5 min ab
- **Abnahme-Regel ohne Sprünge:** Jedes Ventil zählt nach seiner Öffnung. Vorher ließ ein Ventil, das gerade über 5 % ging (Katzenzimmer 4 → 9 %), den Mindest-Vorlauf von 35 auf 49 °C springen – und zurück, wenn es wieder schloss
- **30-s-Export mit HeatPilots Entscheidung:** neue Spalten `hp_heizbetrieb`, `hp_ziel`, `hp_bedarf`, `hp_abnahme`, `hp_zuschlag_k`, `hp_boost_k`, `hp_starts_h`, `hp_lauf_min`, `hp_wartet`, `hp_kommt_nicht_hoch`, `hp_grund`, `hp_vorlauf_entscheidung` – damit eine Auswertung nicht mehr raten muss, warum das Vorlauf-Soll so stand
- **Tests:** neu `tests/test_boiler50.py`

## 0.49.3
- **Warmwasser-Ladung ohne Regler löste Fehler und Meldungen aus:** Der Kessel setzt sein Soll für die Ladung selbst (z. B. 75 °C) – oft schon, bevor er „lädt“ meldet, und noch kurz danach. HeatPilot sah darin ein Soll über der Grenze, schrieb sofort sein eigenes als Schutz, und die Prüfung meldete „Vorlauf-Soll 40 °C nicht übernommen (Kessel zeigt 75 °C)“ – bis zur Pause nach drei Fehlschlägen. Jetzt gilt als Ladung auch: Kessel zeigt ein Soll mindestens 5 K über dem eigenen, während der Speicher unter seinem Soll ist (ohne Speicherwerte: über dem höchsten Vorlauf), und 3 min nach dem Ende der Meldung. Kein Schreiben, kein Fehlschlag, kein fremder Schreiber in dieser Zeit. Das eigene, zuletzt geschriebene Soll zählt nie als Lade-Soll – der Schutz nach einem gesenkten höchsten Vorlauf greift weiter sofort
- Erneuert wird nur noch das eigene Vorlauf-Soll, nie ein Lade-Soll, das nach der Ladung noch steht
- **Tests:** neu `tests/test_boiler493.py`

## 0.49.2
- **30-s-Werte als CSV:** Die Live-Werte (Vorlauf, Rücklauf, Soll, Brennerleistung, Flamme, Pumpe, Warmwasser, Brennerstarts, Anlagendruck, je Raum Ist/Soll/Ventil/Feuchte) speichert HeatPilot jetzt alle 30 s auch in der Datenbank – 48 h lang, übersteht einen Neustart. Herunterladen unter Einstellungen → Diagnose → Dateien („30-s-Werte herunterladen“, 12/24/48 h). Damit lassen sich Wassermenge und Abnahme aus Vor- und Rücklauf genau nachrechnen
- **Tests:** neu `tests/test_live_log492.py`

## 0.49.1
- **Kessel pausierte nach „Heizbetrieb aus nicht übernommen“:** Braucht kein Raum Wärme, schaltete HeatPilot nach 15 min den Heizbetrieb aus. Mancher Kessel ohne Regler nimmt „aus“ nicht an – er steht aber längst auf seinem Ruhewert (Vorlauf-Soll 7 °C) und heizt nicht. Das zählte dreimal als Fehlschlag, dann pausierte Weg B. Jetzt schaltet HeatPilot den Heizbetrieb nicht aus, solange der Kessel auf dem Ruhewert steht; zeigt er bei der Prüfung nach „aus“ noch „an“, aber den Ruhewert, ist das kein Fehlschlag. Braucht wieder ein Raum Wärme, geht es ohne Umschalten sofort mit dem neuen Vorlauf-Soll weiter
- **Alte „Anderer Schreiber … → 7 °C“ verschwinden:** Vor 0.48.1 zählte der Rückfall des Kessels auf 7 °C noch als fremder Schreiber; der Hinweis blieb 24 h stehen. Solche Einträge vergisst HeatPilot beim Start
- **Tests:** neu `tests/test_boiler491.py`

## 0.49.0
- **Abwesenheit nach Entfernung (wie Tado):** Ist niemand zu Hause, senkt HeatPilot nicht mehr gleich auf die Abwesenheitstemperatur, sondern je 10 km bis zur nächsten Person (GPS) um einen Prozentsatz der Komforttemperatur – Standard 10 %: 21 °C → 19 °C in 10 km, 18 °C in 14 km, ab 24 km die Abwesenheitstemperatur. Neue Einstellung „Abwesend: je 10 km weniger (%)“ (`away_distance_pct`, 0 = wie bisher). Die Entfernung zählt erst nach 2 km Änderung neu, damit GPS-Schwankung das Soll nicht hin und her schreibt. Ohne GPS bleibt es bei der Abwesenheitstemperatur
- **Vorheizen nur, wenn es nötig ist:** Zur erwarteten Ankunft (und zur Rückkehr aus dem Urlaub) reicht jetzt Komfort minus 1 K – ein kaum ausgekühlter Raum heizt erst kurz vorher, nur ein stark ausgekühlter früh. Neue Einstellung „Zur Ankunft bis zu (K) unter Komfort“ (`arrival_margin_k`, Standard 1, 0 = bis Komfort)
- Vorschau rechnet die laufende Abwesenheit mit derselben Entfernung
- **Tests:** neu `tests/test_away49.py`

## 0.48.6
- **Abwesenheit: Räume werden wieder abgesenkt.** Die Ankunft laut Gewohnheit zählte schon ab einem Feld knapp über 50 % – auch wenn die Person zu dieser Zeit nur jeden zweiten Tag zu Hause ist und gerade weg war. Dann „kam“ sie immer gleich nach der Fahrzeit, die Ankunft rollte mit der Uhr mit (07:30 → 07:45 → 08:15 …) und das Haus heizte durchgehend vor, obwohl niemand da war. Jetzt zählt ein Feld erst, wenn es sich um mindestens 10 Prozentpunkte vom tiefsten Wert seit dem Verlassen abhebt (die nächste echte Heimkehr der Gewohnheit, etwa 17 Uhr); ist eine so erwartete Heimkehr 60 min vorbei und niemand da (und keiner per GPS auf dem Heimweg), zählt der Rest dieses Blocks nicht mehr
- **Kessel ohne Regler:** In den 10 min, bevor das Vorlauf-Soll sinkt, wurde es nicht erneuert – der Kessel fiel darin auf 7 °C, der Brenner ging aus und taktete. Jetzt erneuert HeatPilot auch dann jede Minute das gehaltene Soll; das 10-min-Fenster läuft dabei weiter
- **Heimkehr-Kontrolle und Reisen nicht mehr doppelt:** Eine Neuberechnung spielte behaltene Personenmodelle noch einmal ab und hängte dieselben Heimkehren und langen Abwesenheiten erneut an. Jetzt je Zeitpunkt ein Eintrag; vorhandene Doppel verschwinden beim nächsten Start
- **Tests:** neu `tests/test_presence486.py`

## 0.48.5
- Live: Brenner-Hinweis „heizt · ca. 9,7 kW · Flamme 20 µA“ (Leistung zuerst), Vorlauf ohne Regler nur „Soll 44 °C“ statt „Regler – °C“

## 0.48.4
- Live: Kachel „Pumpe“ zeigt groß nur an/aus, Modulation und Nachlauf im Hinweis; Brenner-Hinweis kürzer („Sperre 3 min (0A) · Räume warten“) – passt auch auf schmale Bildschirme

## 0.48.3
- Live → Brenner: Die Taktsperre nennt den Statuscode des Kessels (z. B. „Taktsperre 4 min (0A)“) bzw. „(geschätzt)“, ohne Sperre „bereit (0H)“; Hinweise in den Kacheln umbrechen auf zwei Zeilen statt abgeschnitten zu werden

## 0.48.2
- Antipendelzeit anpassen: Warten Räume auf Wärme (unter Soll, Ventil offen), wird die Sperre kurz (10 min) – auch wenn die Abnahme nicht reicht; lang bleibt sie nur, wenn der Kessel mit 6 und mehr Starts je Stunde taktet

## 0.48.1
**Vorlauf-Soll jede Minute erneuern**
- Ein Kessel ohne Regler verwirft das geschriebene Vorlauf-Soll nach einigen Minuten und zeigt dann seinen Ruhewert (z. B. 7 °C) – ein Regler sendet es sonst ständig neu. HeatPilot erneuert das Soll jetzt jede Minute (solange geheizt wird, nicht bei „nur Pumpe“, Pause, Sperre oder Warmwasserladung) und schreibt nach einem Rückfall sofort neu. Ein Rückfall gilt weder als fremde Änderung noch als „nicht übernommen“. Neue Einstellung `boiler_keepalive` (Standard an)
- **Tests:** neu `tests/test_keepalive481.py`

## 0.48.0
**Antipendelzeit anpassen**
- Neuer Schalter unter Einstellungen → Kessel: „Antipendelzeit anpassen“ (Standard aus). Bei „HeatPilot steuert“ führt HeatPilot die Taktsperre des Kessels mit: **10 min**, solange die Räume mit offenem Ventil die kleinste Brennerleistung beim Ziel-Vorlauf abnehmen und der Kessel nicht taktet; sonst der **Grundwert** (Wert am Kessel beim Einschalten, mindestens 25 min); ohne Wärmebedarf und während Warmwasser lädt bleibt sie, wie sie ist. Bisher blockierte die feste Sperre Starts auch in guten Momenten
- Geschrieben wird nur über Home Assistant auf die eine Entität der Antipendelzeit (wählbar unter Entitäten, leer = erkannt), ganze Minuten 5–60, nur bei Änderung ab 5 min und höchstens alle 15 min; Prüfung nach 60 s, fremde Änderungen werden erkannt und gemeldet, gesperrt wie das Vorlauf-Soll (Regler am Bus, „Heizen abschalten“). Beim Ausschalten schreibt HeatPilot einmal den Grundwert zurück. Bei „Beobachten“ steht nur im Protokoll, was HeatPilot schreiben würde
- Statusbox und Übersicht → Status zeigen eine Zeile „Antipendelzeit: 10 min (Abnahme reicht: …)“, solange die Funktion an ist
- Einstellungen → Kessel: Der Warnkasten „Ein Regler am Bus überschreibt das Vorlauf-Soll …“ erscheint nur noch, wenn laut Regler-Prüfung ein Regler am Bus ist oder es unbekannt ist. Mit „Regler ist abgebaut“ bzw. ohne Regler steht nur noch ein kurzer Hinweis auf Wächter und Rückfall-Vorlauf
- **Tests:** `tests/test_boiler_period48.py`, `tests/test_ui_v48.py`

## 0.47.5
- Live → Kessel: „Taktsperre noch … min“ erscheint nur noch, wenn der Kessel die Taktsperre selbst meldet (Status 0A). Vorher schätzte HeatPilot sie aus der Antipendelzeit und zeigte sie auch bei „0H – keine Wärmeanforderung“; eine Sperre durch HeatPilot gab es dabei nie

## 0.47.4
**„Kein Wärmebedarf“ des Kessels ist kein fremder Schreiber**
- Schreibt HeatPilot „nur Pumpe“ (20 °C), meldet mancher Kessel das Vorlauf-Soll danach als seinen eigenen Ruhewert (z. B. 7 °C). Das galt als „anderer Schreiber am Kessel“ und hätte nach zwei Fällen pausiert. Jetzt gelten zwei Vorlauf-Soll bis 20 °C als gleich – beides heißt „kein Wärmebedarf“
- **Tests:** `tests/test_boiler467.py` ergänzt

## 0.47.3
- Einstellungen → Diagnose: das Protokoll der Schreibvorgänge aktualisiert sich alle 30 s selbst (wie Kessel, Warmwasser und Steuerung seit 0.47.1)

## 0.47.2
**Offenes Ventil bekommt Wärme**
- Fordert ein Thermostat jetzt Wärme an (Ventil offen bzw. „heizt“), liefert der Kessel mindestens 35 °C (bzw. was die Abnahme verlangt) – auch wenn die Modelle gerade keinen Bedarf sehen, z. B. weil HeatPilot die Räume nur beobachtet und laut Plan Nacht ist, Tado aber weiterheizt. Vorher ging der Kessel dann auf „nur Pumpe“ (20 °C)
- **Tests:** `tests/test_boiler467.py` ergänzt

## 0.47.1
**Status ohne Neuladen**
- Einstellungen → Kessel, Warmwasser und Steuerung holen den Status jetzt alle 30 s selbst (wie Heizen und Übersicht) – neue Meldungen, Ziel, Entscheidung und letzter Schreibvorgang erscheinen ohne Neuladen der Seite

## 0.47.0
**„Nicht gefunden“ sperrt nicht mehr**
- Manche EMS-ESP-Stände beantworten die stündliche Abfrage einzelner Kesselwerte (`/api/boiler/<wert>`) nicht, obwohl es sie gibt – HeatPilot meldete dann „EMS-ESP lässt das Vorlauf-Soll nicht schreiben (selflowtemp nicht gefunden)“ und schrieb nicht. Jetzt sperrt nur noch ein ausdrückliches „nicht schreibbar“ von EMS-ESP; geschrieben wird ohnehin über Home Assistant, und die Prüfung 60 s nach jedem Schreiben bemerkt einen Fehlschlag. Gilt für Vorlauf-Soll, Heizbetrieb, Warmwasser-Soll und Desinfektion
- **Tests:** `tests/test_boiler467.py` ergänzt

## 0.46.9
**„Regler ist abgebaut“ – der Nutzer gibt das Go**
- Neuer Haken unter Einstellungen → Kessel: „Regler ist abgebaut“. Angehakt wartet HeatPilot nicht mehr auf die automatische Regler-Prüfung (manche EMS-ESP-Stände melden einen abgebauten Regler nie eindeutig). Nur wenn EMS-ESP trotzdem echte Werte eines Reglers liefert, bleibt es gesperrt; die Prüfung nach jedem Schreibvorgang (fremde Änderungen pausieren) bleibt wie bisher. Standard: aus – alte Einstellungen gelten unverändert
- **Tests:** `tests/test_regulator464.py` ergänzt

## 0.46.8
**Boost-Ende schaltet nie aus oder auf Auto**
- Ein abgelaufener Boost (Thermostate ohne Tado-Cloud-Timer, z. B. über HomeKit) schreibt wie bisher das Soll von HeatPilot bzw. das Soll von vorher. Gab es vorher kein Soll – HomeKit meldet ein ruhendes Tado im Automatikbetrieb als „aus“ –, schreibt HeatPilot jetzt das Soll laut Zeitplan, statt das Thermostat auszuschalten. Auf „Auto“ schaltet das Boost-Ende nie
- **Tests:** `tests/test_boiler467.py` ergänzt, `tests/test_control34.py` angepasst

## 0.46.7
**Heizbetrieb nur als Rückmeldung**
- Bei manchen Kesseln ist „Heizbetrieb aktiviert“ (EMS-ESP `heatingactivated`) nur eine Rückmeldung und lässt sich nicht schreiben. Bei „Wenn kein Raum Wärme braucht: Pumpe läuft weiter“ (Standard) sperrt das nicht mehr: HeatPilot führt den Kessel allein über das Vorlauf-Soll und schaltet den Heizbetrieb nie; wo er sonst „Heizbetrieb aus“ setzen würde, gilt „nur Pumpe“ (Vorlauf-Soll 20 °C). Einstellungen → Kessel zeigt beim Heizbetrieb „nur Rückmeldung“ statt eines Hindernisses. Bei „Heizbetrieb ganz aus“ wird der Schalter weiter gebraucht
- Weiter gilt: Ist am Kessel „Heizen abschalten“ (`heatingoff`) an, schreibt HeatPilot nicht – erst ausschalten
- **Tests:** neu `tests/test_boiler467.py`

## 0.46.6
**Kessel-Sperre nennt ihren Grund**
- Einstellungen → Kessel zeigt bei „Zurzeit gesperrt“ den genauen Grund aus der Regler-Prüfung (z. B. „Der Regler antwortet EMS-ESP nicht, der Kessel schon – HeatPilot prüft noch (2 von 3 Abfragen, mindestens 5 min)“) statt nur „unbekannt“

## 0.46.5
**Vorheizen sanft, Fußboden-Grenze mit RTL immer, Pumpe läuft weiter**
- **Vorheizen sanft** (`controlloop.preheat_hours`): so früh, dass der niedrigste Vorlauf ab 35 °C reicht, der innerhalb von „Vorheizen höchstens“ ans Ziel kommt – statt kurz mit dem höchsten Vorlauf (morgens kurz sehr heiß, danach wieder 35 °C). Schafft es auch der höchste nicht im Deckel, beginnt es mit dem Deckel. Die Vorschau (und damit „Kessel über HeatPilot“) findet denselben niedrigen Vorlauf (`preview._preheat_flow`)
- **Begonnenes Vorheizen bleibt bis zum Ziel** (`desired(…, preheating=…)`, Zustand `preheat` der Regelschleife, `preview._Run.held`): Wird der Raum schneller warm als geplant (höherer Vorlauf durch andere Räume, Abnahme, Takt-Boost, Kessel nach eigener Kurve; in der Vorschau das 0,3-K-Band des Thermostats), sprang die Phase sonst zwischen Vorheizen und Nacht bzw. Abwesenheit hin und her – mit Schreibvorgängen am Thermostat und Heizbetrieb an/aus
- **Fußboden-Grenze mit RTL-Ventil gilt immer** (`floor_limit.applies`), nicht nur, solange der Raum Wärme anfordert – ein RTL öffnet, sobald der Rücklauf kalt ist. Mischer weiter nie. Die Anforderung steht nur noch im Grund („fordert an“, „fordert nicht an“); Regel „…, immer (RTL-Ventil)“, Hinweis in den Einstellungen
- **Plausibilität:** Heizwirkung/Auskühlen bei Heizkörpern 0,3–6 statt 0,3–3 (große Heizkörper bei kleiner Heizlast fielen sonst aus der Vorlaufberechnung)
- **35 °C ist die Untergrenze, wenn geheizt wird** (`preview._flow`): „nötiger Vorlauf unter 35 °C – Heizbetrieb aus“ nur noch, wenn alle Räume mit eigenem Vorlauf ihr Soll bloß halten. Heizt ein Raum auf oder vor (mehr als 0,3 K unter dem Soll, z. B. nach einem Boost), bleibt der Heizbetrieb an, mit mindestens 35 °C
- **Kein Bedarf: Pumpe läuft weiter** (Weg B, neu `boiler_rule.idle_flow`, `PUMP_FLOW` = 20 °C): Braucht kein Raum Wärme, bleibt der Heizbetrieb an und das Vorlauf-Soll geht auf 20 °C (mindestens der Mindestwert der Entität) – der Brenner springt nicht an, die Heizungspumpe läuft weiter. Neue Einstellung „Wenn kein Raum Wärme braucht“ (`boiler_idle`): „Pumpe läuft weiter“ (Standard) | „Heizbetrieb ganz aus“ (wie bisher, z. B. im Sommer); gespeicherte Einstellungen älterer Versionen gelten als Standard. Schreibregeln, Haltezeiten, Prüfung, Rückfall-Vorlauf und Wächter unverändert; die letzte Sperre in `Control` lässt unter 35 °C genau diesen Pumpenwert zu. Vorschau, Status, Tabelle und Zeitstrahl „Nächste 12 Stunden“: „kein Raum braucht Wärme – Pumpe läuft, Vorlauf-Soll 20 °C“ bzw. „Pumpe“, „nur Pumpe“; die Schreibzählung der Vorschau zählt dann Vorlauf statt Heizbetrieb aus
- **Regler am Bus:** Scheitert die Abfrage des Geräts `thermostat`, während der Kessel in derselben Abfrage antwortet, zählt das wie „kein Gerät“ (EMS-ESP erreichbar, der Regler antwortet nicht – so meldet EMS-ESP einen abgebauten Regler oft). Die Sicherheitsfrist bleibt (30 min nach dem letzten Lebenszeichen, 3 Abfragen über mindestens 5 min); scheitert auch der Kessel, bleibt es unbekannt
- **Live:** eigene Kachel „Pumpe“ (an/aus · Modulation, Nachlauf, falls gemeldet); in Kessel → Temperaturen ist der Pumpenlauf hellgrün hinterlegt wie die Brenner-Bänder
- **Doku:** DOCS.md – Vorheizen, Vorschau (Vorlauf-Soll, Fußboden-Grenze), Fußbodenheizung je Raum, Plausibilität, Kessel über HeatPilot (Untergrenze, kein Bedarf, Einstellung, Regler am Bus), Live
- **Tests:** neu `tests/test_v465.py`; angepasst `test_control34`, `test_floor391`, `test_preview37`, `test_room_stats45`, `test_ui_v37`, `test_ui_v391`, `test_ui_v463` (neuer Helfer `nxName`), `test_v37_review`, `test_v391_review`, `test_v41_review`, `test_boiler41`

## 0.46.4
**Abgebauter Regler blockiert nicht mehr**
- Beschreibbare Eingaben des Reglers in Home Assistant (z. B. `number.…_remotetemp`, das eine Automation bzw. der EMS-ESP-Fernfühler schreibt) zählen nicht mehr als „frische Regler-Werte“ – nur Sensoren, die der Regler selbst meldet. Vorher hielt so ein Wert einen abgebauten Regler dauerhaft „am Bus“, und HeatPilot übernahm den Kessel nicht
- Eine leere Antwort von EMS-ESP für ein Gerät (200, keine Werte) gilt als „meldet nichts“ statt „unbekannt“ – nach dem Abbau des Reglers gibt EMS-ESP genau das zurück. Die Sicherheitsfrist bleibt: frei erst 30 min nach dem letzten Lebenszeichen und nach 3 Abfragen über mindestens 5 min
- **Tests:** neu `tests/test_regulator464.py`, angepasst `tests/test_v41_review.py`

## 0.46.3
**Übersicht: „Nächste 12 Stunden“ als Zeitstrahl** (nur Oberfläche – gerechnet und geschrieben wird nichts anders, `api/preview` unverändert)
- **Zeitstrahl statt Graf** bei Übersicht → Warmwasser und → Kessel: Abschnitte mit Uhrzeit von–bis, Art und Wert – Warmwasser: Nacht, zu Hause, niemand zu Hause, Urlaub, heizt auf, Zapfung erwartet, Desinfektion mit „Soll 50 °C“ und klein „Speicher 45–50 °C“ bzw. „darf bis … °C fallen“; Kessel: Heizung aus, Vorheizen, Vorlauf, zeitweise aus mit „Vorlauf 38–42 °C“ bzw. „aus“. Wechselzeile und Legende entfallen
- **Abschnitte** aus denselben Schritten (`steps`) wie bisher: gleiche Art und Wert (±1 K) ein Abschnitt; kürzer als 30 min zählt zum Nachbarn (Block „zeitweise aus“, sonst gleiche Art, sonst der längere) – beim Kessel wird An/Aus dabei „zeitweise aus“ (klein: wie lange aus). Desinfektion: eine Stunde ab dem Termin als eigener Abschnitt
- **Zeiten:** Ursachen von „Zeiten passen nicht“ – Graf, Beschriftung und Tooltip gingen nach vollen Stunden (Stundenwert = was den größten Teil der Stunde gilt), die Wechselzeile nach den genauen 5-min-Schritten; „Jetzt“ begann am 5-min-Raster vor dem Rechenzeitpunkt; alle Uhrzeiten in der Zeitzone des Browsers. Jetzt: Abschnitt und Tooltip aus denselben Schritten, der erste Abschnitt beginnt jetzt (Rechenzeitpunkt `now` der Vorschau bzw. die Uhr, wenn die Vorschau schon etwas alt ist, höchstens 2 h weiter), Uhrzeiten aus der **Ortszeit** des Backends (Versatz der ISO-Zeiten, `hpClock`/`hpDay`, unabhängig von der Browser-Zeitzone) – auch in Tooltip, Tabelle und Achse der 24-h-Vorschau (volle Ortsstunden)
- **Marker:** „jetzt“-Strich am Anfang; Überfahren, Antippen oder Tastatur-Fokus hebt den Abschnitt hervor und zeigt im gewohnten Tooltip Art, Zeiten, Dauer, Werte und die Gründe (`dhw_why`/`flow_why`)
- **Layout:** ab 600 px Kartenbreite waagrecht, Breite nach Dauer (Mindestbreite, Text gekürzt), darunter Stundenmarken alle 3 h (ab 800 px alle 2 h); schmaler eine Zeile je Abschnitt (Zeit | Art | Wert), kein waagrechtes Scrollen. Art als ruhige Tönung aus den vorhandenen Tokens, hell und dunkel. Link „Vorschau 24 h ›“ und der Hinweis „HeatPilot setzt …“/„Nur Vorschlag“ bleiben klein darunter
- **Doku:** DOCS.md – Absatz „Nächste 12 Stunden“
- **Tests:** neu `tests/test_ui_v463.py` (Abschnitte, Zusammenfassen, Falten unter 30 min, „zeitweise aus“, Ortszeit bei Browser in UTC/New York, erster Abschnitt jetzt, nur 12 h, leere Vorschau); die Oberflächen-Tests aus `test_ui_v461` mit gleicher Absicht dorthin; `test_ui_v37`, `test_ui_v38`, `test_ui_v41` um die Zeit-Helfer ergänzt; Versionstest von `test_dhw_v462` mit `>=`

## 0.46.2
**Warmwasser: Die Komforttemperatur ist das Soll** (an Home Assistant und den Kessel wird nichts Neues geschrieben; Weg W schreibt das Warmwasser-Soll mit denselben Regeln wie bisher – nur das Ziel ist niedriger)
- **Komfort = Soll** (`dhw_target.py`): Komfort der Einstellungen (+ gelernte Reserve) ist das empfohlene Soll, auf 1 K aufgerundet, höchstens das Maximum (neu `capped()`); der Speicher pendelt zwischen Komfort − Hysterese und Komfort wie bei einer üblichen Automation – beim Standard-Komfort 50 °C und 5 K Hysterese 45–50 °C statt 50–55 °C. Grund „… – Speicher 45–50 °C“ statt „Speicher bleibt über …“
- **Nur das Minimum mit Hysterese:** Nacht, niemand zu Hause, Urlaub → Soll = Minimum + Hysterese, wie in 0.46 („Speicher darf bis … °C fallen“)
- **Große Zapfung:** Soll = höher von Komfort und Minimum + Bedarf, ohne Hysterese (der Kessel lädt während des Zapfens nach)
- **Aufheizdauer** = (Komfort-Soll − Minimum) / Ladegeschwindigkeit + 0,5 h (bisher bis Komfort + Hysterese und 1 h Puffer): Vor dem Aufstehen und vor der Ankunft wird später geheizt. Zapfungen sieht die Strategie weiter mindestens 1 h voraus (`DRAW_AHEAD_H`) – mit der kürzeren Aufheizdauer kannte sie bei schnell ladendem Speicher die Dusche um 7 Uhr sonst erst um 7 Uhr
- **Ladedauer vor der Ankunft** (Übersicht) bis Komfort statt Komfort + Hysterese
- **Reserve einmal auf 0** (kv `dhw.margin_reset_0462`): Sie stammt aus der früheren Strategie. Gleich gespeichert, auch in der Sicherung des Zapfprofils („alle lange weg“), damit sie nicht zurückkommt
- **Schatten der Ersparnis:** „zu kalt“ heißt unter Komfort − Hysterese (bisher unter Komfort) bzw. unter das Minimum – sonst zählte jede Zapfung im üblichen Band als zu kalt, und die Reserve wüchse wieder um die Hysterese an. Fürs Minimum zählt der tiefste Stand mit dem Nachladen: Fällt der Vergleichsspeicher während der Zapfung unter Soll − Hysterese, lädt er mit der gelernten Ladegeschwindigkeit für die restliche Zapfdauer nach (Zapfung eines Messschritts gleichmäßig über den Schritt, höchstens 5 min: `DRAW_SPREAD_H`) – Fälle, die der Kessel real abdeckt, zählen nicht mehr
- **Oberfläche:** Kachel „Empfehlung jetzt“ wie der Grundtext („Speicher 45–50 °C“ bzw. „Speicher darf bis … °C fallen“, „Hysterese … K angenommen“ nur ohne Kesselwert; dazu `drop` in der Empfehlung); Legende der Karte „Nächste 12 Stunden“: „Speicher darf bis hier fallen“
- **Zertifikat:** lange Hinweise in Zeilen werden unter dem Wert umbrochen statt über den Rand zu laufen
- **Doku:** DOCS.md – Warmwasser-Strategie, „zu kalt“ im Vergleichsspeicher, Kachel und Legende
- **Tests:** neu `tests/test_dhw_v462.py`; angepasst, Absicht erhalten (Komfort als Soll `target` statt `hold`, Aufheizdauer mit 0,5 h Puffer): `test_dhw`, `test_dhw_hyst46`, `test_dhw_control38`, `test_dhw_special`, `test_dhw_v28`, `test_dhw_v32b` (Wanne um das Nachladen größer), `test_preview37`, `test_ui_v461`, `test_v32_presence_review`, `test_v32_dhw_review` (eine Dusche kurz nach Nachtbeginn beginnt knapp unter Komfort − Hysterese und zählt als zu kalt)

## 0.46.1
**Übersicht: Nächste 12 Stunden bei Warmwasser und Kessel** (nur Oberfläche und Anzeige – gerechnet und geschrieben wird nichts anders)
- **Übersicht → Warmwasser:** neue Karte „Nächste 12 Stunden“ unter den Kacheln – Stufenlinie Warmwasser-Soll, gestrichelt die gehaltene Untergrenze („Speicher bleibt über …“), Nacht/Abwesenheit als Band, Abschnitte beschriftet (Nacht, niemand zu Hause/Urlaub, Aufheizen, Zapfung erwartet, Desinfektion); darunter nur die Wechsel als eine Zeile („Jetzt 55 °C · ab 22:00 45 °C (Nacht) · ab 05:30 55 °C (vor dem Aufstehen)“) und ob HeatPilot das Soll selbst setzt
- **Übersicht → Kessel:** Karte „Nächste 12 Stunden“ oben – Stufenlinie Vorlauf-Soll, „Heizbetrieb aus“ als graue Fläche mit Beschriftung, darunter die Wechsel („Jetzt 43–44 °C · ab 23:00 Heizbetrieb aus · ab 05:00 46 °C (heizt vor)“); gleicher Grund hintereinander wird eine Spanne, An/Aus im 5-min-Takt ein Abschnitt („zeitweise aus“ bzw. „Heizbetrieb meist aus“) statt einer Textwand
- **Daten:** dieselbe Antwort von `api/preview` wie die Vorschau (eine Abfrage je Laden, keine zusätzliche); Tooltip je Stunde wie dort, Link „Vorschau 24 h ›“. Ohne Vorschau steht in beiden Karten ein kurzer Satz. Die Vorschau-Unterseite bleibt unverändert
- **Vorschau (nur Anzeige, Rechenweg unverändert):** je Stunde `dhw_hold` (gehaltene Speichertemperatur der Empfehlung), je Wechsel in `steps` dazu `flow_why`, `dhw_why` und `dhw_hold`
- **Doku:** DOCS.md – Vorschau, Absatz „Nächste 12 Stunden“
- **Tests:** neu `tests/test_ui_v461.py`

## 0.46.0
**Warmwasser: Ziel mit Hysterese, Komfort solange jemand wach zu Hause ist** (an Home Assistant und den Kessel wird nichts Neues geschrieben; Weg W schreibt das Warmwasser-Soll mit denselben Regeln wie bisher – nur das Ziel ist anders)
- **Hysterese eingerechnet** (neue Datei `dhw_target.py`, die Strategie aus `DhwModel.recommend`): Jedes Ziel ist die tiefste Speichertemperatur, die gehalten werden soll („Speicher bleibt über X °C“). Weil der Kessel erst bei Soll − Einschalthysterese lädt (EMS-ESP `dhw_hyston`, Rolle `dhw_hyst_on`), ist das empfohlene Soll X + Hysterese, auf 1 K aufgerundet, höchstens das Maximum. Meldet der Kessel keine Hysterese, gelten 5 K („Hysterese 5 K angenommen“ im Grund). Die Empfehlung hat dazu `hold`, `hyst`, `hyst_assumed` und den kurzen Grund `why`
- **Zustände:** Urlaub bzw. niemand zu Hause (Ankunft weiter weg als Aufheizdauer + 1 h) → Minimum; Nacht laut Nachtplan (eingestellt bzw. gelernt), solange das Nachtende weiter weg ist als Aufheizdauer + 1 h → Minimum; sonst – jemand zu Hause und wach, kurz vor Ankunft oder Aufstehen – Komfort (+ gelernte Reserve), bei üblicher großer Zapfung Minimum + Bedarf. Der Tagesboden „keine Zapfung erwartet → Minimum + Reserve“ entfällt. Die Aufheizdauer rechnet bis Komfort + Hysterese; „Ankunft unbekannt“ und Desinfektion wie bisher
- **Überall dasselbe Ziel:** Übersicht, Vorschau 24 h, Weg W (schreibt `target`), Ersparnis-Schätzung und Reserve. Der Schatten der Ersparnis lädt wie der Kessel erst unter Soll − Hysterese (`hold`) und dann bis zum Soll (`DhwShadow.step(top=…)`); auch während das Modell noch lernt, mit derselben Hysterese. Die Ladedauer vor einer Ankunft rechnet bis Komfort + Hysterese
- **Oberfläche:** Übersicht → Warmwasser, Kachel „Empfehlung jetzt“: Soll groß, darunter „Speicher bleibt über X °C (Hysterese Y K)“ und der Grund (z. B. „Nacht“, „jemand zu Hause“, „vor dem Aufstehen aufheizen“). Ist die Hysterese am Kessel größer als 5 K, steht darunter ein kurzer Hinweis, dass eine kleinere Bereitschaftsverlust spart (nur Hinweis, `dhw.hyst_hint` im Summary – HeatPilot schreibt sie nicht)
- **Doku:** DOCS.md – Warmwasser-Strategie und Selbstkorrektur
- **Tests:** neu `tests/test_dhw_hyst46.py`; angepasst, Absicht erhalten (Ziel als `hold`, Schatten mit `top`, Zapfungen im Schatten um die Hysterese größer): `test_dhw`, `test_dhw_v32`, `test_dhw_v32b`, `test_dhw_special`, `test_disinfect363`, `test_guards`, `test_presence_v32`, `test_v32_presence_review`, `test_preview37`, `test_dhw_control38`; umgekehrt, weil sie den abgeschafften Tagesboden festhielten: `test_v32_dhw_review` (unregelmäßiger Haushalt: wach Komfort, keine Reserve nötig), `test_dhw_v28` (Reserve hebt Komfort, nicht das Minimum)

## 0.45.2
**Typische Ventilöffnung wieder entfernt**
- Ohne echten Ventilwert gilt beim Heizen wieder 0/100 % aus `hvac_action` (wie vor 0.45.1); die Ventile zeigen in der Karte „Modelle“ wieder nur ihren Lernstand. `valve_typical.py` entfällt, der gemerkte Wert in kv `rooms.valve_typical` wird nicht mehr gelesen
- Bleibt aus 0.45.1: Eingelesenes geht beim Löschen alter Integrationen nicht verloren, ein %-Ventilmodell ruht statt zu verfallen, fehlende Sensoren zählen als nicht vorhanden
- **Tests:** `tests/test_v451_independent.py` angepasst

## 0.45.1
**Alte Integration und alte Thermostate löschen, ohne dass HeatPilot etwas verliert** (an Home Assistant und den Kessel wird nichts Neues geschrieben; von Home Assistant nur gelesen, EMS-ESP nur abgefragt)
- **Eingelesenes bleibt:** „Hausdaten wiederherstellen“ ergänzt die Raumwerte aus der Stundenstatistik (`room_stats`) nur noch – fehlt die Quelle später (alter Sensor, Statistik, Gerät oder Integration gelöscht, Alias entfernt, Prüfung passt nicht mehr), fallen frühere Stunden nicht mehr weg; in gespeicherten Stunden kommen nur fehlende Heizleistung bzw. Vorlauf dazu. Das Ergebnis nennt je Raum die gespeicherten Stunden (`kept`, „… h von früher bleiben“). Die Prüfung eines alten Sensors (Alias) bleibt, wenn die Quelle nichts mehr liefert, statt auf „passt nicht“ zu fallen (`room_alias.note_checks`)
- **Typische Ventilöffnung** (neue Datei `valve_typical.py`, kv `rooms.valve_typical`): je Raum das Mittel der echten Ventilwerte über 5 % beim Heizen (eigene Messpunkte ohne Ersatzwerte, ab 144 Werten und nur mit Zwischenwerten; sonst die Stundenstatistik, ab 24 Stunden). Meldet ein Raum, der %-Werte kannte, nur noch an/aus (HomeKit, `hvac_action`), nimmt er beim Heizen diese Öffnung statt 100 % – live, im Nachholen der Historie und damit in Raummodell, Vorschau, Abgleich und Trockenlauf gleich; als Ersatzwert markiert (`valve_subst`), das %-Ventilmodell lernt ihn nicht. Räume ohne je %-Werte: wie bisher. Neu berechnet beim Aufbau, täglich und nach „Hausdaten wiederherstellen“; reichen die Daten nicht mehr, bleibt der gemerkte Wert
- **Ventilmodell bleibt beim Wechsel der Art:** `ValveModel.from_dict` verwirft das Modell nicht mehr, wenn aus „echte %“ „nur an/aus“ wird (oder umgekehrt). Ein %-Modell ohne %-Werte **ruht** (`no_pct`): nicht belastbar (Ventile führen nutzt es nicht), es vergisst nichts, lernt mit %-Werten weiter und bleibt auch beim Neulernen aus gespeicherten Daten (`valve_learn.resting`, `Store.reset_models(keep_valves)`). Nur „Ventil neu lernen“ bzw. „Anderes Thermostat“ beginnen neu; ein neues An/aus-Modell lernt dann an/aus auch aus Ersatzwerten
- **Gelöschte Sensoren** (neue Datei `sensor_gone.py`): Ein eingetragener bzw. gefundener Ventil- oder Feuchtesensor, den es weder in den Zuständen noch in der Registry gibt, zählt beim Aufbau als nicht vorhanden (Einstellungen bleiben unverändert), ebenso ein Sensor, den Home Assistant im Betrieb entfernt – kein Ersatzwert-Dauerzustand; meldet er sich doch (etwa später geladen), zählt er wieder. Ein gelöschter Temperatur-Sensor bleibt am Raum (nur Langzeitstatistik). Die gefundene Heizleistung vom alten Thermostat wird nur angeboten, solange es sie gibt
- **Abfragen:** `GET api/settings` mit `sensors_gone` (je Thermostat Feld → gelöschter Sensor), `valve_found` nur mit vorhandenen Sensoren; Ventilmodell mit `no_pct` und Zustand „ruht“; Karte „Modelle“ je Ventil mit `typical`; Seite „Entitäten“: Raum-Sensor „gibt es nicht mehr“ (kein Problem)
- **Oberfläche:** Einstellungen → Räume: beim Feld „gibt es in Home Assistant nicht mehr – kann leer bleiben“; Hinweis an der gefundenen Heizleistung ehrlich („nur solange es die alte Integration gibt; ihre Werte bleiben nach dem Löschen in HeatPilot“); Karte „Modelle“ und Raum-Dialog zeigen ruhende Ventilmodelle und die typische Öffnung
- **Doku:** DOCS.md – neuer Abschnitt „Alte Thermostate bzw. Integration entfernen“; Ventil-Ersatzwerte, Stundenstatistik, Neulernen
- **Tests:** neu `tests/test_v451_independent.py`; angepasst, Absicht erhalten: `test_room_stats45` (Alias entfernt: Zeilen bleiben), `test_valve39` (Geräteart geändert: Modell bleibt und ruht), `test_ui_v45` (Hinweistext, `sensor_gone.for_settings`), `test_ui_v363`/`test_ui_v391` (neue Namen im Prüfgerüst)

## 0.45.0
**Räume nach dem Thermostatwechsel wieder mit Heizleistung und Vorgeschichte** (an Home Assistant und den Kessel wird nichts Neues geschrieben; von Home Assistant nur gelesen, EMS-ESP nur abgefragt)
- **Heizleistung vom alten Thermostat** (neue Datei `room_heating.py`): Hat ein Raum an keinem Gerät einen Ventil-/Heizleistungssensor (z. B. HomeKit nach Tado-Cloud), sucht HeatPilot die Heizleistung in % am alten Gerät des Raums – altes Thermostat aus „Gelerntes übernehmen“/Thermostatwechsel bzw. Herkunft des alten Temperatursensors, Gerät des alten Temperatursensors, sonst genau ein Tado-Heizleistungssensor (Übersetzungsschlüssel bzw. unique_id „heating“) im gleichen Bereich bzw. mit passendem Namen. Läuft die alte Integration weiter, wird er zur Laufzeit wie ein Sensor am eigenen Gerät genutzt; die Einstellungen bleiben unverändert, ein eingetragener Sensor hat Vorrang, ein Sensor für zwei Räume gilt für keinen
- **Veralteter Ventilsensor = Ersatzwert:** Neben „meldet nichts“ gilt jetzt auch ein Sensor als Ersatzwert, der seit 6 Stunden keinen neuen Wert hat und dem das Thermostat widerspricht (heizt bei 0 %, ruht bei mehr als 0 %) – das Ventil kommt dann aus `hvac_action`, das Ventilmodell lernt es nicht
- **Gemischte Ventilquellen:** Hat ein Raum mindestens einen echten Ventilwert in %, verwässern 0/100 % aus `hvac_action` anderer Geräte das Raumventil nicht – gemittelt werden nur die echten
- **Räume aus der Langzeitstatistik nachholen** (neue Dateien `room_stats.py`, `room_stats_learn.py`, neue Tabelle `room_stats`): „Hausdaten wiederherstellen“ liest je Raum die Stundenmittel des alten Temperatursensors (Alias), der alten Heizleistung und des Vorlaufs und speichert sie nur für Stunden ohne eigene Raumwerte – die Temperatur um den geprüften Versatz berichtigt (gegen die eigenen Raumwerte, sonst über das Hausmittel; passt der Sensor nicht, bleibt der Raum leer), ein Soll gibt es nicht. Das Raummodell lernt daraus Aufheizen und Auskühlen in Stundenschritten (ohne Heizleistung nur Stunden ohne Heizbetrieb), das Ventilmodell, das Hausmittel und die Raum-Verläufe sehen diese Werte nicht. Nicht älter als Langzeitstatistik-Tage und Aufbewahrung; die Aufbewahrung löscht auch diese Tabelle, ein Thermostatwechsel nimmt sie mit
- **Fußbodenräume:** Die Plausibilitätsgrenze Heizwirkung/Auskühlen ist für Räume mit Fußbodenheizung 0,3–6 (Heizkörper weiter 0,3–3), eigener Wert `room_static_gain_floor` in `guards.py`
- **Abfragen:** `GET api/settings` mit `valve_found` (je Raum Sensor, Herkunft); Ergebnis von „Hausdaten wiederherstellen“ mit `room_stats` (je Raum Stunden, Zeitraum, Heizleistung ja/nein, Versatz, warum nicht), `room_stat_hours`, `flow_stat`
- **Oberfläche:** Einstellungen → Räume → Einzelheiten: „Ventil / Heizleistung“ zeigt die gefundene Heizleistung mit Herkunft („gefunden vom alten Thermostat …“) – Speichern trägt sie fest ein. Das Ergebnis von „Hausdaten wiederherstellen“ nennt je Raum die nachgeholten Stunden (Zeitraum im Tooltip) und warum ein Raum leer blieb
- **Doku:** DOCS.md (Räume wechseln, Hausdaten wiederherstellen, Ventil-Ersatzwerte, Aufbewahrung, Karte „Modelle“)
- **Tests:** neu `tests/test_room_stats45.py`, `tests/test_ui_v45.py`; angepasst, Absicht erhalten: `test_keep44` (Aufbewahrung auch für `room_stats`)

## 0.44.1
**Diagnose-Datei und gelernte Werte auch in der Home-Assistant-App**
- Der direkte Link öffnete sich in der App außerhalb der Anmeldung – die gespeicherte Datei enthielt nur „401: Unauthorized“. Die Seite holt die Datei jetzt selbst und bietet danach **Speichern**, **Teilen** (wo das Gerät es kann, etwa iOS) und **Kopieren** an
- **Tests:** neu `tests/test_ui_v441.py`

## 0.44.0
**Eigene Daten sind die Wahrheit, Thermostat wechseln ohne Datenverlust** (an Home Assistant und den Kessel wird nichts Neues geschrieben; von Home Assistant nur gelesen, EMS-ESP nur abgefragt)
- **Feste Raumkennung:** Jeder Raum-Eintrag bekommt ein Feld `id`, alle Geräte eines Raums teilen es (neue Datei `room_ids.py`). Vergeben beim ersten Start von 0.44 und beim Speichern; gespeicherte Einstellungen älterer Versionen bleiben gültig, es wird nur ergänzt. Im Auto-Modus ohne Raum-Einträge hängt die Kennung an Bereich bzw. Name. Der Speicherschlüssel bleibt die climate-Entität
- **Thermostatwechsel erkennen** (neue Dateien `room_identity.py`, `room_switch.py`, `web_switch.py`, `valve_since.py`): Hat ein Raum bei Start, Speichern oder Erkennung ein anderes Schlüsselgerät als zuletzt, wartet ein offener Wechsel auf die Wahl. Bis dahin misst der Raum normal weiter. Benennt Home Assistant nur die Entität um (gleiches Gerät laut Registry), zieht alles ohne Rückfrage um. Die drei Wahlen:
  - **Gleiches Thermostat, neue Anbindung:** alle Daten und Gelerntes ziehen um (wie „Gelerntes übernehmen“, in einer Transaktion), Raum- und Ventilmodell lernen daraus neu
  - **Anderes Thermostat – Ventil lernt neu:** Raumwerte (Temperaturen, Soll, Fremdwärme) ziehen um, das Raummodell bleibt; Ventilmodell, Abgleich und Trockenlauf-Nachprüfung lernen erst ab dem ersten Wert des neuen Thermostats
  - **Alles neu lernen:** nichts zieht um, die alten Werte bleiben unter „Gespeicherte Daten ohne Raum“ und lassen sich später übernehmen
- **Ventil neu lernen** je Raum: nur das Ventilmodell beginnt neu, Messwerte bleiben; was verlernt wurde, steht im Protokoll
- **Home Assistant füllt nur Lücken:** Kein Lesen aus Home Assistant (erster Start, Lückenfüllen, Historie neuer Räume, Wiederherstellen, Langzeitstatistik) löscht oder überschreibt eigene Werte – gespeicherte gewinnen, Home Assistant ergänzt fehlende Zeitpunkte und leere Werte. Brennerereignisse aus Home Assistant nur für Zeiträume, in denen HeatPilot den Brenner nicht selbst verfolgt hat. „Historie neu einlesen“ heißt jetzt **„Lücken aus Home Assistant füllen“** (Endpunkt und Ablauf gleich)
- **Daten aufbewahren** (neue Einstellung `keep_days`, Standard 720 Tage, erlaubt 365–3650, neue Datei `keep_data.py`): einmal am Tag fallen eigene Rohdaten weg, die älter sind – Messpunkte, Raum- und Personenwerte, Brennerereignisse, Ventil-Ersatzwerte, Fremdwärme-Ereignisse und Stundenwerte. Tageswerte und Gelerntes bleiben, ohne VACUUM, Protokoll in der Datenbank
- **Ursache behoben – Raum plötzlich ohne Daten:** Bei mehreren Thermostaten in einem Raum (etwa Tado-Cloud und HomeKit im selben Bereich) konnte nach dem Speichern bzw. „Vorschläge übernehmen“ ein anderes Gerät Schlüssel werden; der Raum begann leer, die Werte lagen ohne Raum. Jetzt bleibt das bisherige Schlüsselgerät vorn, und „Vorschläge übernehmen“ lässt gespeicherte Räume unverändert (füllt nur leere Sensor-Felder). Ein trotzdem geänderter Schlüssel erscheint künftig als Thermostatwechsel
- **Prüfung von 0.44:** Beim Thermostatwechsel gewinnen vor dem Wechsel die eigenen Werte des Raums gegen die HA-Historie des neuen Thermostats („Ventil lernt ab“ ist der Wechsel, die Historie neuer Räume mit offenem Wechsel erst ab dann); ein nur in einen anderen Raum umgehängtes Schlüsselgerät nimmt die Kennung seines alten Raums nicht mit; Auto-Modus: die gemerkte Kennung gilt zuerst, zwei Zonen, die nebeneinander maßen, sind kein Wechsel; Wechsel schließen und „Ventil lernt ab“ in derselben Transaktion wie der Umzug, ein unterbrochenes Neulernen setzt nach dem Neustart fort; Aufbewahrung rechnet vom neuesten Messpunkt und rückt je Tag höchstens 2 Tage vor (eine vorgehende Uhr löscht nichts auf einen Schlag); Ventil-Ersatzwerte bleiben so lange wie die übrigen Rohdaten (bisher 90 Tage); geänderte Leistungssensoren verwerfen nur das Fenster, das HA neu füllt – ältere Hausleistung bleibt gespeichert und zählt ab `power.since` nicht als Nächte; Langzeitstatistik höchstens so viele Tage wie die Aufbewahrung; „Hausdaten wiederherstellen“ holt ein altes Thermostat nach „anderes Thermostat“ nur bis zum Wechsel. Tests: `tests/test_v44_review.py`
- **Abfragen:** `GET`/`POST api/rooms/switch`, `POST api/rooms/valve_relearn`; `POST api/settings` nennt offene Wechsel (`switches`); `settings.rooms[].id`, `settings.keep_days`
- **Oberfläche:** Einstellungen → Räume: je offenem Wechsel ein Hinweis mit den drei Wahlen (Rückfrage, dann Ergebnis), Protokoll der Wechsel, je Raum unter „Einzelheiten“ „Ventil neu lernen“ (Rückfrage); nach dem Speichern öffnet ein erkannter Wechsel die Seite. Übersicht → Status: eine Zeile, solange ein Wechsel auf die Wahl wartet. Einstellungen → Erweitert: „Daten aufbewahren (Tage)“ und „Lücken aus Home Assistant füllen“. Der Kasten „Gespeicherte Daten ohne Raum“ bleibt für Altdaten
- **Doku:** DOCS.md mit „Thermostat wechseln“, Aufbewahrung und „Home Assistant füllt nur Lücken“; README kurz
- **Tests:** neu `tests/test_room_identity44.py`, `tests/test_keep44.py`, `tests/test_ui_v44.py`; angepasst, Absicht erhalten: `test_adopt421`, `test_v36_review`, `test_ui_v36` (Text „Lücken aus Home Assistant werden gefüllt“), `test_web_cache431` (Version)

## 0.43.1
**Neue Oberfläche nach dem Update sofort sichtbar**
- Die Seite wird ohne Zwischenspeicher-Freigabe ausgeliefert (`Cache-Control: no-cache`): Browser und Home-Assistant-App fragen bei jedem Öffnen nach, ob es eine neue Fassung gibt, statt nach einem Update weiter die alte Oberfläche zu zeigen. Unverändert antwortet HeatPilot mit „nicht geändert“, es wird nichts neu geladen
- **Tests:** neu `tests/test_web_cache431.py`

## 0.43.0
**Oberfläche aufgeräumt** („Roundup“ – nichts entfernt, nur umgezogen; Abfragen, gespeicherte Einstellungen und Rechenwege bleiben, wie sie sind; an Home Assistant und den Kessel wird nichts Neues geschrieben)
- **Vier Reiter:** Heizen, Übersicht, Live, Einstellungen. Der frühere Reiter „Diagnose“ ist die letzte Unterseite der Einstellungen (Selbsttest, „Bereit für die Steuerung?“, Modelle, Protokoll, Sensoren, Log, Dateien, Gefundene Entitäten)
- **Heizen ohne Systemmeldungen:** nur Aktionskacheln, Raumkacheln und eine Zeile zum Raumbetrieb („HeatPilot steuert · Nacht bis …“, „pausiert bis …“, „Beobachten“); Meldungen als kurze Einblendung. Raumzustände nach dem Schema „Wer · Soll“ (Zeitplan · 21° / HeatPilot · Nacht 18° / Boost · 21° · 0:45 …). Raum-, Pause- und Boost-Fenster kürzer, das Ventilverhalten steht unter Übersicht → Räume
- **Übersicht:** zuerst der Abschnitt **Status** (Räume, Warmwasser, Kessel, Bereitschaft, Warnungen rot, zuletzt geschrieben), danach Unterseiten Haus, Räume (5 Spalten, Detailzeile mit Ventilverhalten), Warmwasser, Kessel (Brenner, Vorlauf), Anwesenheit und Vorschau
- **Live:** Kopf mit Stand und Zeitraum, sechs Kennzahlen, je Karte ein Umschalter statt zweiter Achse; Gas je Stunde als Balken
- **Einstellungen:** Startliste mit zehn Unterseiten (Grundlagen, Räume, Entitäten, Steuerung, Anwesenheit & Urlaub, Warmwasser, Kessel, Benachrichtigungen, Erweitert, Diagnose), ab 900 px als Seitenleiste; Speicherleiste erst bei Änderungen („Speichern · Verwerfen“). Die Entitäten, auf die HeatPilot schreibt (Warmwasser-Soll, Desinfektion, Vorlauf-Soll, Heizbetrieb), stehen bei ihrer Funktion; „Entitäten“ zeigt nur gelesene Werte
- **Begriffe:** Schalter überall „Aus · Beobachten · HeatPilot steuert“ (gespeicherte Werte `aus`/`trocken`/`heatpilot` gelten weiter); „Trockenlauf“ heißt jetzt „Beobachten“, „Wunschsoll“/„Wunschzustand“ „Ziel“, „Soll Kessel/Regler“ „Vorlauf-Soll (Kessel/Regler)“, „Sonderladung“ „Desinfektion“, „Wärmebedarf“ „Energiesignatur“ bzw. „Anforderung“; Vorschau heißt „Vorschau (24 h)“ und „Vorschau gegen Ist (7 Tage)“. Modellgüte als ein Abzeichen mit drei Stufen „lernt noch · vorläufig · verlässlich“ (`qualityBadge`)
- **Kurztexte:** lange Erklärungen stehen hinter „mehr“ (höchstens zwei Sätze sichtbar), Warnkästen kürzer; Entitäts-IDs in eigener Monoschrift ohne Umbruch
- **Grafen:** Linien und Flächen auf die Zeichenfläche beschnitten, keine Doppelachse, Balken höchstens 24 px, leere Grafen lassen ihre Karte stehen; hell und dunkel über dieselben Farbtokens, 390 px ohne waagrechtes Scrollen
- **Backend-Texte:** Pfadangaben auf die neuen Unterseiten (Einstellungen → Kessel, → Grundlagen, → Warmwasser, → Anwesenheit & Urlaub, → Diagnose); Status- und Protokolltexte „Beobachten“ statt „Trockenlauf“ (alte Protokollzeilen werden weiter erkannt); Gruppen ohne „Weg W/B“, „Gas & Anforderung“. Die Statuszeile der Regelschleife nennt nur noch kommende Wechsel
- **Doku:** DOCS.md mit Abschnitt „Aufbau der Oberfläche“ und den neuen Orten, README mit Hinweis auf die vier Reiter
- **Tests:** neu `tests/test_ui_v43.py` (vier Reiter, Unterseiten, Speichern ohne Verlust, Bausteine, Grafen, Heizen ohne Systemmeldungen, Status, Raumzustände, Dialoge, Begriffe und Kurztexte, IDs genau einmal, Texte ohne Interna, Modellgüte); angepasst, Absicht erhalten: die UI-Tests ab 0.34 sowie `test_boiler41`, `test_dhw_control38`, `test_disinfect42`, `test_valve_control40`, `test_v391_review`, `test_adopt421` (Version)

## 0.42.1
**Gelerntes übernehmen, Hausdaten wiederherstellen, Modellgüte sichtbar** (an Home Assistant und den Kessel wird nichts Neues geschrieben – von Home Assistant nur gelesen: Historie, Langzeitstatistik, Liste der Statistiken, Registry; alle Schreibwege bleiben, wie sie sind; die Modelle rechnen wie bisher und lernen nur aus den Daten neu)
- **Ursache behoben – ein Raumwechsel verlor Hausdaten:** Neue Raum-Entitäten (z. B. HomeKit statt Tado-Cloud) lösten bisher ein komplettes Neueinlesen aus. Die Langzeitstatistik überschrieb dabei jede Stunde mit der Innentemperatur der *neuen* Sensoren – die erst wenige Tage Statistik haben – und setzte sie für alle älteren Stunden auf „unbekannt“; das Neueinlesen der Historie löschte die Raumwerte aller Entitäten im Recorder-Fenster und holte nur die der neuen zurück. Das Hausmodell lernte danach nur noch aus den letzten Tagen, Grafen und Zertifikat zeigten nur noch die Zeit seit dem Wechsel
- **Nie mit „unbekannt“ überschreiben:** `Store.add_hourly` führt zusammen – eine Spalte ohne neuen Wert behält den gespeicherten (Innen-, Außentemperatur, Gas, Anteile); nur der Gaswert einer Stunde mit bekannten Zählerständen gilt auch, wenn er als Sprung bzw. unplausibel verworfen wird. Gilt für die Langzeitstatistik und `aggregate_hour`; Stunden mit eigenen Messwerten bekommen aus der Statistik nur, was ihnen fehlt (`Store.fill_hourly`). Das Neueinlesen der Historie ersetzt Raumwerte je Raum erst ab dem ersten Zeitpunkt seiner HA-Historie (`backfill.room_starts`) – ältere und die alter Entitäten bleiben
- **Raumwechsel ohne Neuaufbau:** Neue bzw. geänderte Räume in den Einstellungen holen nur die Historie ihrer Geräte nach (`backfill.backfill_rooms`: Temperatur, Soll, Ventil, Feuchte; ein gespeicherter Messpunkt bleibt, keine Langzeitstatistik) und lernen dann aus den gespeicherten Daten neu (`App.update_rooms`). Geänderte Leistungssensoren und „Historie neu einlesen“ lesen wie bisher alles neu ein – jetzt zusammenführend (siehe unten „Neuaufbau“)
- **Gelerntes übernehmen** (neue Dateien `room_adopt.py`, `web_adopt.py`): gespeicherte Messwerte alter Entitäten ohne Raum mit Name, Herkunft, Tagen und Zeitraum; je Raum höchstens ein sicherer Vorschlag (gleicher Name, Tado-Zone wie der Bereich, gleicher Bereich – eindeutig in beide Richtungen und nur mit deutlich mehr Tagen); auf Rückfrage in einer Transaktion: Messwerte nur zu Zeitpunkten ohne eigenen Messpunkt des Raums, Ventil-Ersatzwerte, Fremdwärme-Ereignisse, Ventil-Protokoll, Tagesstände, Hydraulik-Änderungen und Stand der Empfehlungen; Raum- und Ventilmodell lernen daraus neu (`Engine.relearn_adopted`), Protokoll `rooms.adopted`. Nicht auf eine Integration zugeschnitten – ein neu gekoppeltes Zigbee-Thermostat genauso
- **Alter Temperatursensor (Alias, neue Datei `room_alias.py`):** Beim Übernehmen merkt sich HeatPilot den Temperatursensor der alten Entität – am alten Gerät (Registry), sonst eine °C-Statistik aus der Liste der Langzeitstatistiken (`HAClient.list_statistic_ids`, nur lesen), deren ID bzw. Name zum alten Raum passt, nur bei genau einem Treffer; auch selbst wählbar und für Räume ohne Übernahme (kv `rooms.aliases`). Die Langzeitstatistik nimmt je Raum und Stunde den aktuellen Sensor, wo er nichts hat den alten
- **Hausdaten wiederherstellen** (neue Datei `house_restore.py`): Räume ohne alten Sensor bekommen ihren eindeutigen Vorschlag, die Langzeitstatistik wird mit den alten Sensoren neu eingelesen (nur zusammenführen, nichts gelöscht), die Historie alter climate-Entitäten, die es in Home Assistant noch gibt, als Raumwerte des neuen Raums nachgeholt (nur ohne eigenen Messpunkt); danach neu lernen. Protokoll `house.restored`
- **Aus gespeicherten Daten neu lernen:** Haus-, Raum- und Ventilmodelle, Lernkurve und Fremdwärme-Ereignisse aus den gespeicherten Stunden- und Messwerten neu – ab dem ersten eigenen Messpunkt auch die Räume (`replay` mit `since`, gibt nach jedem Tag die Ereignisschleife frei); holt nichts aus Home Assistant, löscht keine Messwerte, Warmwasser- und Personenmodelle und die Tageszähler der Abtastung bleiben (`Store.reset_models`). Läuft nach dem Wiederherstellen und nach einem Raumwechsel von selbst. Eine Stunde ohne eigene Messwerte lernt das Hausmodell beim Nachlernen jetzt aus ihrem gespeicherten Stundenwert, statt sie zu überspringen
- **Modellgüte sichtbar** (neue Datei `model_card.py`, Daten für die Karte „Modelle“): Hausmodell plausibel/lernt mit Gründen, Wärmeverlust ± Unsicherheit, Vorhersagefehler, aus wie vielen Stunden und Tagen gelernt und seit wann, Stunden mit Gas und Außentemperatur, aber ohne Innentemperatur als Warnung mit „Hausdaten wiederherstellen“ (neue Datei `house_data.py`); Räume plausibel n von m, Ventile belastbar n von m, Warmwasser; letzte Wiederherstellung und Übernahme
- **Zertifikat:** nennt den Zeitraum der Rechnung, woraus das Hausmodell gelernt hat und welche Stunden fehlen – mit Grund (ohne Innentemperatur, ohne verwertbaren Gaswert, ohne Außentemperatur, ohne Stundenwert) – und ist vorläufig, solange vielen Stunden die Innentemperatur fehlt
- **Abfragen:** `GET`/`POST api/rooms/adopt`, `GET`/`POST api/rooms/aliases`, `GET api/models`, `POST api/house/restore`, `POST api/house/relearn` (beide im Hintergrund, 202; läuft schon etwas: 409), `GET api/house/job`; `summary.models`; in `api/certificate` unter `basis` `year_from`, `house_hours`, `house_days`, `house_from`, `missing`, `note`. Die Abläufe stehen in der neuen Datei `app_jobs.py`
- **Oberfläche:** **Karte „Modelle“** oben in der Übersicht (vor den Kacheln, immer – auch während des Lernens): Haus mit Zustand, Wärmeverlust ± Unsicherheit, Vorhersagefehler und woraus es gelernt hat (Stunden, Tage, seit wann, seit wann es Stundenwerte gibt), Räume und Ventile n von m mit den Namen, die noch lernen, Warmwasser, zuletzt neu gelernt bzw. übernommen; fehlt vielen Stunden die Innentemperatur, der Hinweis aus dem Backend mit Knopf „Hausdaten wiederherstellen“ (auch an der Grafik „Wärmebedarf“: so viele Stunden fehlen dort). Klick → **Diagnose „Modelle – Einzelheiten“** (`GET api/models`): Gründe, Lernschritte, Datenlage der Stundenwerte mit Zeiträumen, je Raum und Ventil Zustand und Grund. Einstellungen → Räume: Hinweis „Hausdaten wiederherstellen“, Kasten „Gespeicherte Daten ohne Raum“ über der Tabelle (Vorschläge mit Knopf, „übernehmen in …“ je alter Entität, Rückfrage, nur mit gespeicherten Einstellungen; die Erfolgsmeldung nennt den gemerkten alten Sensor und bietet „Hausdaten wiederherstellen“ an) und aufklappbar **„Alter Temperatursensor je Raum“** (`api/rooms/aliases`: gemerkter Sensor mit Herkunft, Vorschlag vorgewählt, Auswahl ohne Außenfühler und aktuellen Sensor, „merken“ ändert keine Messwerte). Einstellungen → **Erweitert**: „Hausdaten wiederherstellen“ und „Aus gespeicherten Daten neu lernen“ mit Rückfrage; die Seite fragt `api/house/job` alle 3 s ab, zeigt „Läuft: …“ (Knöpfe gesperrt) und das Ergebnis unter dem Knopf, in der Karte, unter Räume und in der Diagnose – auch den Ablauf nach dem Speichern eines Raumwechsels und ein laufendes beim Öffnen der Seite; „läuft schon“ (409) mit Grund. **Zertifikat:** unter dem Zertifikat die Grundlage (Stundenwerte von–bis, Hausmodell aus … Stunden seit …) und „Nicht berücksichtigt:“ je Grund mit Zeitraum, bei fehlender Innentemperatur mit Knopf; die Druckansicht nennt sie wie das PDF im Absatz „Grundlage“ (`basis.note`). Nichts davon schreibt an Home Assistant
- **Doku:** neuer Abschnitt „Räume wechseln (z. B. Tado-Cloud → HomeKit)“ mit Karte „Modelle“, Erweitert, Zertifikat (Grundlage), Ausreißer („Historie neu einlesen“)
- **Nach der Prüfung von 0.42.1:**
  - **Innentemperatur aus einem Teil der Räume** (neue Datei `indoor_mean.py`): Ein Mittel über weniger Räume ersetzt nie eine gespeicherte Innentemperatur – weder beim Einlesen der Langzeitstatistik (`Store.add_hourly(keep=…)`) noch in `aggregate_hour` (fehlt ein Raum, bleibt der gespeicherte Wert). Lücken füllt HeatPilot je Quelle um ihren üblichen Abstand zum gespeicherten Hausmittel berichtigt (Median über gemeinsame Stunden; Streuung, Versatz und Zusammenhang geprüft – eine unpassende Quelle bleibt weg); ohne gespeichertes Hausmittel wie bisher das einfache Mittel. Vorher konnte ein einziger alter Sensor (bzw. ein behaltener Raumsensor) die Innentemperatur aller älteren Stunden um seinen Abstand zum Hausmittel verschieben – bei Räumen mit ±1 bis 2 K lag der Wärmeverlust um die Hälfte und mehr daneben, dauerhaft. Herkunft je Stunde in der neuen Spalte `hourly.t_in_src`
  - **Alter Sensor (Alias):** `POST api/rooms/aliases` weist einen Sensor ab, den ein anderer Raum schon nutzt (aktueller oder alter Sensor); das Ergebnis der Prüfung beim Einlesen steht beim Alias (`check`, in der Oberfläche „passt“ bzw. „passt nicht – …; nicht verwendet“, mit den gefüllten Stunden). Ersetzen bzw. Entfernen nimmt nach Rückfrage die Innentemperatur der Stunden zurück, die er gefüllt hat (`Store.revert_t_in` – gefüllt wurde nur, wo nichts war); die Rückfrage zum Wiederherstellen nennt die alten Sensoren, auch die, die HeatPilot dabei selbst setzt
  - **Neuaufbau** („Historie neu einlesen“, Leistungssensoren, neuer Datenstand): Messpunkte und Personen werden zusammengeführt statt gelöscht – Werte, zu denen Home Assistant nichts hat (z. B. Vorlauf und Brenner direkt von EMS-ESP), bleiben und zählen beim Nachlernen mit; Brennerereignisse ersetzt es nur mit Brenner-Entität in Home Assistant (`Store.clear_reload`, `backfill.merge_stored`). „Historie neu einlesen“ behält Warmwasser- und Personenmodelle (`house_restore.keep_models`); die Rückfrage sagt jetzt, was neu gelernt wird
  - **Übernahme bei Überschneidung:** Hat der Raum zum selben Zeitpunkt schon einen Messpunkt, bleiben seine Werte, fehlende kommen aus der alten Zeile, und eine gemessene Ventilöffnung geht vor einer aus `hvac_action` abgeleiteten bzw. als Ersatzwert markierten – erst dann fällt die alte Zeile weg. `GET api/rooms/adopt` nennt die Überschneidung je Raum (`overlap`), Liste und Rückfrage auch
  - **Wiederherstellen** holt die Raumwerte einer noch vorhandenen alten Entität auch ohne Alias (aus dem Protokoll der Übernahmen); ein selbst gewählter Alias bekommt die alte Entität aus dem Protokoll; das Ergebnis nennt je alter Entität, was nachgeholt wurde (bzw. warum nicht), und je Alias, ob er passte
  - **Neu lernen** verwirft nur die Raum- und Ventilmodelle der aktuellen Räume; die alter Entitäten bleiben – mit ihnen Name und Vorschlag; Raumnamen merkt sich HeatPilot zusätzlich in kv `rooms.names`. Bricht ein Neustart das Neulernen ab, lernt HeatPilot beim Start fertig (kv `relearn_pending`)
  - **Mitläufer:** Eine Entität, die heute nur Mitläufer eines Raums ist, aber eigene alte Messwerte hat, steht unter „Gespeicherte Daten ohne Raum“ („Mitläufer im Raum …“) und lässt sich in ihren Raum übernehmen
  - **Karte „Modelle“ und Zertifikat:** „aus … Stunden und … Tageswerten gelernt – von … Stunden mit Gas, Außen- und Innentemperatur seit …“ statt alle Stunden mit Werten als gelernt zu zählen (gelernt wird nur in der Heizperiode, ohne Warmwasser und Fremdwärme); `basis.house_learned_hours`/`house_learned_days`
  - **Abläufe:** Jeder Ablauf hat seinen eigenen Stand, sie laufen nacheinander; ein wartender zeigt „Wartet: …“ (`App.start_job`). Vorher meldete das Ende des ersten den zweiten als fertig
  - **Laufzeit:** Die Übernahme lernt den Raum in Tagesabschnitten (`Engine.relearn_adopted_async`, der Takt lässt den Raum so lange aus) – die Ereignisschleife bleibt frei; die Zählung für `GET api/rooms/adopt` läuft in einem Thread über eine eigene, nur lesende Verbindung (`room_adopt.tally_file`)
  - Tests: `tests/test_v421_review.py` (die nachgestellten Funde: Räume ±1 bis 2 K mit unvollständigen Aliassen, Neuaufbau, falscher und unpassender Alias, Überschneidung, Wiederherstellen ohne Alias, Waisen, Mitläufer, Karte, Abläufe, Neustart, Laufzeit, Texte der Oberfläche); angepasst: `test_adopt421` (Mitläufer), `test_restore421` (Prüfung des Alias, Text der Karte), `test_ui_v421` (Texte)
- **Tests:** `tests/test_adopt421.py` (verwaiste Schlüssel, Vorschläge, Übernahme in einer Transaktion, Neulernen von Raum und Ventil, Schutz beim Neueinlesen, Abfragen), `tests/test_restore421.py` (Regressionstest Raumwechsel mit 60 Tagen Stundenwerten und neuen Sensoren ohne Statistik, Raumwechsel ohne Neuaufbau, Wiederherstellen aus Aliassen, Neulernen ohne Home Assistant, Zusammenführen, Alias-Erkennung, Karte „Modelle“, Zertifikat, Abfragen, Ablauf in `main.App`); `tests/test_ui_v421.py` (Einbau der Karte, der Diagnose, der Räume- und Erweitert-Teile und der Zertifikat-Grundlage; Knöpfe erst nach Rückfrage, nichts an Home Assistant; Texte in Node mit Antworten des echten Backends: Haus nach dem Schaden, gesund, frisch; Wiederherstellen, Neulernen, Übernehmen, Aliasse); angepasst an den neuen Kopf des Changelogs: `test_disinfect42`, `test_ui_v42`; an die Karte „Modelle“ über den Kacheln: `test_ui_v37`

## 0.42.0
**Desinfektion auslösen, Mindest-Brennerleistung vorschlagen** (abgesprochen; neu geschrieben wird nur `switch.turn_on`/`turn_off` auf die eine Entität des Schalters „Desinfizieren“, und nur mit Desinfektionstermin, Warmwasser-Soll „HeatPilot setzt“, ohne Regler am Bus und ohne Pause des Warmwasser-Solls – alle anderen Schreibwege und Sperren bleiben, wie sie sind; EMS-ESP bleibt nur lesend; die Mindestleistung wird nur vorgeschlagen, nie gespeichert)
- **Desinfektion auslösen:** Ohne Regler hat der Kessel für die Legionellenschaltung keinen Timer, nur den Schalter `wwdisinfecting`. Zum eingestellten Termin (Ortszeit, auch in der Woche der Zeitumstellung) schaltet HeatPilot ihn ein – höchstens einmal je Termin, auch nach einem Neustart (Zustand in der Datenbank); nach 60 s Prüfung (Schalter an bzw. EMS-ESP meldet Desinfektion oder Sonderladung, unbekannt: bis 5 min weiter); Erfolg, sobald der Speicher die Desinfektionstemperatur − 3 K erreicht, sonst nach Ladedauer laut Modell + 60 min Fehlschlag mit Meldung und Problem-Sensor (der nächste Erfolg meldet „wieder in Ordnung“); danach den Schalter einmal ausschalten und prüfen, wenn er noch an steht – nach einem Erfolg erst nach 15 min Nachlauf. Verpasst (Add-on aus, gesperrt): innerhalb von 12 h nachgeholt, sonst Meldung „Desinfektion … verpasst“ und der nächste Termin; ein eben eingetragener Termin, der schon vorbei ist, wird nicht ausgelöst. Im Trockenlauf des Warmwasser-Solls nur Protokoll „würde Desinfektion starten“; mit Regler am Bus macht er die Desinfektion (wie bisher). Neue Dateien `disinfect_rule.py` (Regeln), `disinfect_control.py` (Ablauf, 30-s-Takt `main.disinfect_step`), `disinfect_status.py` (Anzeige), `disinfect_entity.py` (Schalter)
- **Schalter der Desinfektion:** Rolle „Desinfektion (WWK Desinfizieren)“ (`dhw_disinfecting`), Einstellung `disinfect_entity` (leer = erkannt), neue Zeile **„Desinfektion auslösen (Schalter)“** unter Einstellungen → Entitäten → Warmwasser über HeatPilot. Strenge Prüfung: `switch`, Name bzw. Anzeigename nach der Desinfektion, nie Einmalladung, Zirkulation, Heizbetrieb oder ein anderer Kesselschalter – solche lassen sich nicht speichern; `Control.set_disinfect` weist alles andere hart ab und prüft vor jedem Aufruf Termin, Schalterstellung, Regler am Bus und Pause
- **Weg W und Weg B lassen den Kessel in Ruhe,** solange der Ablauf läuft (vom Einschalten bis zum Ausschalten, auch bevor der Kessel die Desinfektion meldet): kein Speicher-Soll, kein Vorlauf-Soll. Löst HeatPilot den Termin aus, zählt er im Warmwasser-Modell ohne Bestätigung durch einen Regler
- **Mindest-Brennerleistung:** Meldet der Kessel keine kleinste Brennerleistung und ist keine eingetragen, schlägt HeatPilot unter Einstellungen → Haus & Kessel die Untergrenze des einstellbaren Bereichs der maximalen Brennerleistung vor (`burnmaxpower`; Bereich aus der Kesselsteuerung von EMS-ESP – `controls()` liest dafür auch `burnmaxpower`/`burnminpower`, nur GET – bzw. aus den Grenzen der Entität), Knopf **„übernehmen“** füllt nur das Feld, gespeichert wird mit „Speichern“. Ohne Wert ist die Abnahme-Regel von Weg B aus – einheitlicher Text „Abnahme-Regel aus: Mindestleistung unbekannt – …“ (mit Vorschlag) als Einschränkung in „Bereit für die Steuerung?“ und als Grund im Ziel. Neue Datei `boiler_power.py`
- **Bereit für die Steuerung?:** Der Block „Warmwasser über HeatPilot“ zeigt, wer die Desinfektion auslöst („Desinfektion: löst HeatPilot aus (So 17:30)“, „macht der Regler“, „Trockenlauf“, „aus“), mit der letzten Desinfektion und ihrem Ergebnis; Einschränkung, wenn HeatPilot sie ohne Regler nicht auslösen kann, die letzte nicht lief oder einen Termin niemand auslöst
- **Oberfläche:** Einstellungen → Warmwasser mit der Zeile **Auslösen** (wer, Schalter mit „ändern unter Entitäten“, läuft bzw. wartet bzw. gesperrt, letzte Desinfektion mit Ergebnis) und dem Hinweis je Stand; Kachel in der Übersicht mit „HeatPilot löst sie aus“ bzw. „Der Regler macht sie“; Entitäten mit Auswahl nur passender Schalter; Haus & Kessel mit Vorschlag der kleinsten Leistung und „übernehmen“; Zeile im Block „Warmwasser über HeatPilot“; Protokoll im Heizen-Reiter mit den Zeilen der Desinfektion (eingeschaltet, läuft, gelungen, nicht gelaufen, verpasst, ausgeschaltet)
- **Abfragen:** `disinfect.trigger` in `api/settings` und `summary.dhw.disinfect_plan`, `disinfect` in `api/dhw` (mit Protokoll), `boiler_power` in `api/settings`, in `api/entities` je `switch` `disinfect`
- **Nach der Prüfung von 0.42 abgesichert** (die Regeln oben bleiben; ein- und ausgeschaltet wird weiter nur unter denselben Bedingungen):
  - **Ausschalten nach dem Ablauf** wird nicht mehr in einem einzigen 30-s-Schritt entschieden: Sperrt etwas nur kurz (EMS-ESP antwortet gerade nicht, Regler-Abfrage gescheitert, Pause des Warmwasser-Solls), ist der Schalter kurz „nicht verfügbar“ oder scheitert der Aufruf, versucht HeatPilot es weiter (nach einem Fehler frühestens nach 60 s) – erst nach 30 min kommt die Meldung „Schalter nicht ausgeschaltet (Grund)“. Vorher blieb der Schalter in diesen Fällen an, teils ohne Meldung, und Warmwasser-Soll und Vorlauf-Soll ruhten, bis der Kessel ihn selbst zurücksetzte. Die Anzeige sagt „Ausschalten wartet – Grund“
  - **„Gelungen“ nur mit Bestätigung des Kessels** (Schalter an bzw. EMS-ESP meldet die Desinfektion): Ein abgelehnter Schalter ist immer ein Fehlschlag mit Meldung, auch wenn der Speicher schon heiß ist. Lag der Speicher beim Einschalten schon über der Erfolgsschwelle, zählt erst die volle Desinfektionstemperatur oder dass der Kessel den Schalter selbst zurücksetzt; der Nachlauf dauert dann bis zur Frist des Ablaufs, statt das Programm des Kessels nach 15 min abzuschalten
  - **Höchstens eine Desinfektion je 24 h:** Wird der Termin während oder kurz nach einem Ablauf verlegt (z. B. „Vorschlag übernehmen“), löst HeatPilot den neuen Termin nicht noch am selben Tag ein zweites Mal aus (Protokoll „übersprungen“) – außer der Ablauf schlug fehl, dann ist es ein neuer Versuch
  - **Regler eben abgebaut:** „Macht der Regler“ gilt nur, solange er frisch gemeldet wird. Gilt er nur noch die 30 min nach dem letzten Sehen als vorhanden, wartet der Termin und wird nachgeholt (bzw. als verpasst gemeldet), statt still zu entfallen
  - **Zeitüberlauf beim Einschalten:** Der Ausgang ist unklar – der Ablauf beginnt trotzdem, die Prüfung nach 60 s entscheidet (Schalter an: beobachten und danach ausschalten; aus: „nicht gestartet (Zeitüberlauf) – Schalter aus“). Fehlertexte sind nie mehr leer
  - **Uhr ging beim Scharfschalten vor** (erster Start, Termin geändert): Termine zählen ab der richtigen Zeit, statt bis zur falschen still zu entfallen
  - **Gescheiterter Termin** (nicht gelaufen, verpasst) zählt im Warmwasser-Modell nicht mehr als gelieferte Wärme, solange das Modell noch mit ihr rechnen würde; die Einstellungen sagen warum
- **Doku:** Abschnitt „Desinfektion“ (Auslösen, Ablauf, Anzeige), Mindestleistung bei „Kessel über HeatPilot“, „Bereit für die Steuerung?“, Entitäten; Planungspapier (Desinfektion gebaut, Regler kann nach Weg B und 0.42 entfallen), README Phase 4 erfüllt
- **Tests:** `tests/test_disinfect42.py` (Auslösen nur unter allen Bedingungen, Trockenlauf, Regler am Bus, einmal je Termin auch nach Neustart, Prüfung nach 60 s, Erfolg, Zeitüberschreitung, Ausschalten, verpasst/nachholen, Woche der Zeitumstellung, Schreibweg, Weg W/B in Ruhe, Mindestleistung), `tests/test_ui_v42.py` (Oberfläche mit Antworten des echten Backends), `tests/test_v42_review.py` (die Funde der Prüfung: Ausschalten bei kurzer Sperre bzw. unbekanntem Schalter, Erfolg nur mit Bestätigung, heißer Speicher, Termin verlegt, Regler eben abgebaut, Zeitüberlauf, Uhr, Modell nach Fehlschlag); angepasst an die neuen Texte bzw. die neue Rolle: `test_disinfect363`, `test_ui_v363`, `test_ui_v38`, `test_ui_v391`, `test_entity_map391`, `test_ui_v41`, `test_boiler41`, `test_notify38`

## 0.41.0
**Weg B: Kessel über HeatPilot – Vorlauf-Soll live, Heizbetrieb, Abnahme, Takt-Boost, Wächter** (abgesprochen; eigener Schalter, Standard aus – aus schreibt HeatPilot genau wie 0.40. Geschrieben wird nur über Home Assistant: `number.set_value` auf die eine Entität des Vorlauf-Solls und `switch.turn_on`/`turn_off` auf die eine Entität des Heizbetriebs; solange ein Regler am Bus ist, wird nicht geschrieben; die Antipendelzeit wird nie verändert; EMS-ESP bleibt nur lesend; Raumsteuerung, Ventile führen und Warmwasser-Soll schreiben wie bisher)
- **Schalter „Kessel über HeatPilot“** (`boiler_control`: Aus, Trockenlauf, HeatPilot setzt; Standard aus), getrennt von Raumsteuerung und Warmwasser. **Trockenlauf** rechnet live alle 30 s und protokolliert „würde schreiben“ (Vorlauf-Soll, Heizbetrieb) mit Grund – geht immer, auch mit Regler am Bus. **HeatPilot setzt** schreibt – aber nur ohne Regler am Bus: Antwortet EMS-ESP auf das Gerät `thermostat` oder gibt es frische Regler-Werte in Home Assistant, ist das Schreiben gesperrt („Regler am Bus – er überschreibt alle 60 s. Erst Trockenlauf prüfen, dann Regler abbauen“); ohne EMS-ESP bzw. ohne frische Antwort ist es unbekannt und ebenfalls gesperrt. Ebenso gesperrt, solange „Heizen abschalten“ an ist
- **Zwei Entitäten** (Einstellungen → Entitäten, neue Gruppe „Kessel über HeatPilot“; `flow_set_entity`, `heating_switch_entity`, leer = erkannt): Vorlauf-Soll als `number` mit °C (EMS-ESP `selflowtemp`), Heizbetrieb als `switch` (EMS-ESP `heatingactivated`, neue Rolle „Heizbetrieb aktiviert“). Strenge Prüfung (neue Datei `boiler_entity.py`): kein Heizkreis, keine andere Rolle, nie die Heiztemperatur, nie „Heizen abschalten“, kein Warmwasser-Schalter – solche Entitäten lassen sich nicht speichern. Die Prüfungen, die auch für das Warmwasser-Soll gelten, stehen jetzt gemeinsam in `entity_guard.py`
- **Schreibweg** (`Control.set_flow`/`set_heating`): nur diese zwei Entitäten, Vorlauf in ganzen Grad von 35 °C bis zum höchsten Vorlauf, nie über der Fußboden-Grenze mit den Messwerten von jetzt, innerhalb der Grenzen der Entität; alles andere hart abgewiesen. Protokoll-Aktionen `flow_set`, `heating_on`, `heating_off`
- **Regeln** (reine Funktionen in `boiler_rule.py`, Ablauf in `boiler_control.py`, Anzeige in `boiler_status.py`, Ziel jetzt in `boiler_flow.py`): Vorlauf-Soll aus der Rechnung der Vorschau (anspruchsvollster Raum, Vorheizen, Aufheizzuschlag), Untergrenze 35 °C – braucht kein Raum so viel, ist der Heizbetrieb aus; nur bei Änderung ab 1 K, höchstens ein Vorlauf-Schreiben je 60 s; Heizbetrieb mit 5 min Haltezeit; während einer Warmwasser-Ladung bzw. Sonderladung bleibt das Vorlauf-Soll unberührt
- **Mindest-Vorlauf aus der Abnahme:** kleinste Kesselleistung (kleinste Brennerleistung × Nennleistung aus EMS-ESP bzw. den Einstellungen) gegen die Abgabe der Räume mit offenem Ventil laut Raummodell, in kW umgerechnet mit dem Hausmodell; liegt der nötige Wert höher, gilt er; reicht auch der höchste Vorlauf nicht, gilt nichts (lange Pausen über die Sperre des Kessels)
- **Takt-Boost:** taktet der Kessel stark (mindestens 3 Starts in der letzten Stunde, Läufe im Mittel unter 10 min) und wartet ein Raum unter Soll mit offenem Ventil, steigt der Vorlauf in 2-K-Schritten (der erste sofort, dann je 10 min) bis +10 K; zurück in 2-K-Schritten, sobald kein Raum mehr wartet oder das Takten aufhört
- **Fußboden-Grenze hart** vor jedem Schreiben, auch beim Boost und Vorheizen; liegt sie unter 35 °C, ist der Heizbetrieb aus
- **Prüfung nach 60 s** (Entität in Home Assistant bzw. EMS-ESP direkt, frisch; unklar → bis 5 min weiter prüfen), Fehlschlag mit Protokoll, Hinweis, Meldung und Problem-Sensor; 3 Fehlschläge in Folge oder 2 fremde Änderungen in 1 h → Pause bis „wieder einschalten“ (`POST api/boiler/resume`). Ist das Schreiben nach dem ersten Schreiben 15 min gesperrt, kommt eine Meldung
- **Zurückschalten** auf aus bzw. Trockenlauf: einmal der Rückfall-Vorlauf (`boiler_fallback_flow`, 35–75 °C, Standard 45 °C, höchstens die strengste Fußboden-Grenze) und Heizbetrieb an – noch über die alte Schreibstelle; Hinweis, den Regler wieder anzuschließen bzw. den Kessel selbst zu stellen. Mit Regler am Bus nichts
- **Wächter in Home Assistant:** neuer Sensor `sensor.heatpilot_heartbeat` (Zeitstempel, jede Minute). Die Automation („seit 60 min unverändert → Vorlauf-Soll auf den Rückfallwert, Heizbetrieb an, Meldung“) legt der Nutzer in der Oberfläche von Home Assistant an – HeatPilot liefert die Anleitung mit den Werten (`watchdog.guide`, kein YAML) und erkennt sie alle 10 min an der Automationsliste (nur lesen, `automation/config`); „Wächter nicht erkannt“ ist in „Bereit für die Steuerung?“ eine Einschränkung
- **Bereit für die Steuerung?:** neuer Block „Kessel über HeatPilot“ (`readiness.boiler_control`): Entitäten gefunden und tauglich, schreibbar laut EMS-ESP, Regler am Bus (sperrt), „Heizen abschalten“, Wächter, Mindestleistung, letzte Prüfung, Pause, fremder Schreiber, Rückfall-Vorlauf. Der Kessel-Block sagt bei allen nötigen Steuerungen jetzt „HeatPilot kann den Kessel übernehmen“
- **Vorschau:** bei „HeatPilot setzt“ ohne Pause und Sperre heißen Vorlauf- und Heizbetrieb-Schreibvorgänge „schreibt“ (`flow_writes`, `boiler_mode`), die Zählung beginnt beim Wert des Schritts; der Vergleich (Plan gegen Ist) läuft weiter
- **Abfragen:** `GET api/boiler`, `POST api/boiler/resume`, `boiler` in `api/heat`, `boiler_control` in `api/summary` und `api/settings` (Schalter, Vorschläge, Status mit Anleitung Wächter, Bereitschaft), in `api/entities` je `number` `flow` und je `switch` `heating`; Protokoll im Heizen-Reiter mit Kessel-Zeilen (`kind` „boiler“)
- **Benachrichtigungen:** scheitert `notify.send_message` auf eine Entität (nicht am Titel, kein Zeitüberlauf) und gibt es den Dienst `notify.mobile_app_<name>`, schickt HeatPilot die Meldung einmal über ihn; Dienste der Handy-App stehen in der Auswahl oben, „empfohlen“; ein Fehler bei der Handy-App nennt die üblichen Ursachen (Mitteilungen der App erlauben, Push-ID zurücksetzen, Protokoll nach „mobile_app“ durchsuchen)
- **Oberfläche:** neue Karte **Einstellungen → Kessel über HeatPilot** (nach „Haus & Kessel“): was geschrieben wird, Schalter Aus / Trockenlauf / HeatPilot setzt mit Hinweis je Stellung (auch, was beim Zurückschalten geschrieben wird), die zwei Entitäten mit Wert und Grenzen („ändern unter Entitäten“), Feld **Rückfall-Vorlauf**, Warnhinweise (Regler am Bus, Ausfall, Rückfallwert) und Statusbox (was der Kessel zeigt, Ziel mit Bedarf, Abnahme, Takt-Boost und Fußboden-Grenze, Entscheidung, zuletzt geschrieben und geprüft, fremde Änderungen, Regler am Bus, „wieder einschalten“ bei einer Pause); darin der Wächter mit Heartbeat und Knopf **„Anleitung Wächter“** (Schritte in der Oberfläche von Home Assistant, Werte zum Abtippen). Beim Speichern auf „HeatPilot setzt“ fragt HeatPilot einmal nach Trockenlauf und Wächter. Statuszeile in Heizen und Übersicht („Kessel: HeatPilot · Vorlauf … · Boost …“, Trockenlauf, gesperrt, pausiert – mit „wieder einschalten“), Kessel-Zeilen im Protokoll (Vorlauf-Soll gesetzt, Heizbetrieb an/aus, würde schreiben, nicht übernommen, fremde Änderung, pausiert, wieder eingeschaltet, zurückgeschaltet), Block „Kessel über HeatPilot“ in „Bereit für die Steuerung?“, Vorschau mit „Vorschau – Kessel über HeatPilot schreibt“ und gefüllten Ringen; Entitäten mit Auswahl nur passender Entitäten für Vorlauf-Soll und Heizbetrieb; Benachrichtigungen mit „empfohlen“ bei den Diensten der Handy-App. Der Text im Block „Kessel über EMS-ESP“ nennt die neuen Schreibwege
- **Nach der Prüfung von 0.41 abgesichert** (die Regeln oben bleiben):
  - **Regler am Bus:** EMS-ESP merkt sich je Gerät, wie die Abfrage ausging (Werte, ausdrücklich „kein Gerät“, Fehler bzw. Zeitüberlauf). Eine gescheiterte Abfrage von `/api/thermostat` heißt „unbekannt“ und sperrt – vorher galt sie als „kein Regler“, und HeatPilot hätte trotz Regler geschrieben. Als abgebaut gilt der Regler erst nach 3 ausdrücklichen „kein Gerät thermostat“ in Folge über mindestens 5 min und 30 min, nachdem er zuletzt gemeldet wurde (EMS-ESP erkennt nach einem Neustart oft erst den Kessel). Neue Datei `regulator.py`; der Stand überlebt Neustarts
  - **Kein Pendeln:** Vorlauf anheben sofort, senken erst, wenn das Ziel 10 min niedriger bleibt (auf den höchsten Wert dieser Zeit); Heizbetrieb aus erst nach 15 min ohne Bedarf; Takt-Boost zurück sofort nur, wenn der Raum warm ist (höchstens 0,1 K unter Soll), sonst 10 min nach dem letzten Wunsch. Schwankt ein Raum um eine Schwelle, wird nur noch wenige Male je Stunde geschrieben – auch im Trockenlauf-Protokoll
  - **Schutz über der Grenze:** Steht das Vorlauf-Soll am Kessel über der Grenze (Fußboden-Grenze, die z. B. mit einem RTL-Raum neu greift, höchster Vorlauf, Höchstwert der Entität – auch wenn nur eine der beiden Quellen es zeigt), schreibt HeatPilot sofort die Grenze bzw. das Ziel, ohne 60-s-Abstand und ohne auf eine offene Prüfung zu warten; ohne Bedarf bzw. bei einer Fußboden-Grenze unter 35 °C geht der Heizbetrieb sofort aus. Nur eine Warmwasser-Ladung hält das auf
  - **Heizbetrieb an** nur, wenn das Vorlauf-Soll am Kessel bekannt ist und höchstens bei der Grenze liegt (oder im selben Schritt darauf geschrieben wird) – auch `Control` prüft das vor `switch.turn_on`
  - **Kein Ziel rechenbar** (z. B. Außentemperatur fehlt): nach 15 min Rückfall-Vorlauf und Heizbetrieb an, mit Hinweis und Meldung; danach normal weiter
  - **Grenzen der Entität:** das Ziel wird auf Minimum/Maximum der Entität des Vorlauf-Solls begrenzt (auch der Rückfall-Vorlauf); weist `Control` doch ab, steht das als Hinweis da und wird nach 15 min gemeldet
  - **Vorlauf-Soll und Warmwasser-Soll** dürfen nicht dieselbe Entität sein (auch nicht gegen die erkannte): nicht speicherbar, Hindernis in „Bereit für die Steuerung?“, beide Schreibwege in `Control` gesperrt
  - **Eingriff des Wächters:** Steht der Kessel nach mindestens 55 min ohne HeatPilot auf genau dem Rückfall-Vorlauf mit Heizbetrieb an, meldet HeatPilot den Eingriff, statt zu pausieren; Änderungen eines Schritts zählen als eine fremde Änderung
  - **Anleitung Wächter:** neuer Schritt „Bedingung: Attribut kessel von sensor.heatpilot_heartbeat ist heatpilot“ (der Wächter lässt einen selbst gestellten Kessel in Ruhe; fehlt sie, sagt es „Bereit für die Steuerung?“); liegt der Rückfall-Vorlauf unter 35 °C, schlägt sie keinen Wert und keinen Wächter vor
  - **Benachrichtigungen:** kein Rückfall auf `notify.mobile_app_…`, wenn die Verbindung zu Home Assistant beim Senden abbrach (die Meldung kann angekommen sein) oder der Dienst selbst als Ziel gewählt ist – keine doppelten Meldungen
  - Neue Datei `boiler_watch.py` (fremde Schreiber, Wächter-Eingriff, Pause, Sperre, Abweisungen); DOCS mit Hinweis, im ersten Betrieb ohne Regler zu beobachten, ob das Vorlauf-Soll stehen bleibt, und die Heiztemperatur des Kessels höchstens auf die strengste Fußboden-Grenze zu stellen
- **Lesbarkeit:** der Raum-Eintrag der Einstellungen in eigener Datei (`room_entry.py`), die Sonderladung-Erkennung von Weg W als Funktion für beide Wege
- **Doku:** Abschnitt „Kessel über HeatPilot (Weg B)“ mit Wächter-Anleitung und Ablauf zum Regler-Abbau, „Bereit für die Steuerung?“, Vorschau, Fußboden-Grenze, Benachrichtigungen, Sensoren; Planungspapier (Weg B gebaut, Desinfektion folgt 0.42), README Phase 6
- **Tests:** `tests/test_boiler41.py` (Regeln, Ablauf mit und ohne Regler, Prüfung, Pause, fremder Schreiber, Zurückschalten, Neustart, Schreibweg, Wächter, Heartbeat, Rückfall der Benachrichtigung, Bereitschaft, Abfragen), `tests/test_ui_v41.py` (Oberfläche mit Antworten des echten Backends), `tests/test_v41_review.py` (die Funde der Prüfung: Regler bei gescheiterter Abfrage, Pendeln, Schutz über der Grenze, Heizbetrieb an, Wächter-Eingriff, Meldungen, dieselbe Entität, Grenzen der Entität, kein Ziel rechenbar, Anleitung); angepasst an die neue Karte bzw. den neuen Text: `test_ui_v361`, `test_ui_v391`

## 0.40.0
**Thermostate als Stellglied, Stufe 2: Ventile führen** (abgesprochen; eigener Schalter, Standard aus – aus schreibt HeatPilot genau wie 0.39, nur Trockenlauf. Geschrieben wird nur über den bestehenden Weg der Raumsteuerung: `climate.set_temperature` auf die Thermostate von Räumen mit „macht mit“ bei „HeatPilot steuert“; Warmwasser-Soll (Weg W), Sperre des EMS-ESP-Heizkreises und Vorlauf unverändert, EMS-ESP bleibt nur lesend)
- **Schalter „Ventile führen (früh drosseln, gemeinsam anfordern)“** unter Einstellungen → Steuerung (`valve_control`, bool, Standard aus) mit Erklärung; der Hinweis darunter folgt dem Hauptschalter („wirkt erst mit „HeatPilot steuert““). Wirkt nur für Räume mit „macht mit“, plausiblem Raummodell, belastbarem Ventilmodell (nicht beim Nachlernen, keine gemischte Gruppe) und einem Schritt des Thermostats bis 0,5 K; nie für den Heizkreis von EMS-ESP
- **Höchstens ein Schritt vom Wunschsoll** (Schrittweite des Thermostats, Tado 0,5 K; auf den Schritt gerundet, 5–25 °C – `Control.apply` rundet dafür in der Schrittweite des Geräts statt immer auf 0,5 K). Die Steuerung rechnet das Wunschsoll wie bisher, die neue Datei `valve_control.py` legt den Schritt darauf, mit den Regeln aus `valve_dry` (nicht kopiert):
  - **früh drosseln** (−1 Schritt): wie im Trockenlauf (Soll laut Raum- und Ventilmodell in unter 20 min erreicht, Ventil dann noch über 30 % offen, Überschwingen vorhergesagt), dazu nur in den Phasen Komfort und Vorheizen (nie Nacht, Abwesenheit, Urlaub), nur ab Soll − 0,3 K und nur mit der Vorhersage beider Modelle. Zurück am Soll, spätestens nach 60 min, und sofort – auch in der Haltezeit –, wenn der Raum unter Soll − 0,3 K fällt
  - **gemeinsam anfordern** (+1 Schritt): Räume, die laut Raummodell in 60 min ohnehin heizen würden, wenn nur ein Raum anfordert und der Kessel taktet (nur mit Außentemperatur); zurück, wenn der Auslöser endet, spätestens nach 60 min. Keine Kette und kein Pendeln: Auslösen darf kein Raum, den HeatPilot gerade drosselt oder in den letzten 60 min angehoben hat (sein Ventil schließt gleich bzw. steht seinetwegen offen); angehoben wird kein Raum, der nach dem Drosseln gesperrt ist oder in den letzten 60 min schon angehoben war
- **Schreibregeln:** nur bei Änderung, 5 min Haltezeit je Raum nach jedem Schreibvorgang (außer dem sofortigen Zurück); Phasenwechsel gehen vor (neues Wunschsoll sofort, die Führung beginnt neu); Hand vor Automatik (App, Ventil, Heizen-Reiter, Boost, aus – auch „Alle aus“ und die Fenster-offen-Erkennung eines Thermostats: der Schritt ist vergessen, „aus“ bleibt aus, bis zum nächsten Phasenwechsel fasst HeatPilot den Raum nicht an); Eigenes zählt nie als Hand (Home Assistant meldet das Geschriebene bis zu zwei Takte später, ein Ventil einer Gruppe nahm es nicht an, die Einstellungen wurden während des Schreibens gespeichert – spätestens nach der Wartezeit steht wieder das Wunschsoll); Pause: kein neuer Schritt, das Zurück aufs Wunschsoll geht aber auch in der Pause hinaus (wer Wärme braucht, bekommt sie), und der Knopf „Pause“ nimmt laufende Schritte vorher einmal zurück; vor „Beobachten“ oder „macht mit“ aus nimmt HeatPilot einen laufenden Schritt noch unter den alten Einstellungen einmal zurück (nur wenn er noch am Thermostat steht); Schalter aus oder Modell nicht mehr belastbar: sofort zurück aufs Wunschsoll. Fehler wie die übrige Raumsteuerung (erneut nach 15 min, Meldung ab drei in Folge); erst ein erfolgreicher Schreibvorgang macht den Schritt gültig
- **Protokoll:** Schreibprotokoll mit „Ventil: früh drosseln (…)“, „Ventil: gemeinsam anfordern (…)“, „Ventil: zurück (…)“; dazu im Ventil-Protokoll als geschriebener Eintrag (neue Spalte `written` in `valve_dry_log`, alte Einträge zählen als Trockenlauf). Eine Stunde danach wird wie im Trockenlauf nachgetragen, was wirklich geschah – jetzt mit dem Eingriff (vorhergesagt und nachgeprüft wird das Überschwingen mit dem Eingriff). Zustand der Führung überlebt Neustarts (`valve_control.state`)
- **Trockenlauf:** Räume, die HeatPilot gerade führt, rechnet er nicht mehr mit; als anfordernde Räume zählen sie weiter
- **Oberfläche:** „Bereit für die Steuerung?“ mit neuem Block „Ventile führen“ (je Raum bereit oder lernt mit Grund, Schalter, laufende Eingriffe, Regeln; ändert die Stufe nicht); Heizen → Raum-Dialog „Ventil geführt: 20,5 statt 21 °C – früh drosseln, zurück ≈ …“ während eines Schritts; Übersicht → Vorschau: bei aktivem Schalter „Ventile – HeatPilot schreibt“ mit „geschrieben“ bzw. „würde schreiben“ je Beispiel, „davon … geschrieben“, Überschwingen mit und ohne Eingriff, Schreibvorgänge je Raum und Tag „(davon geschrieben)“, laufende Eingriffe; ohne Schalter wie 0.39
- **Abfragen:** `api/heat` je Raum `control.valve` (laufender Schritt) und `control.valve_guided`, `readiness.valves`; `api/preview` → `valves` mit `live`, `written`, `interventions_written`; Export „ventile → fuehren“
- **Raumsteuerung allgemein:** Sollwerte gelten mit Toleranz ab 0,1 K als verschieden – bei Thermostaten mit 0,1-K-Schritt kippte der Vergleich an Gleitkommaresten (eine Hand um genau einen Schritt wurde übersehen, unter 16,5 °C ein Schritt nie geschrieben). Meldet Home Assistant bis zu zwei Takte nach einem Schreibvorgang noch den Wert von vorher, zählt das nicht als Hand – der Heizen-Reiter zeigt dann nicht mehr kurz „manuell“; ohne „Ventile führen“ schreibt HeatPilot dabei genau wie in 0.39
- **Texte:** Hat die Nachprüfung des vorhergesagten Überschwingens schon genug Werte, liegt aber daneben, sagt der Satz das („bisher im Mittel 0,25 K daneben, höchstens 0,2 K“) statt „4 von 3 Nachmessungen“
- **Doku:** Abschnitt „Ventile führen“, „Bereit für die Steuerung?“, Trockenlauf und Steuerung ergänzt; Planungspapier (Stufe 2 gebaut), README Phase 5
- **Tests:** `tests/test_valve_control40.py` (alle Schreibregeln, künstliches Haus über einen Tag mit geschlossenem Regelkreis), `tests/test_ui_v40.py`, `tests/test_v40_review.py` (Funde der Prüfung: Hand „aus“ und „Alle aus“ während eines Schritts, eigener Schritt bei Teilfehler, Neuaufbau und verzögerter Meldung, Pause, Kette und Pendeln beim gemeinsamen Anfordern, 0,1-K-Schritt, „Beobachten“ bzw. „macht mit“ aus mitten im Schritt)

## 0.39.1
**Fußbodenheizung je Raum: Anschluss und höchster Vorlauf** (gewünscht; es wird nichts Neues geschrieben – kein zusätzlicher Aufruf an Kessel oder Thermostate, Raumsteuerung, Warmwasser-Soll und die Sperre des EMS-ESP-Heizkreises schreiben bzw. sperren wie bisher, EMS-ESP bleibt nur lesend)
- **Anschluss je Raum** (Einstellungen → Räume, Spalte „Fußboden“, ersetzt das Häkchen): kein Fußboden, **mit Mischer** (er regelt selbst – keine Grenze aus diesem Raum), **mit RTL-Ventil** (am Anfang fließt der volle Vorlauf hinein: die Grenze gilt, solange der Raum Wärme anfordert – ein Thermostat mehr als 0,1 K unter seinem Soll, Ventil über 5 % oder `hvac_action` „heating“ bzw. „preheating“ (heizt vor), bei Gruppen genügt eines; ohne Messwert – Thermostat nicht verfügbar – gilt sie auch) oder **direkt am Kessel** (die Grenze gilt immer, auch ohne Raummodell und Messwert). Dazu das Feld **höchster Vorlauf (°C)**, 25–70 °C in halben Grad, leer = 45 °C. Gespeichert am Raum-Eintrag (`floor_type`, `floor_max_flow`) über die bestehenden Einstellungen; `floor_heating_rooms` enthält weiter alle Räume mit Fußbodenheizung (Raummodelle, Abgleich, Zeitplan und Vorschau unverändert). Mehrere Fußboden-Räume: die niedrigste Grenze, die gerade gilt; verschiedene Angaben in einem Raum: die strengere
- **Neue Datei `floor_limit.py`** (reine Funktionen, schreibt nichts): Fußboden-Räume aus den Einstellungen, Anforderung je Gerät aus Home Assistant, wirksame Grenze mit Grund („Fußboden Bad (RTL-Ventil, fordert an): höchstens 50 °C“)
- **Vorschau (Trockenlauf):** jedes Vorlauf-Soll höchstens die Grenze, die gerade gilt – direkt am Kessel in jeder Stunde, mit RTL-Ventil jetzt nach den Messwerten genau wie „Bereit für die Steuerung?“, danach in den Stunden, in denen der Raum laut Vorschau Wärme braucht (ohne Raummodell bleibt die Anforderung von jetzt, solange das Soll wie jetzt ist; ist ein Thermostat nicht verfügbar, gilt die Grenze in jeder Stunde), auch beim Vorheizen und beim Aufheizen. Die Stunde sagt „… – begrenzt durch …“ (neu je Stunde: `flow_cap`, `flow_limited`), „Womit gerechnet wurde“ nennt die Fußboden-Räume mit ihrer Regel (`floor`). Liegt die Grenze unter 35 °C, gilt sie, sobald ein Raum Wärme braucht (statt „Heizbetrieb aus“)
- **Bereit für die Steuerung?:** Hinweis mit der Grenze jetzt und – für Räume mit dem früheren Häkchen, aber ohne Anschluss – „Anschluss wählen“ (`floor` in der Antwort). Ändert die Stufe nicht
- **Ventile im Trockenlauf:** geprüft – beide Regeln verschieben nur Raum-Sollwerte, nie den Vorlauf; kein Vorschlag kann die Grenze überschreiten
- **Alte Einstellungen:** Räume nur in `floor_heating_rooms` laden ohne Fehler, gelten bis zur Wahl wie direkt am Kessel mit 45 °C und zeigen „Anschluss wählen“; unlesbare Angaben in der Datei zählen als unbekannter Anschluss bzw. Standard-Grenze. Das Gelernte bleibt, solange die Fußbodenheizung bleibt
- **Doku:** Abschnitt „Fußbodenheizung je Raum“ (ersetzt „Fußbodenheizung ohne Stellventil“), Vorschau und „Bereit für die Steuerung?“ ergänzt; Planungspapier: in Weg B harte Grenze vor jedem Schreiben (`floor_limit.flow_cap`), auch für Takt-Boost und Vorheizen

**Einstellungsseite „Entitäten“: alle Entitäten geordnet an einer Stelle** (gewünscht; nur Anzeige und Auswahl – gespeichert wird über die bestehenden Einstellungen, es wird nichts Neues geschrieben, EMS-ESP bleibt nur lesend)
- **Umschalter „Allgemein | Entitäten“** oben in den Einstellungen, am Reiter die Zahl der nötigen, die fehlen, und der nicht verfügbaren. Die Seite **Entitäten** zeigt in aufklappbaren Gruppen mit Zähler („13 von 38 gefunden · 1 nicht verfügbar“) Kessel (EMS-ESP), Regler (EMS-ESP), Warmwasser über HeatPilot, Außen & Wetter, Gas & Bedarf, Strom, Räume, Personen & Urlaub und Benachrichtigungen – je Zeile Name und Zweck (ein Satz), nötig/optional, was gilt (Entität, Zustand mit Einheit, Bereich) und den Status: automatisch gefunden, gewählt, über EMS-ESP (Wert direkt von EMS-ESP), Ersatz (eine andere Rolle genügt), fehlt, nicht verfügbar, nicht gefunden
- **Auswahl mit Suche** je Rolle: passende Entitäten zuerst (Vorschlag der Erkennung, dann nach Bereich und Name; passend = Domäne und Einheit bzw. Geräteklasse der Rolle, beim Warmwasser-Soll nur, was dafür taugt), mit Suchbegriff darunter auch unpassende, markiert; Pfeiltasten und Enter. Was im Feld steht, ist nur die Suche: übernommen wird ein Treffer oder eine Entität aus Home Assistant, genau so eingetragen, eine unbekannte nur als `domain.name` mit Enter; Escape und Verlassen des Felds ohne Wahl lassen den Wert, wie er ist – Speichern liest nur die Wahl. **„Automatik“** zurück zur Erkennung, bei Außenfühlern und Leistungssensoren mehrere mit ×. Filter **„nur fehlende und nicht verfügbare“**; was die Erkennung bei Kessel und Regler nicht fand, steht eingeklappt darunter. Räume zeigen je Raum Thermostat und Sensoren mit Status und springen zur Räume-Tabelle (sie bleibt unter „Allgemein“)
- **Was „nötig“ ist, im Code geprüft:** Vorlauf (Ist); Brenner an oder Brennerleistung (eines genügt); Warmwasser lädt oder Speichertemperatur (eines genügt – Ladungen erkennt HeatPilot auch am Temperaturanstieg); eine Außentemperatur (Außenfühler, sonst der am Kessel, sonst das Wetter); je Raum das Thermostat; die Warmwasser-Soll-Entität nur bei „HeatPilot setzt“. Der Rücklauf ist optional (nur Vorlauf-Auswertung und Live). Liefert EMS-ESP den Wert direkt, fehlt er nicht – außer beim Außenfühler am Kessel: Den Wert direkt von EMS-ESP zeigt die Seite nur an („nur Anzeige“), als Außentemperatur dient nur eine Entität
- **Darin aufgegangen:** die Karte „Zuordnungen (Experten)“, die Karten „Messwerte“, „Personen“ und „Benachrichtigungen“ sowie die Felder Gaszähler, Wetter, Außenfühler, Heizungsanforderung, Urlaubs-Schalter, Warmwasser-Soll-Entität und Leistungssensoren – in den Karten unter „Allgemein“ steht nur noch, was gilt, mit „ändern unter Entitäten“. Keine zweite Speicherstelle: Kessel- und Regler-Rollen weiter als `overrides`, alles andere in den bisherigen Feldern, Speichern wie bisher über `api/settings`. Ist die Seite nicht lesbar, schickt die Oberfläche diese Werte nicht – das Gespeicherte bleibt
- **Alte Einstellungen** laden ohne Fehler: frühere Zuordnungen `gas=…`/`weather=…` wandern beim Laden in Gaszähler bzw. Wetter (sie hatten Vorrang), Zuordnungen ohne bekannte Rolle stehen beim Kessel zum Entfernen; unlesbare Zuordnungen (keine Liste, ohne „=“) werden übersprungen, `floor_heating_rooms` als Text gilt als ein Raum
- **Neue Datei `entity_map.py`** (Rollen, Gruppen, Zweck, Filter, was gilt – nur lesen) und **`GET api/entity_map`**; Personen nur mit Name und Zustand, keine Koordinaten. Hinweise in Diagnose, Live, Kachel „Vorhersage“ und „Bereit für die Steuerung?“ nennen die neue Stelle („Einstellungen → Entitäten“, „→ Außen & Wetter“, „→ Personen & Urlaub“, „Verbindung → Testen“)
- **Doku:** Abschnitt „Entitäten“ (ersetzt „Zuordnungen (Experten)“), Einrichten, Nachtzeiten, Weg W, Benachrichtigungen, Urlaub, README
- **Tests:** `tests/test_floor391.py`, `tests/test_entity_map391.py`, `tests/test_ui_v391.py`, `tests/test_v391_review.py` (Funde der Prüfung); angepasst an die neue Stelle der Felder: `test_ui_v36`, `test_ui_v361`, `test_ui_v363`, `test_ui_v38`, `test_v363_review`

## 0.39.0
**Thermostate als Stellglied, Stufe 1: Ventilverhalten lernen und zeigen, Trockenlauf** (abgesprochen; es wird nichts Neues geschrieben – kein zusätzlicher Aufruf an Thermostate oder Kessel. Raumsteuerung und Warmwasser-Soll schreiben wie bisher, Raum- und Hausmodelle bleiben unverändert. Stufe 2, das Steuern über fein verschobene Sollwerte, kommt mit eigenem Schalter in 0.40)
- **Ventilmodell je Raum** (neue Datei `valve_model.py`, gelernt aus den eigenen Messwerten – Raumtemperatur, Soll, Ventil in %; bei Gruppen das Mittel der Ventile, gezählt wird der Raum): **Kennlinie im Beharren** – Ventil (Median) je Regelabweichung Soll − Raum in 0,1-K-Klassen von −1 bis +2 K, nur ohne Soll-Wechsel in den letzten 30 min, bei Heizbetrieb an, ohne Fenster offen und Fremdwärme; monoton geglättet, mit Vergessen (Halbwertszeit 30 Tage). Daraus Öffnungsbeginn (über 5 %), halb offen, ganz offen (ab 90 %) und Totband. **Sprungantwort** auf Soll-Sprünge ab 0,5 K: Totzeit (bis 5 Prozentpunkte Bewegung) und Zeit bis 63 % der neuen Stellung, Median der letzten Sprünge, getrennt für auf und zu; ist die Messpause länger als die halbe 63-%-Zeit, steht „grob – Messpause … min“ dabei. **PI-Modell mit Sättigung** (Anti-Windup, Totzeit, Stellmotor, Nullpunkt des Integrators), Kp/Ki mit kleinsten Quadraten auf 30-min-Abschnitten ohne Sättigung und ohne Soll-Sprung; das Messrauschen der Raumtemperatur wird aus je drei Messpunkten geschätzt und herausgerechnet (sonst wäre Kp bei 0,1 K Rauschen nur ein Viertel), überdeckt es fast alles, heißt Kp „unsicher“. **P-Regler oder mit Integrator:** Vorhersage entlang der Kennlinie (P-Regler – die Kennlinie gehört zum Gerät) oder mit Integrator (die Kennlinie hängt von der Last ab und wird nur gezeigt, der Satz nennt dann Kp, Nachstellzeit und Ruhepunkt) – beide werden mitgerechnet, es gilt die, die über 30 min besser trifft. Den Integrator schätzt die Vorhersage aus der Stellung (zu: abgebaut, ganz offen: kleinster passender Wert). Neue Dateien `valve_predict.py` (Vorhersage) und `valve_text.py` (der Satz je Raum). **Gütemaß:** mittlerer absoluter Fehler der vorhergesagten Ventilstellung einen Messschritt und 30 min voraus über die letzten 14 Tage – vorhergesagt mit dem Modell von vorher, erst danach gelernt – und zum Vergleich der Fehler von „Ventil bleibt, wie es ist“
- **Nur an/aus:** Thermostate ohne Ventil- bzw. Heizleistungssensor (Ventil aus `hvac_action` nur 0 oder 100 %) – und Sensoren, die nur 0 und 100 % melden – bekommen statt der Kennlinie die Schaltpunkte (ein ab …, aus ab …, Hysterese) und die Zeit bis zum Schalten nach einem Soll-Sprung. Für „meldet nur 0 und 100 %“ zählen nur Messpunkte bei Heizbetrieb mit Ventil im Spiel (ein Sommer mit geschlossenem Ventil macht ein stetiges Thermostat nicht zu „an/aus“), die Zählung vergisst; wechselt die Art, beginnen Sprünge, Schaltpunkte und Gütemaß neu
- **Belastbar** ab 8 Soll-Sprüngen (mindestens 4 je Richtung, Reaktionszeiten ohne große Streuung), 48 h Beharrung und höchstens 20 Prozentpunkten Fehler über 30 min – und höchstens dem 0,7-Fachen von „Ventil bleibt, wie es ist“; beim P-Regler wandert „halb offen“ in 14 Tagen höchstens 0,3 K, mit Integrator muss Kp sicher sein. Sonst „lernt“ mit Grund. Keine Gerätewerte von Herstellern im Modell, nur Daten
- **Gruppen:** der Satz sagt „2 Ventile, Mittel: …“ (an/aus: ein mit dem ersten, aus mit dem letzten); gemischte Gruppen (Ventile mit und ohne Sensor) sind gekennzeichnet und nicht belastbar. Der Heizkreis von EMS-ESP bekommt kein Ventilmodell
- **Ersatzwerte:** Meldet ein vorhandener Ventilsensor nichts (Cloud-Ausfall), bleibt der Messpunkt wie bisher (`hvac_action` als 0/100 %, Raummodelle unverändert), neue Tabelle `valve_subst` merkt ihn – das Ventilmodell lernt diesen Ersatzwert nicht
- **Schrittweite je Gerät** aus Home Assistant (`target_temp_step` der Thermostate, bei Gruppen der gröbste der Schreibziele, mit Raumregler dessen); meldet ein Gerät keine, gilt 0,5 K („angenommen“)
- **Lernen aus der Historie und laufend** (neue Datei `valve_learn.py`, Anbindung in `engine_learn`): Ein neues Modell lernt im Takt aus den gespeicherten Messwerten der letzten 60 Tage nach – in Abschnitten von höchstens einem Tag und höchstens 1 s je Takt, danach je abgeschlossenem Raumschritt (30 min); jeder Messpunkt genau einmal. Fenster offen heißt: die Raumtemperatur fällt in 15 min um mindestens 0,5 K (15 min davor bis 45 min danach nicht gelernt). Die Beharrung zählt jeden Messpunkt mit seiner Messpause (bis 20 min). Gespeichert als `model.valve.<Raum>` mit eigenem Modellstand – beim Update von 0.38 lernen die Ventilmodelle aus den vorhandenen Messwerten, alles andere bleibt, wie es ist, und es wird nichts neu aus Home Assistant geholt; „Lernstand neu berechnen“ verwirft auch die Ventilmodelle
- **Trockenlauf der Ventile** (neue Datei `valve_dry.py`, nur Protokoll): **früh drosseln** – nähert sich ein Raum seinem Soll wirklich (gemessen deutlich steigend, über dem Messrauschen, und seit einem Soll-Anstieg noch nicht erreicht oder noch mindestens 0,2 K bzw. einen halben Schritt darunter), erreicht er es laut Raum- und Ventilmodell (gemeinsam Minute für Minute, Ventil mit Totzeit und Stellmotor) in weniger als 20 min, wäre das Ventil dann noch über 30 % offen und sagen die Modelle mindestens 0,2 K Überschwingen voraus, würde HeatPilot das Soll jetzt um einen Schritt senken und beim Erreichen zurücksetzen (spätestens nach 60 min); danach erst wieder nach einem neuen Soll oder 0,5 K Auskühlen – ein Thermostat mit Integrator, das das Soll hält, löst so nicht dauernd aus, ein P-Regler, der vor dem Soll schließt, gar nicht. **Gemeinsam anfordern** – fordert nur ein Raum Wärme an und taktet der Kessel (mindestens 3 Brennerstarts in der letzten Stunde, Läufe im Mittel unter 10 min), würde HeatPilot Räume, die in den nächsten 60 min ohnehin heizen würden (Ventilvorhersage entlang des Abkühlens; ein geschlossenes Ventil über dem Soll öffnet dabei nicht), um einen Schritt anheben (zurück, sobald der anfordernde Raum fertig ist, spätestens nach 60 min). Ohne plausibles Raummodell zählt der gemessene Verlauf, ohne Ventilvorhersage die Stellung von jetzt bzw. die Öffnungsschwelle, mindestens das Soll. Regeln wie abgesprochen und mitgezählt: nur bei Änderung, volle Auflösung des Thermostats, 5 min Haltezeit je Raum; ändern Zeitplan oder Hand das Soll, endet der Eingriff ohne Zurückschreiben. Der Heizkreis von EMS-ESP ist nie dabei
- **Protokoll und Auswertung:** neue Tabelle `valve_dry_log` (90 Tage, „Lernstand neu berechnen“ lässt sie stehen); eine Stunde danach wird nachgetragen, was wirklich geschah (Überschwingen über das Soll, Brennerstarts – aus den Brennerereignissen oder dem Startzähler). Auswertung über 7 Tage: wie oft je Regel, Schreibvorgänge, je Raum und Tag, Beispiele, laufende Eingriffe; die geschätzte Wirkung (weniger Überschwingen in K aus Raum- und Ventilmodell, grob ein Brennerstart je mit angefordertem Raum) nur mit plausiblem Raummodell und belastbarem Ventilmodell, sonst nur gezählt. Die Schätzung des Überschwingens erst, wenn für den Raum das vorhergesagte Überschwingen ohne Eingriff dreimal nachgemessen im Mittel höchstens 0,2 K daneben lag – bis dahin zeigt das Beispiel die Vorhersage, die nachgeprüft wird. Ein Ventil, das nur an/aus kennt, gewinnt durch frühes Drosseln kaum etwas – die Schätzung sagt das so
- **Abfragen:** `api/heat` und `api/summary` je Raum `valve_model` (Kennlinie, Punkte, Sprungantwort, PI, Schaltpunkte, Güte, Schrittweite, Zustand und ein Satz wie „öffnet ab 0,2 K unter Soll, halb offen bei 0,6 K, ganz bei 1,2 K · reagiert auf +0,5 K in ≈ 8 min, schließt in ≈ 12 min · Schritt 0,5 K · belastbar“), `api/preview` den Trockenlauf der Ventile (`valves`). Export („ventile“: Modelle und Protokoll) und Diagnosepaket
- **Oberfläche:** Heizen → Raum antippen – neuer Abschnitt „Ventilverhalten“: die Kennlinie als kleiner Graf (Ventil in % über K unter Soll, eine Achse, „Soll“ als Bezugslinie, „halb offen“ markiert, gestrichelt solange das Modell lernt; nur an/aus: die Schaltpunkte als Schleife), Hinweis je 0,1 K mit Maus oder Finger (auch über dem Dialog), der Satz und „Einzelheiten“ mit Gruppe, Sprungantwort, Beharrung, Vorhersagefehler neben „Ventil bleibt“, Reglermodell (P-Regler oder mit Integrator, Nachstellzeit, Messrauschen) bzw. Schaltpunkten, Schrittweite und der Kennlinie als Tabelle; ohne Daten nur der Satz. Mit Integrator ist der Graf als lastabhängig gekennzeichnet. Übersicht → Räume: Tabelle „Ventilverhalten“ mit einer Zeile je Raum, der Name öffnet den Dialog. Übersicht → Vorschau: Abschnitt „Ventile (Trockenlauf)“ mit Hinweis, Satz, Kennzahlen (je Regel geschätzt und danach gemessen, Schreibvorgänge), Eingriffen je Tag als Balken mit Legende, laufenden Eingriffen und aufklappbar Beispielen, je Raum und Tag und den Regeln. Ältere Antworten ohne die neuen Felder: die Teile bleiben weg. Die Oberfläche schreibt dafür nichts
- Doku: Abschnitt „Ventilverhalten“, Planungspapier (Stufe 1 gebaut), README
- **Warmwasser über HeatPilot: keine Zählsperre mehr** (Wunsch): Ändert sich die Empfehlung um 1 K, wird nach der Haltezeit von 5 min geschrieben – egal wie oft am Tag. Die Pause nach 24 Schreibvorgängen in 24 h aus 0.38 ist entfernt; sonst bliebe der Speicher z. B. auf 60 °C stehen, nur weil viel los war. Pausiert wird weiter nach 3 Fehlschlägen in Folge oder 2 fremden Änderungen in 1 h
- **Vorschau: Vorlauf mindestens 35 °C** (Wunsch): Braucht kein Raum mindestens 35 °C, steht dort „Heizbetrieb aus“ statt eines Vorlaufs von 25–34 °C – darunter lohnt Heizen nicht. Räume ohne eigenes Vorlauf-Soll (ohne Modell, Fußboden) unter dem Soll halten den Heizbetrieb mit 35 °C an

## 0.38.0
**Weg W: HeatPilot setzt das Warmwasser-Soll, Benachrichtigungen und Problem-Sensor** (abgesprochen; Standard aus – ohne den neuen Schalter ändert sich nichts. Der einzige neue Schreibweg geht über Home Assistant auf die eine Entität des Speicher-Solls; EMS-ESP bleibt nur lesend, die Schreibregeln für die Thermostate und die Sperre gegen den Heizkreis von EMS-ESP bleiben, wie sie sind)
- **Einstellungen → Warmwasser, Schalter „Warmwasser-Soll“** (`dhw_control`): **Aus** (Standard, nur Empfehlung und Vorschau), **Trockenlauf** (rechnet im Takt und protokolliert „würde schreiben X °C (Grund)“, schreibt nichts) oder **HeatPilot setzt**. Unabhängig vom Schalter der Raumsteuerung. Dazu die **Entität** des Speicher-Solls (`dhw_set_entity`, nur `number.*` in Kleinbuchstaben; leer = Vorschlag aus der Erkennung, Rolle „Warmwasser-Soll“ – ältere EMS-ESP melden sie als `wwseltemp`, das wird jetzt auch erkannt). Heizkreis-Entitäten (`…_hc1_…`), andere Rollen und andere bekannte Kesselwerte (Vorlauf-Soll, Heiztemperatur …) lassen sich nicht speichern
- **Schreibweg:** `number.set_value` über Home Assistant, nur auf diese eine Entität, nur ganze Grad zwischen Minimum und Maximum der Warmwasser-Einstellungen, nur innerhalb der Grenzen, die Home Assistant für die Entität meldet, und nur, wenn die Entität taugt (neue Datei `dhw_entity.py`): verfügbar, Einheit °C (ohne Einheit nicht), kein Heizkreis, keine andere erkannte Rolle, kein anderer bekannter Kesselwert. Alles andere – andere `number`-Entitäten, andere Dienste, andere Werte – weist `Control` hart ab; bei „Aus“ und „Trockenlauf“ gibt es den Schreibweg gar nicht. Kein REST an EMS-ESP
- **Regeln** (reine Funktionen `wish`/`decide` in `dhw_rule.py`, Ablauf in `dhw_control.py`, Anzeige in `dhw_status.py`): Wunsch = Warmwasser-Empfehlung auf 1 K gerundet (halbe Grad aufwärts), Minimum…Maximum; geschrieben nur bei Änderung ab 1 K zum Kessel-Soll – beim gerundeten Wunsch und bei der ungerundeten Empfehlung (52,4 ↔ 52,6 °C schreibt nicht abwechselnd 52 und 53); 5 min Haltezeit nach jedem Schreiben (kein Raster); während einer Sonderladung bzw. Desinfektion nicht; **höchstens 24 Schreibvorgänge in 24 h**, beim 25. pausiert Weg W mit Meldung (schwankende Empfehlung)
- **Kessel-Soll und Prüfung nach 60 s:** Kessel-Soll ist der Zustand der beschriebenen Entität; EMS-ESP direkt nur mit frischen Werten (höchstens 90 s alt – antwortet EMS-ESP nicht mehr, zählt sein letzter Wert nicht). Widersprechen sich beide, ist es „unklar“: nicht schreiben, nichts als fremd zählen. Geprüft wird im nächsten 30-s-Schritt bzw. Takt (±0,5 K), ohne den Messtakt aufzuhalten; ist das Kessel-Soll gerade unbekannt oder unklar (EMS-ESP startet neu), bis 5 min nach dem Schreiben weiter. Nicht übernommen: Protokoll, Hinweis, Meldung, nächster Versuch frühestens nach der Haltezeit; nach **3 Fehlschlägen in Folge pausiert** Weg W bis „wieder einschalten“. Der erste Erfolg danach meldet „wieder in Ordnung“ – auch, wenn der Kessel den Wert erst später zeigt, sogar während der Pause; zeigt er inzwischen schon den Wunsch, gehen Hinweis, Meldung und Problem-Sensor aus (die Fehlschläge zählen beim nächsten Versuch weiter). Ein Fehler beim Schreiben selbst zählt genauso
- **Nicht bereit heißt: nichts schreiben.** Fehlt die Entität, ist sie nicht verfügbar, taugt sie nicht oder lässt EMS-ESP das Warmwasser-Soll nicht schreiben (`wwseltemp`), merkt HeatPilot nichts vor – dieselben Hindernisse wie in „Bereit für die Steuerung?“, sichtbar als Entscheidung, ohne als Fehlschlag zu zählen; vor dem Schreiben wird noch einmal geprüft
- **Fremder Schreiber:** Ändert sich das Kessel-Soll ohne HeatPilot (z. B. die alte Automation), Hinweis „anderer Schreiber aktiv – HA-Automation abschalten“ und Meldung; nach **2 fremden Änderungen in 1 h pausiert** Weg W. Ein verspätet übernommener eigener Wert zählt nicht als fremd
- **„Wieder einschalten“** wirkt nur bei einer Pause – ohne Pause ändert sich nichts (`POST api/dhw/resume` antwortet dann 409), ein wiederholter Aufruf kann die Pause nach 3 Fehlschlägen also nicht aushebeln
- **Zurück auf Aus/Trockenlauf:** nichts wird zurückgeschrieben, der Kessel behält den Wert; Hinweis, die Automation ggf. wieder einzuschalten. Fällt HeatPilot aus, bleibt das letzte Soll stehen – deshalb nie unter dem Minimum
- **Protokoll:** Warmwasser-Zeilen im Schreibprotokoll (`control_log`) – geschrieben (`set_value`), würde schreiben (`dry_run`), nicht übernommen (`check_failed`), fremde Änderung (`foreign`), pausiert (`paused`), wieder eingeschaltet (`resumed`); im Heizen-Reiter als „Warmwasser-Soll“
- **Benachrichtigungen** (neue Datei `notify.py`, Einstellung `notify_targets`): notify-Entitäten (ab Home Assistant 2024.6) über `notify.send_message`, Dienste wie `notify.mobile_app_…` direkt – auch bei älteren Versionen ohne notify-Entitäten. Nur an die eingestellten Ziele (in `Control` hart begrenzt; Ziele wie in Home Assistant in Kleinbuchstaben – anders geschriebene lassen sich nicht speichern). Je Ereignis eine Meldung und einmal „wieder in Ordnung“, höchstens eine Meldung je Art in 6 h; Titel „HeatPilot“, Text kurz und konkret. Auswahl aus Entitäten und Diensten (`get_services` neu im Home-Assistant-Client)
- **Problem-Sensor `binary_sensor.heatpilot_problem`:** an, solange ein Problem offen ist (Warmwasser-Soll nicht übernommen, Weg W pausiert, fremder Schreiber, Thermostat-Schreibfehler), Gründe im Attribut `reasons`. Das Add-on darf dafür neben `sensor.heatpilot_*` jetzt auch `binary_sensor.heatpilot_*` anlegen – sonst nichts
- **Raumsteuerung:** Thermostat-Schreibfehler ab drei in Folge gehen über dieselbe Stelle (Meldung, Problem-Sensor), der erste Erfolg danach meldet „wieder in Ordnung“. An den Schreibregeln ändert sich nichts
- **Bereit für die Steuerung?:** neuer Block „Warmwasser über HeatPilot“ – Entität (number mit °C, Grenzen, tauglich; ein Name ohne Warmwasser-Hinweis ist eine Einschränkung „prüfen“), schreibbar laut EMS-ESP (`wwseltemp`), Schalterstand, letzte Prüfung, Pause (seit wann), Kessel-Soll unklar, fremder Schreiber zuletzt gesehen; ein Minimum unter 50 °C ist ohne Desinfektionstermin eine Einschränkung (Legionellen – so tiefe Werte stehen dann wirklich am Kessel), mit Termin ein Hinweis; Hinweis „HA-Automation für das Speicher-Soll abschalten“, solange in den letzten 24 h fremde Änderungen kamen. Ändert die Stufe der Raumsteuerung nicht. Im Kessel-Block heißt es jetzt „am Kessel schreibt HeatPilot nur das Warmwasser-Soll“
- **Vorschau:** Warmwasser-Soll auf ganze Grad wie Weg W; Startwert und Schreibzählung nach derselben Regel (auch die Schwelle für die ungerundete Empfehlung; bei Trockenlauf bzw. „HeatPilot setzt“ ab dem Wert von Weg W mit laufender Haltezeit), bei „HeatPilot setzt“ heißen die Warmwasser-Schreibvorgänge „schreibt“ (`dhw_writes`). Vorlauf und Heizbetrieb bleiben Trockenlauf
- **Oberfläche:** Einstellungen → Warmwasser oben der Schalter „Warmwasser-Soll“ (Aus / Trockenlauf / HeatPilot setzt) mit Hinweis je Stellung, das Feld für die Entität (leer = erkannt; die Auswahl bietet nur passende `number`-Entitäten mit °C an, den Vorschlag und Namen mit Warmwasser-Hinweis zuerst; darunter Wert und Grenzen in Home Assistant), der Warnhinweis (HA-Automation abschalten, Ausfall, Zurückschalten) und eine Statusbox (Kessel-Soll, Empfehlung, letztes Schreiben und Prüfen, Hinweise, Pause mit „wieder einschalten“); beim Speichern mit „HeatPilot setzt“ fragt die Oberfläche einmal nach, ob die Automation abgeschaltet ist. Neue Karte **„Benachrichtigungen“**: Ziele als Liste mit Häkchen (notify-Entitäten und -Dienste; gewählte, die fehlen, zum Abwählen), „Testnachricht senden“ nur mit gespeicherten Häkchen, letzte Sendung und offene Probleme. Heizen und Übersicht: Statuszeile Warmwasser unter dem Status (bei „Aus“ nur, solange ein Hinweis gilt), bei Pause mit „wieder einschalten“; das Protokoll im Heizen-Reiter zeigt die Warmwasser-Zeilen. Uhrzeiten von Weg W stehen überall in der Zeitzone des Browsers (das Add-on schickt Zeitpunkte, die Statuszeile als Vorlage, einen fremden Schreiber als Abstand). Vorschau: bei „HeatPilot setzt“ heißen die Warmwasser-Schreibvorgänge „schreibt“ – gefüllter Ring, eigener Teil im Satz, im Tooltip und in der Tabelle; Vorlauf und Heizbetrieb bleiben „würde schreiben“. „Bereit für die Steuerung?“ zeigt den Block „Warmwasser über HeatPilot“
- **Abfragen:** `GET api/dhw` (Status, Bereitschaft), `POST api/dhw/resume` („wieder einschalten“, nur bei Pause), `GET api/notify` (Ziele zur Auswahl), `POST api/notify/test` (Testnachricht nur an die gespeicherten Ziele); `api/heat`, `api/summary` und `api/settings` enthalten den Status von Weg W, `api/entities` je `number`-Entität, ob sie als Warmwasser-Soll taugt. Diagnose: Selbsttest-Zeile und Status im Diagnosepaket
- **Sperrtext** für den Heizkreis von EMS-ESP jetzt „Heizkreis von EMS-ESP – HeatPilot schreibt nicht an den Heizkreis“ (am Kessel schreibt HeatPilot seit 0.38 das Warmwasser-Soll)
- Doku: Abschnitte „Warmwasser über HeatPilot (Weg W)“ und „Benachrichtigungen“, „Was das Add-on macht“ nennt den neuen Schreibweg, den Problem-Sensor und die Meldungen; Planungspapier (Weg W gebaut), README

## 0.37.0
**Vorschau (Trockenlauf): welchen Vorlauf und welches Warmwasser-Soll HeatPilot je Stunde setzen würde, Vorhersage in der Steuerung** (abgesprochen; nur Anzeige – EMS-ESP bleibt nur lesend, es gibt keinen Schreibpfad an den Kessel, auch keinen vorbereiteten. Die Schreibregeln für Tado bleiben, wie sie sind)
- **Vorschau der nächsten 24 h** in 5-min-Schritten bis zum Ende der 24. vollen Stunde, je Stunde zusammengefasst (es gilt der Wert, der den größten Teil der Stunde gilt; jede Änderung zusätzlich minutengenau): Außentemperatur aus der Vorhersage (höchstens 90 min daneben, sonst die aktuelle, Herkunft je Stunde), an den Außenfühler angeglichen – jetzt gilt der Fühler, gegen den die Raummodelle gelernt sind, der Unterschied zur Vorhersage klingt über 6 h ab und steht dabei –, Raum-Soll je Raum, **Vorlauf-Soll**, **Heizbetrieb an/aus**, **Warmwasser-Soll** und die **Schreibvorgänge, die es gäbe**
- **Raum-Soll:** Räume mit „macht mit“ bei „HeatPilot steuert“ wie die Steuerung (Wunschzustand mit Vorhersage); alle anderen, und alle bei „Beobachten“, was Tado voraussichtlich will – tagsüber das heutige Soll (nachts bzw. bei Abwesenheit abgefragt: das tagsüber gemessene der letzten 48 h, ohne Messung der Komfortwert; „aus“ nur, wenn der Raum auch tagsüber aus war), nachts die Nacht-, bei Abwesenheit die Abwesenheitstemperatur (gelernt bzw. eingestellt). Anwesenheit aus Home Assistant, Gewohnheit und GPS: wer jetzt da ist, sagt der Zustand in Home Assistant (Tracker ohne Wert: unbekannt, wie in der Steuerung); wer da ist, bleibt bis zur nächsten gewohnten Abfahrt (wer gegen die Gewohnheit zu Hause ist, etwa im Homeoffice, bis zur nächsten regulären); wer weg ist, bis zur erwarteten Ankunft; wo die Gewohnheit noch lernt, ist die Ankunft offen (Komfort wie in der Steuerung); Urlaub bis zur Rückkehr. Die Raumtemperatur läuft nach dem Raummodell mit (auskühlen, aufheizen mit dem Vorlauf, am Soll ±0,3 K halten) – daraus Vorheizdauer und Wärmebedarf; Räume, die nicht für den Vorlauf zählen, hält ihr Thermostat am Soll, solange der Heizbetrieb nicht sicher aus ist (ohne Raummodell bleibt der Messwert)
- **Vorlauf-Soll** = höchster nötiger Vorlauf der Räume mit plausiblem Raummodell (ohne Fußbodenheizung), 25 °C bis zum maximalen Vorlauf, auf 1 K gerundet; beim Vorheizen der niedrigste Vorlauf (1 K genau), mit dem der Raum ab dem Beginn laut Steuerung rechtzeitig warm wird – die Steuerung rechnet den Beginn mit der Aufheizzeit bei maximalem Vorlauf, meist ist es deshalb der maximale –, sonst beim Aufheizen +5 K. Braucht kein Raum Wärme, „Heizbetrieb aus“ statt eines Vorlaufs – auch Räume, die den Vorlauf nicht bestimmen, zählen dabei: mit Fußbodenheizung wie die übrigen, ohne plausibles Raummodell nach dem Messwert (mehr als 0,3 K unter dem Soll oder ohne Temperatur: Heizbetrieb bleibt an, mindestens 25 °C, mit Grund). Ohne plausibles Raummodell bzw. ohne Außentemperatur kein Vorlauf-Soll, mit Grund
- **Warmwasser-Soll** je Zeitpunkt aus der Warmwasser-Empfehlung mit derselben Anwesenheit und dem Desinfektionstermin (Stunde markiert, mit Temperatur und ob der Termin zählt); auf 1 K gerundet
- **Schreibvorgänge nach den abgesprochenen Regeln:** nur bei Änderung (Vorlauf und Warmwasser ab 1 K, Heizbetrieb an/aus), danach 5 min Haltezeit – was sich darin ändert, geht danach hinaus, wenn es dann noch anders ist. Der erste Vergleich ist mit dem, was heute am Kessel steht. Je Stunde markiert, Summe über 24 h
- **Trockenlauf-Protokoll:** Zu Beginn jeder Stunde wird der damals gerechnete Plan dieser Stunde gespeichert (neue Tabelle `preview_log`, ältere Datenbanken bekommen sie beim Start), nach der Stunde der Ist-Wert dazu: mittleres Vorlauf-Soll des Reglers für den Heizkreis bei Heizbetrieb (Heizkreis-Soll, ohne es das Kessel-Soll `sel_flow`; Speicherladungen und Zeiten ohne Anforderung – Kessel-Soll unter 20 °C – zählen nicht), mittleres Speicher-Soll (`dhw_set`), Anteil Heizbetrieb an (Betriebsart und „Heizen abschalten“) und wie oft sich diese Werte geändert haben (der Vorlauf wie im Plan nur bei Heizbetrieb mit Anforderung). Die Schreibzählung setzt dort fort, wo der Plan der Vorstunde endete. Aufbewahrt 90 Tage; „Lernstand neu berechnen“ lässt es stehen (Messung, nichts Gelerntes); im Export („trockenlauf“) und im Diagnosepaket
- **Auswertung je Tag und über 7 Tage:** mittlerer Unterschied Plan − Regler beim Vorlauf (nur wenn beide heizen) und Plan − Automation beim Warmwasser, Stunden tiefer bzw. höher, Stunden „HeatPilot aus, Regler heizt“, Schreibvorgänge des Plans gegen Wechsel des Ist-Werts, als Satz („HeatPilot läge im Mittel … tiefer beim Vorlauf, … beim Warmwasser; … statt … Schreibvorgänge“); beim Warmwasser grob die Differenz im Bereitschaftsverlust (nur mit plausiblem Modell), beim Vorlauf keine kWh. Ohne Daten „sammelt – erste Werte nach einer Stunde“
- **Neue Abfrage `GET api/preview`** mit Vorschau und Vergleich – gerechnet beim Abruf (höchstens alle 5 min) und stündlich fürs Protokoll, nicht im Messtakt
- **Oberfläche, Übersicht → „Vorschau (Trockenlauf)“** (gleich unter den Kacheln): Hinweis „Trockenlauf – HeatPilot schreibt nichts an den Kessel“ und ein Satz zu den Schreibvorgängen in 24 h und zum heutigen Stand am Kessel; zwei kleine Grafen der 24 h mit derselben Zeitachse (Vorlauf-Soll als Stufen mit Außentemperatur, darunter Warmwasser-Soll mit Desinfektionstermin – ohne zweite y-Achse), Nacht- und Abwesenheitsbänder, Streifen „Heizbetrieb aus“, Ring „würde schreiben“, Tooltip je Stunde in beiden Grafen; Tabelle je Stunde zum Aufklappen mit Gründen, Raum-Soll (nur Änderungen) und Schreibvorgängen. Karte „Trockenlauf gegen Regler/Automation (7 Tage)“: Satz und Kennzahlen, Plan und Ist als Linien je Größe (Ist grau), „Wochenraster“ mit Plan minus Ist je Wochentag und Stunde (auf schmalen Bildschirmen nur die Linien), Tabelle je Tag. Phase „aus“ (Thermostat aus) hat einen Namen
- **Vorhersage in der Steuerung (Stufe 2):** Die Vorheizdauer vor dem Nachtende, vor einer Ankunft und vor der Rückkehr aus dem Urlaub rechnet mit der Außentemperatur zum Zielzeitpunkt laut Vorhersage (höchstens 90 min daneben), sonst wie bisher mit der aktuellen; wird es bis dahin kälter, beginnt das Vorheizen früher. Der Vorheizdeckel bleibt. `controlloop.desired` bleibt eine reine Funktion (neuer Parameter `t_out_at`)
- Neu und je mit eigener Beschreibung: `preview.py` (Vorschau und Schreibzählung), `preview_log.py` (Protokoll und Auswertung), `presence_plan.py` (Anwesenheit der nächsten Stunden aus Gewohnheit, GPS und Urlaub)
- Doku: Abschnitt „Vorschau (Trockenlauf)“, „Wunschzustand“ und „Vorheizplan“ ergänzt, README auf Stand 0.37

## 0.36.3
**Desinfektion in den Einstellungen mit Zeitvorschlag, Sperre gegen den Heizkreis von EMS-ESP** (abgesprochen; Standard aus – ohne Termin ändert sich nichts. EMS-ESP bleibt nur lesend, HeatPilot löst die Desinfektion nicht aus)
- **Einstellungen → Warmwasser, „Desinfektion (Legionellen)“:** Tag (Standard „aus“ – kein Termin), Uhrzeit des Beginns (Standard 13:00) und Temperatur. Die liest HeatPilot vom Kessel (EMS-ESP `wwdisinfectiontemp` bzw. `dhw/disinfectiontemp`, neue Rolle „Desinfektion: Temperatur (Kessel)“, nur im Bereich der Einstellung 60–80 °C geglaubt – darunter „Kessel meldet 55 °C – zu niedrig für eine Desinfektion“), sonst gilt die Einstellung (60–80 °C, Standard 70). Der nächste Termin gilt nach Wanduhr in Ortszeit, auch über die Zeitumstellung. Hinweis: HeatPilot löst sie noch nicht aus – solange der Regler (z. B. ES73) sie macht, dessen Termin eintragen
- **Vorschlag** ab 4 Wochen Zapfprofil: die Wochenstunde mit der größten regelmäßigen Zapfung – zuerst große Zapfungen, die an mindestens der Hälfte der letzten (bis 8) Wochen am selben Wochentag ±1 h kamen (die größte zuerst, bei gleicher Größe die häufigere), sonst die Stunde, in der mindestens jede zweite Woche gezapft wird, mit dem größten Abfall × Anteil. Beginn = Zapfstunde − Ladedauer − 15 min, auf 15 min abgerundet; Ladedauer aus der gelernten Ladegeschwindigkeit (ab 5 Ladungen), sonst Ladekosten × Anstieg ÷ Kesselleistung. Nur 06:00–21:00 – läge er nachts, gilt die nächstgrößte regelmäßige Zapfung, sonst kein Vorschlag. „So 18 Uhr zapfst du am meisten (7 von 8 Sonntagen, ≈ 14 K) – Desinfektion So 17:30, dann nutzt du die 70 °C“, dazu grob die Wärme, die bis zur Zapfung im Speicher bleibt und ins Wasser geht. Ohne genug Daten kein Vorschlag, mit Grund
- **Im Modell eingeplant, sobald bestätigt:** Hat der Regler in den letzten 8 Tagen zur Zeit des Termins desinfiziert (Kesselschalter `wwdisinfecting` oder Speicher bis 5 K an die Desinfektionstemperatur; endet sie bis 3 h nach dem Termin, ist es dieselbe), behandeln Empfehlung und Schatten der Strategie die Stunden danach wie nach einer erkannten Sonderladung, ohne auf die Erkennung dieser Woche zu warten – ab Beginn + Ladedauer (wie beim Vorschlag) ist eine große Zapfung bis 12 h danach gedeckt (vorher nicht höher laden), der Schatten steht dann auf der Desinfektionstemperatur und kühlt von dort aus. Ein Termin zur Stunde der Wanne selbst deckt sie nicht. Desinfiziert zu dieser Zeit niemand (kein Regler, oder er desinfiziert zu anderer Zeit – dann zählt seine Zeit), zählt der Termin nicht: „Termin noch nicht bestätigt – kein Regler desinfiziert zu dieser Zeit“ – sonst stiege die Ersparnis um Wärme, die nicht kommt. Eine Einmalladung ist keine Desinfektion und zählt weder dafür noch dagegen
- **„Vorschlag übernehmen“** trägt Tag und Uhrzeit ins Formular ein, gespeichert wird mit „Speichern“; ohne Tag ist die Uhrzeit gesperrt (sie bleibt gespeichert, auch wenn das Feld leer ist). Zählt der Termin (noch) nicht, steht der Grund unter dem Termin
- **Übersicht → Warmwasser:** Kachel „Nächste Desinfektion“ (So 17:30, eingestellt, Temperatur), ohne Termin „Letzte Sonderladung“ (erkannt), ohne beides grau „kein Termin“. Die Kachel „Legionellenschaltung“ des Reglers bleibt
- **Bereit für die Steuerung?, Kessel über EMS-ESP:** Mit Termin ist die Desinfektion (`wwdisinfecting`) die sechste nötige Steuerung („Desinfektion braucht WWK Desinfizieren (schreibbar)“); ohne Termin bleibt sie Info
- **Heizkreis von EMS-ESP als Raum wird hart abgewiesen** (Fund aus der Prüfung 0.36.2): erkannt am Gerät in Home Assistant – „EMS-ESP“ in Hersteller, Name oder Modell, Hersteller „proddy“ oder angebunden über das EMS-ESP-Gateway; nur ohne Gerät am Namen und nur bei MQTT. Er wird nicht vorgeschlagen, macht nie mit (ein gespeichertes „macht mit“ gilt nicht, Warnung im Protokoll; liegt er mit Ventilen in einem Raum, macht der ganze Raum nicht mit), jeder Schreibvorgang darauf – Knopfdruck oder Regelschleife – endet in `Control` mit einem Fehler, und „Bereit für die Steuerung?“ zeigt ihn als „nicht dabei“. In der Oberfläche ist „macht mit“ für ihn (und die Geräte im selben Raum – deren gespeichertes „macht mit“ bleibt dabei erhalten) gesperrt, mit Hinweis „Heizkreis von EMS-ESP – HeatPilot schreibt nicht an den Kessel“; im Reiter Heizen steht er nur zur Anzeige (−/+ und Betriebsart gesperrt, Boost, Zeitplan und Ausschalten lassen ihn aus). Ein Boost auf den Heizkreis, den 0.36.2 noch gemerkt hat, wird beim Start verworfen; der Reiter Heizen sagt, auf welchen Wert das Regler-Soll von Hand zurück muss, bis es dort steht. Tado-Zonen und HomeKit-Ventile, die auch „…_thermostat“ heißen, bleiben beschreibbar. Die Tado-Schreibregeln bleiben, wie sie sind (erlaubte Dienste, 5–25 °C, nur „macht mit“, nur mit „HeatPilot steuert“) – die Sperre macht sie nur strenger
- Neu und je mit eigener Beschreibung: `dhw_disinfect.py` (Termin einplanen und bestätigen, Vorschlag, Deckung), `ems_lock.py` (Heizkreis von EMS-ESP erkennen) und `discovery_roles.py` (die EMS-ESP-Rollen und ihre Beschriftungen, aus `discovery.py` herausgelöst – reiner Umbau)
- Doku: Abschnitt „Desinfektion (Legionellen)“ unter Warmwasser, „Räume und Geräte“ und „Bereit für die Steuerung?“ ergänzt, README, Planungspapier (Desinfektion als Teil von Weg B: auslösen, prüfen, bei Fehlschlag Hinweis)

## 0.36.2
**Lesbare Struktur** (abgesprochen; reiner Umbau – an Messwerten, Modellen, Empfehlungen, Steuerung und Schreibregeln ändert sich nichts)
- Die drei großen Dateien sind nach Thema aufgeteilt, jede beginnt mit ein paar Sätzen, wofür sie da ist. `engine.py` ist nur noch der Kern (Aufbau, Zustände, Takt, Speichern); die Arbeit steckt in `engine_sample.py` (Messpunkt bilden), `engine_boiler.py` (Kessel live, Tageszähler), `engine_dhw.py` (Warmwasser in der Engine), `engine_learn.py` (Räume, Fremdwärme, Hausmodell, Zeiten aus Tado und Strom) und `engine_summary.py` (Zusammenfassung, Reiter, Vorhersage); die Wertehelfer (`num`, `flag`, `local` …) stehen in `values.py`. `dhw.py` behält das Warmwassermodell, `dhw_watch.py` erkennt Zapfungen, Nachlauf und Fühlerstufe und führt den Schatten der Strategie. `advice.py` behält die Tado-Empfehlungen und baut die Karten, `balance.py` rechnet den hydraulischen Abgleich und formuliert die Sätze seiner Karten
- Alle Namen, die Module und Tests aus `heatpilot.engine`, `heatpilot.dhw` und `heatpilot.advice` holen, gelten dort weiter; die übrigen Konstanten stehen jetzt beim Thema (`engine_*.py`, `dhw_watch.py`, `balance.py`) und lassen sich nur noch dort importieren. Das Protokoll nennt als Quelle wie bisher `heatpilot.engine`. Geprüft: Jede verschobene Funktion, Methode und Konstante ist im Syntaxbaum gleich – einzige Ausnahme: drei Methoden holen die nächste Ankunft über `heatpilot.engine`, damit Tests sie dort weiter ersetzen können
- Die Uhr bindet jedes Teilmodul selbst: Ein Ersatz von `heatpilot.engine.time` wirkt nur noch im Kern; wer die Uhr für die ganze Engine anhalten will, ersetzt `time.time`. Ein Test hält die Uhr deshalb jetzt so an (eine Codezeile, Prüfungen unverändert); alle übrigen Tests unverändert, alle grün
- README auf Stand 0.36. Genauer als bisher (README, Doku, `control.py`): An EMS-ESP gehen nur Lese-Anfragen, geschrieben wird nur auf die Thermostate, die du als Raum wählst – den Heizkreis von EMS-ESP deshalb nicht als Raum wählen
- Vorgemerkt für einen eigenen Schritt (ändert Funktionsrümpfe oder Verhalten, deshalb nicht in diesem Umbau): `summary()` und `advice.build` in benannte Teilschritte zerlegen, die Satzbausteine des Abgleichs ohne Unterstrich als Teil von `balance` benennen, die unbenutzte Konstante `STALE_S` entfernen, den Heizkreis von EMS-ESP als Raum im Code ablehnen

## 0.36.1
**Vorhersage sichtbar, „Bereit für die Steuerung?“, Kessel über EMS-ESP** (abgesprochen; nur Anzeige – an Modellen, Steuerung und Schreibregeln ändert sich nichts)
- **Vorheizplan zur Ankunft:** sagt, womit er rechnet – „Gerechnet mit −3 °C außen (Vorhersage für 17:00)“ bzw. „(aktuelle Außentemperatur – keine Vorhersage für den Zeitpunkt)“. Ein Vorhersagepunkt zählt nur noch, wenn er höchstens 90 min neben der Ankunft liegt; vorher bekam eine Ankunft in drei Tagen den letzten Punkt einer 24-h-Vorhersage. Vorhersagezeiten ohne Zeitzone gelten als Ortszeit, statt den Vergleich abzubrechen. Nach Leeren oder Wechsel der Wetter-Entität zählt die alte Vorhersage nicht mehr, eine neue wird sofort abgefragt
- **Übersicht, Kachel „Vorhersage“** neben „Haus-Trägheit“: Minimum der nächsten 12 h mit Uhrzeit, Trend (Temperatur in 12 h gegen jetzt, auf 0,5 K) und Stand des Abrufs; ohne Wetter-Entität bzw. ohne Daten grau. Die Steuerung nutzt die Vorhersage erst ab 0.37
- **Einstellungen → Steuerung, „Bereit für die Steuerung?“** über dem Schalter: Ampel und ein Satz, ob HeatPilot steuern könnte – bei „Beobachten“ als „wäre bereit“, bei „HeatPilot steuert“ als „läuft“ mit den Einschränkungen. Aufklappbar mit Hindernissen, Einschränkungen, Hinweisen und dem Zustand je Raum („bereit“, „akzeptiert“, „lernt“, „nicht erreichbar“, „nicht dabei“). Geprüft werden: Thermostate beschreibbar (vorhanden, verfügbar, können heizen, Soll einstellbar – bei Gruppen alle Ventile), Schreibfehler der Regelschleife, Raummodell (sonst Vorheizen pauschal), Soll erreichbar, Anwesenheit, Nachtzeiten, Außentemperatur, Laufzeit. Übersicht und Heizen-Reiter zeigen die Stufe in der Statuszeile
- Räume, die ihr Soll nie erreichen (kleiner Heizkörper, kalter Flur), sind **kein Hindernis**: Sie heißen „akzeptiert“, mit „höchstens 19,5 °C bei 3 °C außen“ und dem Wert bei Auslegungstemperatur. Erst wenn es mindestens zwei und mehr als die Hälfte der beschreibbaren Räume betrifft, ist es eine Einschränkung („Vorlauf/Abgleich prüfen“) – ein einzelner Raum wie der Flur nie, auch nicht, wenn die anderen noch lernen
- **Kessel über EMS-ESP** (zweiter Block, nur Anzeige): HeatPilot fragt beim Start und dann stündlich die Kesselsteuerungen aus dem Planungspapier ab – nötig: Vorlauf-Soll, Warmwasser-Soll, Heizbetrieb, Warmwasser-Betrieb, Einmalladung; Info: Heizen abschalten, Antipendelzeit, Pumpennachlauf, Heiztemperatur, Desinfektion – mit Wert, Bereich und ob EMS-ESP sie schreiben ließe. „Alle 5 nötigen Steuerungen vorhanden und schreibbar“ bzw. „Es fehlen: …“. Schalter stehen als „an“/„aus“, gleich in welchem Bool-Format EMS-ESP sie meldet. Auch das sind reine GET-Anfragen (`/api/boiler/<kurzname>`, bei neueren EMS-ESP `/api/boiler/dhw/…`) mit 3 s Zeitlimit je Abfrage – hängt EMS-ESP, bricht die Runde ab und die Kesselwerte laufen weiter; einen Schreibpfad zu EMS-ESP gibt es weiterhin nicht. Der Kessel-Block ändert die Stufe der Raumsteuerung nicht – Tado braucht ihn nicht
- **Wochenraster** (Woche im Blick, Zapfungen, Gewohnheit „zu Hause“): sieben gleichmäßige Farbstufen, auch im Dunkelmodus (vorher gingen kleine Werte dort in der Fläche unter), eine Legende unter jedem Raster, Felder ohne Daten nur mit Rahmen; die Gewohnheit in festen Stufen (10–85 %)
- Doku: Vorheizplan und Kachel „Vorhersage“, Abschnitt „Bereit für die Steuerung?“ mit dem Kessel-Block, Wochenraster

## 0.36.0
**Nachtzeiten aus dem Stromverbrauch** (abgesprochen; Standard aus – es ändert sich nichts, bis Leistungssensoren gewählt sind)
- **Einstellungen → Steuerung, „Nachtzeiten aus dem Stromverbrauch“:** Leistungssensoren des Hauses (W oder kW; bei drei Phasen alle drei, die Summe ist die Hausleistung) und „Nicht zählen“ für Verbraucher, die nachts laufen (Waschmaschine, Spülmaschine, Wallbox – werden abgezogen). HeatPilot lernt daraus je Wochentag, wann das Haus schlafen geht und aufsteht: abends fällt der Verbrauch aufs Nachtniveau, morgens steigt er wieder (Kaffeemaschine, Licht, Bad). Je Nacht gilt eine eigene Schwelle zwischen Nacht- und Abendniveau, über dem Flackern von Kühlschrank und Gefrierschrank
- Ausgelassen werden Nächte im Urlaub, wenn alle lange weg sind oder um 22 Uhr niemand zu Hause ist („nicht zu Hause“), Nächte mit Lücken in der Hausleistung („keine Daten“) und Nächte ohne erkennbaren Abend („zu wenig Unterschied“). Fehlt eine Phase, zählt der Messpunkt nicht – eine halbe Summe wäre falsch
- **Wochenplan:** je Tag „gelernt ab“/„gelernt bis“ als Median der letzten sechs Wochen mit Zahl der Nächte und Streuung – Beginn aus den Nächten, deren Abend der Tag ist, Ende aus denen, deren Morgen er ist (Nacht Fr→Sa: Fr „ab“, Sa „bis“). Belastbar ab drei Nächten mit höchstens 90 min Streuung und plausibler Lage (Beginn 19:00–01:30, Ende 03:30–09:30). Mit dem Häkchen **„Gelernte Zeiten verwenden“** ersetzen belastbare Werte je Hälfte den eingestellten Eintrag, sonst gilt der Wochenplan (Rückfall); ohne Häkchen nur Vorschlag. Übersicht und Einstellungen zeigen die wirksame Zeit mit Herkunft („gelernt (Strom)“ / „eingestellt“). Bei „Beobachten“ wird gelernt und angezeigt, geändert wird nichts
- Die Hausleistung wird wie die anderen Messwerte gespeichert und mit der Historie eingelesen – nach dem ersten Start und nach geänderten Sensoren sind sofort Nächte da. Gerechnet wird stündlich, jede Nacht genau einmal; „Lernstand neu berechnen“ rechnet die Nächte mit neu. An den Schreibregeln ändert sich nichts (nur Räume mit „macht mit“, 5–25 °C, EMS-ESP nur lesend)
- Ein gelernter Beginn nach Mitternacht (z. B. 00:30 am Wochenende) gilt am Folgetag – die Nacht ist eine Zeitspanne, der Tag davor bleibt Komfort. Messwerte gelten bis zum nächsten Messpunkt, so lernt HeatPilot auch mit Abtastintervall bis 15 min. Nach einem Wechsel der Leistungssensoren zählen alte Werte nicht mehr, angebrochene erste Nächte auch nicht
- Doku: Abschnitt „Nachtzeiten aus dem Stromverbrauch“

## 0.35.1
- Übersicht „Haus-Trägheit“: erklärt, was die Stunden bedeuten (Zeitkonstante der Wände), und rechnet es für heute aus: „von 21,2 auf 18 °C in ≈ 24 h (5 °C außen; Fremdwärme hält ≈ 6 K über außen)“ – mit Nachttemperatur und Außentemperatur aus Einstellungen und Messung

## 0.35.0
**Räume zuordnen, Hydraulik-Helfer** (abgesprochen)
- **Einstellungen → Räume:** HeatPilot liest Bereiche und Geräte aus Home Assistant. Unter jeder Entität steht „Bereich: Wohnzimmer · Gerät: tado Smart Radiator Thermostat VA… (SRT01)“, die Zeilen sind nach Bereich und Name sortiert. Vorschläge füllen nur leere Felder: Bereich als Raum (Knopf „Bereiche übernehmen“), Sensoren des Geräts als Temperatur/Feuchte/Ventil, Raumregler-Vorschlag beim Wandthermostat. HomeKit-Ventile werden auch ohne Tado-Cloud gefunden; dasselbe Ventil wird nie doppelt (Cloud und HomeKit) gewählt. Nach dem Speichern nennt HeatPilot bei mehreren Geräten in einem Raum das Schlüsselgerät
- **Hydraulischer Abgleich mit Stufen:** je Raum Voreinstellung und Stufenzahl des Ventils (leer = unbekannt, 0 = kein Voreinstellventil). Die Empfehlung sagt dann „von 5 auf 6 stellen (Skala 1–6)“, bei 6/6 „mehr geht am Ventil nicht“ mit Alternativen, bei Stufe 1 kein „zurück“. Dazu eine grobe Erwartung je Raum (Durchflussanteil ∝ (Stufe/Max)², Heizkörperleistung ∝ Durchfluss^0,3): „Flur ≈ −5 K Vorlauf, Wohnzimmer ≈ +2 K“. Nach einer Änderung 10 Tage keine neue Empfehlung für den Raum („misst neu“), ab 14 Tagen die Wirkung: „braucht jetzt X statt Y °C Vorlauf“
- Doku: Räume (Bereiche, Gerätesensoren, Raumregler, Voreinstellung) und „Hydraulischer Abgleich“ erweitert; Planungspapier `docs/planung-vorlauf-ems.md` zum Vorlauf über EMS (nichts gebaut)

## 0.34.0
**HeatPilot steuert** (abgesprochen; Standard bleibt „Beobachten“, es ändert sich nichts, bis du den Schalter umlegst)
- **Schalter „Steuerung“** in den Einstellungen: „Beobachten“ (wie bisher: lernen, empfehlen, Tado nur auf Knopfdruck) oder „HeatPilot steuert“. Dann schreibt HeatPilot die Solltemperaturen der Räume mit Häkchen „macht mit“ selbst, je Raum mit eigener Komforttemperatur. Keine Rückfallebene: zurück zu Tado nur über den Schalter, danach in der Tado-App den Zeitplan fortsetzen. Fällt HeatPilot aus, bleibt das zuletzt geschriebene Soll stehen
- **Phasen:** Komfort · Nacht nach Wochenplan (je Wochentag Beginn/Ende; Standard So–Do 21:00, Fr+Sa 22:00, Ende Mo–Fr 04:30, Sa+So 06:30; Nacht 18 °C) · Abwesenheit (niemand zu Hause) · Vorheizen vor Ankunft bzw. Nachtende aus der Aufheizzeit des Raums, gedeckelt (Standard 3 h) · Urlaub. Ankunft unbekannt oder Tracker ausgefallen → Komfort. Räume, die ihr Ziel nicht erreichen, werden akzeptiert („erreicht ≈ 19,5 °C“), nichts wird hochgedreht
- **Sicherheit:** geschrieben wird nur bei Phasenwechsel, nur über die erlaubten Dienste auf gewählte Räume, 5–25 °C, nie über Komfort. Eine Änderung von Hand (Ventil, App) bleibt bis zum nächsten Phasenwechsel. Pause-Kachel im Heizen-Reiter (1 h / 2 h / 4 h / bis morgen früh). Jeder Schreibvorgang im Protokoll (Heizen, Diagnose, Export). Fehler: nach 15 min erneut, ab 3 Fehlschlägen Hinweis. Beim Zurückschalten auf „Beobachten“ schreibt nichts mehr nach
- **Räume als Gruppen:** mehrere Thermostate (z. B. HomeKit-Ventile) zu einem Raum zusammenfassen (gleicher Raumname); ein Wandthermostat als Raumregler wird allein gemessen und beschrieben, sonst alle Ventile mit gemittelter Raumtemperatur. Alte Einstellungen bleiben wie bisher
- **Boost ohne Tado-Cloud:** Für HomeKit-Entitäten läuft der Boost als eigener Timer; danach stellt HeatPilot den Wunschzustand bzw. das vorherige Soll wieder her, nur wenn das Boost-Soll noch steht. „Zeitplan“ schreibt bei „HeatPilot steuert“ den Wunschzustand, sonst Hinweis auf die Tado-App
- Bei „HeatPilot steuert“ gilt der Wochenplan statt der aus Tado gelernten Nachtzeiten; aus den eigenen Schreibvorgängen wird nichts gelernt
- Oberfläche: Karte „Steuerung“ (Schalter, Warnhinweis, Wochenplan, Nacht-/Abwesenheitstemperatur, Vorheizdeckel), Räume-Tabelle mit „macht mit“/Komfort/Raum/Raumregler, Heizen-Statuszeile und Kachelzustände („HeatPilot: Nacht 18°“, „Vorheizen → 21°“, „manuell bis …“), Übersicht zeigt den Wochenplan. Doku: Abschnitt „Steuerung“

## 0.33.0
**Fremdwärme je Raum: Kamin, Backofen, Gäste** (abgesprochen)
- Wird ein Raum deutlich wärmer, ohne dass der Heizkörper es erklären kann (Ventil zu, keine Sonne auf den Fassaden, Anstieg mindestens 0,4 K und 0,8 K/h über dem, was das Raummodell erwartet), gilt das als Fremdwärme-Ereignis. Das Raummodell lernt diese Zeit nicht mehr als Fremdwärme oder Auskühlen des Raums. Heizkörperbetrieb gilt nie als Fremdwärme, Sonne nur, wenn die Sonnenparameter des Raums schon gelernt sind – das Modell verwirft nie seine eigenen Lernchancen
- Das Hausmodell lässt Stunden mit einem Ereignis aus; ein Tag mit 3 h oder mehr zählt nur als Vortag, wie ein Urlaubstag
- Die Wiedererwärmung nach dem Stoßlüften ist kein Ereignis: Ein Anstieg zählt nur über das höchste Niveau der letzten 2 Stunden hinaus. Nachwärme des Heizkörpers direkt nach dem Schließen auch nicht
- Ohne Standort (keine Sonnenwerte) wird tagsüber (7–20 Uhr) nicht erkannt; Räume ohne Ventilwert gar nicht
- Übersicht: laufendes Ereignis als Hinweis in der Raumtabelle („Fremdwärme seit 19:10, +2,8 K“) mit Zähler der letzten 7 Tage; Woche: neue Ansicht „Fremdwärme“; Vorheizplan: ein Raum mit laufender Fremdwärme gilt als warm und wird nicht eingeplant
- Export enthält die Ereignisse (nur Zeiten und Kelvin).
- Beim Update wird der Lernstand einmal neu berechnet, dabei werden Ereignisse rückwirkend erkannt

## 0.32.0
Prüfung des Exports vom 18.10.: Warmwasser, Anwesenheit, Zeitplan und Woche. Dazu ein Hausmodell, das nicht nur zu diesem Haus passt (abgesprochen).

**Hausmodell für jedes Haus**
- **Wärmeverlust und Fremdwärme aus Tageswerten.** Getestet mit fünf künstlichen Häusern (Altbau, Neubau, Fußboden, durchgeheizt, schwere Wände). Aus Stundenwerten lag der Wärmeverlust bei trägen Häusern teils bei der Hälfte oder fast null, weil das Gas einer Stunde erst Stunden später als Raumwärme ankommt. Ab 21 Heiztagen mit genug unterschiedlichem Wetter rechnet HeatPilot mit Tagesmitteln: dem Tag selbst, dem Vortag und dem Mittel der Woche davor, weil die Wände länger als einen Tag nachwirken. In den Testhäusern (auch schwere Wände, Start im Oktober und im Dezember bei stark wechselndem Wetter) liegt der Wärmeverlust innerhalb von 3–7 %.
- Der Tageswert geht nicht mehr verloren, wenn die Stunde 00–01 Uhr fehlt (Neustart um Mitternacht): Der Tag wird mit der nächsten gelernten Stunde abgeschlossen. Ein Urlaubstag wird nicht gelernt, zählt aber als Vortag
- **Auskühlen:** Die Übertemperatur ohne Heizung kommt jetzt aus der Gasbilanz (Heizgrenze), statt aus wenigen Nächten mitgeschätzt zu werden. Gelernt wird erst, wenn die Gasbilanz plausibel ist. Die Dauer der schnellen Phase nach dem Abschalten lernt jede Anlage selbst (0,5–4 h, bei dir 1,5 h)
- Neue Raummodelle starten mit der gemessenen Trägheit des Hauses statt mit einem Pauschalwert
- „Brenner ohne Wärmebedarf“: Eine erkannte Warmwasserladung zählt auch ohne Ladesignal vom Kessel nicht mehr dazu

**Warmwasser**
- **Legionellenwärme bewusst nutzen.** Die Legionellenschaltung macht der Regler, egal was HeatPilot empfiehlt. Der Vergleichsspeicher der Strategie bekommt diese Wärme jetzt genauso; vorher sparte die Strategie auf dem Papier Verluste ein, die sie gar nicht vermeiden kann. Eine große Zapfung, die üblicherweise auf die Sonderladung folgt (die Wanne am Sonntagabend), gilt als dadurch gedeckt: keine Empfehlung mehr, vorher auf 60 °C zu laden, und sie zählt nicht als „zu kalt“. Das gilt nur für Zapfungen, die der Speicher warm beginnt und die erst durch ihre Größe unter das Minimum ziehen, und höchstens 12 Stunden nach der Sonderladung. Fällt die Sonderladung weg, lernt HeatPilot die Zapfung nach zwei Wochen wieder als eigene
- Warmwasser-Ladekosten zählen jetzt auch den Anstieg nach dem Ladeende (Restwärme): Bei dieser Anlage sinken sie von 0,21 auf etwa 0,17–0,18 kWh/K. Der Bereitschaftsverlust bei 55 °C sinkt dadurch von 147 W auf etwa 120 W. Die Ladegeschwindigkeit zählt den Nachlauf mit; der Vorheizplan rechnet die Ladung dadurch realistisch länger (hier etwa 31 statt 47 K/h)
- Zapfungen werden über ein 20-Minuten-Fenster erkannt, auch wenn das Wasser über mehrere Minuten fällt, etwa beim Duschen. In der letzten Woche kommen so drei Zapfungen dazu, die vorher fehlten. Auch während einer Ladung werden Zapfungen bei jeder Abtastrate gleich erkannt, auch im Minutentakt
- Die angezeigten Auskühl-Messpunkte sind sauberer, weil Zapfungen nicht mehr als Auskühlen zählen: bei 50 °C 0,59 statt 0,70 K/h. Kleine Zapfungen unter der Erkennungsschwelle fließen nicht mehr ins gelernte Auskühlen ein
- Speicherfühler mit 0,5- oder 1-K-Stufen: Die Fühlerstufe wird aus den Messwerten geschätzt und hebt die Zapf-Schwellen entsprechend an. Vorher galt jede einzelne Stufe als kleine Zapfung, das Auskühlen wurde als 0 gelernt, und es gab nie eine Empfehlung. Bei 0,1 K (deine Anlage) ändert sich nichts
- Der Nachlauf nach dem Ladesignal wird über ein 5-Minuten-Fenster geprüft statt je Messpunkt: Im Minutentakt beendete jede flache Fühlerstufe die Ladung zu früh, Ladekosten und Bereitschaftsverlust lagen bei trägem Fühler bis zu 20 % zu hoch. Das 20-Minuten-Zapffenster ist auch bei 15-Minuten-Abtastung 20 min lang
- Beim Ladebeginn zählt nur die halbe Brennerleistung des ersten Messpunkts zur Ladung (Rampe ab 0, wie am Ladeende). Unterbricht die Warmwasserladung im Winter den Heizbetrieb, zählte sonst ein halber Schritt Heizleistung mit, und die Ladekosten lagen 10–20 % zu hoch
- Eine große Zapfung kurz vor einer langen Abwesenheit (alle duschen vor der Abfahrt) wurde beim Zurücknehmen der leeren Stunden doppelt gezählt und galt dann 60 Tage als wiederkehrend. Behoben
- Die Warmwasser-Reserve steigt nur noch einmal je Zapfereignis (eine Wanne zählt nicht mehr doppelt) und nur, wenn mehr Reserve das Ziel vorher wirklich angehoben hätte – auch dann, wenn gerade keine Zapfung erwartet wurde und jemand zu Hause ist, denn dann ist Minimum + Reserve die Untergrenze. Für Haushalte ohne feste Duschzeiten ist das die einzige Korrektur; ohne sie bliebe die Empfehlung dauerhaft auf dem Minimum und die Ersparnis würde zu hoch ausgewiesen. Die ausgewiesene Ersparnis sinkt dadurch auf einen realistischen Wert. Eine volle Wanne, für die ohnehin das Maximum empfohlen wird, treibt sie nicht nach oben; ist niemand zu Hause, im Urlaub oder sind alle lange weg, bleibt sie unverändert. Kleine Zapfungen unter 1 K wie Händewaschen zählen nicht als „zu kalt“
- „Nächste Ladung“ kennt das Warmwasser-Zeitprogramm des Reglers (z. B. nachts 45 statt 55 °C) aus den Messwerten. Abends sagt HeatPilot jetzt die Ladung um 04:35 voraus statt fast einen Tag später
- Die Warmwasser-Ersparnis rechnet Ladeenergie und Verluste über denselben Zeitraum. Legionellenladungen aus der Zeit, bevor die Ladekosten gelernt waren, zählen nicht mehr mit

**Anwesenheit**
- Lange Abwesenheit ohne eingetragenen Urlaub (über 3 Tage, oder über 1 Tag bei mehr als 300 km) wird je Person erkannt: Die Gewohnheit lernt die Reise nicht mehr als „nie zu Hause“ und steht nach der Heimkehr wieder so da wie vor der Abfahrt. Regelmäßige lange Abwesenheit – Wochenpendeln, eine weite Wochenendfahrt alle 1–2 Wochen – wird dagegen ab der zweiten Wiederholung zur selben Uhrzeit als Gewohnheit gelernt, mit Gewohnheits-Ankunft; Raummodelle und Zapfprofil pausieren dabei nicht
- Sind alle lange weg, lernen auch Zapfprofil und Raummodelle nicht – das Zapfprofil auch nicht die leeren Stunden seit dem Weggehen. Urlaubsanzeige und Rückkehrplan bleiben davon unberührt
- Meldet Home Assistant für eine Person „unknown“ oder „unavailable“, zählt sie nicht mehr als weg. In dieser Zeit lernt HeatPilot für sie nichts, und ein ausgefallener Tracker löst keine lange Abwesenheit aus. Ist sonst niemand sicher zu Hause, gilt der Haushalt als offen statt als „niemand zu Hause“: Die Warmwasser-Empfehlung hält dann Minimum plus Reserve, statt bei jedem kurzen Ausfall der Companion-App auf das Minimum zu gehen
- Beim Neuberechnen nach einem Update lernt die Anwesenheit zuerst aus den eigenen gespeicherten Messwerten, danach aus der HA-Historie. Gewohnheiten bleiben so erhalten, auch wenn Home Assistant nur 10 Tage Historie hat
- Die Gewohnheit sagt erst dann eine Ankunft voraus, wenn eine Viertelstunde mindestens zweimal gelernt wurde und mehrheitlich „zu Hause“ zeigt. Wer weit weg ist, wird frühestens nach der Fahrzeit erwartet, nicht mehr „in 15 Minuten“ aus 1500 km
- Ist offen, ob jemand heimkommt, weil die Gewohnheit noch lernt, bleibt die Warmwasser-Empfehlung beim heutigen Soll statt auf das Minimum zu gehen
- Die GPS-Ankunft kommt nicht mehr zu spät, wenn es zu Beginn der Fahrt langsam vorangeht oder Stau ist. Eine bestätigte Heimfahrt zieht die Ankunft vor. GPS-Schwankung am Arbeitsplatz ergibt keine Scheinankunft „in 1 h“ mehr: Als Heimfahrt zählt nur, wer seit Beginn der Annäherung mindestens 2 km näher ist oder mindestens halb so schnell wie gewohnt näher kommt
- Das Heimfahrt-Tempo lernt nur noch aus der durchgehenden Annäherung: Standzeiten und GPS-Sprünge am Arbeitsplatz zählen nicht mehr mit, unplausible Werte werden verworfen
- Die Heimkehr-Kontrolle zeigt die Treffsicherheit getrennt nach GPS und Gewohnheit. Kurze Abstecher wie ein Spaziergang zählen nicht mehr in die Kennzahl
- Der Vorheizplan zeigt, woher die erwartete Ankunft kommt und wie sicher sie ist
- Im Export steht die Anwesenheit jetzt wie die anderen Messwerte im 5-Minuten-Raster, weiterhin nur als Entfernung ohne Koordinaten

**Heizen (Bedienung)**
- Der Reiter ist jetzt wie die Tado-App aufgebaut: oben drei kleine Kacheln **Boost**, **Zeitplan** und **Ausschalten** (alle Räume), darunter die Räume als quadratische Kacheln, zwei nebeneinander – Feuchte, Ist-Temperatur groß, Name und Zustand; heizt der Raum, ist die Kachel orange, aus ist grau. Die Bedienung (Boost-Einstellungen, Soll, Betriebsart) liegt in Dialogen, die sich beim Antippen öffnen. Geschaltet wird weiterhin nur auf Knopfdruck

**Zeitplan und Woche**
- **Nachtabsenkung erkannt, auch wenn Tado nachmittags aus ist.** Bezug ist das Soll der zwei Stunden davor, höchstens aber das Tagesniveau, wenn Tado nachmittags wirklich heizt – so wird die Nacht auch erkannt, wenn der Abend wärmer eingestellt ist als der Tag. Nachtende ist, wenn das Soll morgens den Großteil des Wegs zurück geschafft hat.
- **Tado-Frühstart aus „aus“:** Tado setzt das Soll dann an kalten Tagen früher, statt vorher das Ventil zu öffnen. Das wird jetzt als Frühstart erkannt, und die Verspätung wird am Zeitplanblock gemessen, nicht am früheren Sprung. Der Block wird je Wochentag bestimmt, sobald jeder Wochentag mindestens zweimal vorkommt; getrennte Blöcke (Sa 07:30 und So 09:00) werden nicht zusammengelegt
- Ein kurzer Aussetzer (bis 15 min „aus“, danach dasselbe Soll) gilt nicht mehr als neuer Zeitplanblock – nach Zeit geprüft, bei 60-Sekunden-Abtastung genauso wie bei 5 Minuten
- Geofencing: Steht Tado bei der Heimkehr auf „aus“ und heizt in den 15 min danach nicht hoch, ist das keine Geofencing-Heimkehr und zählt nicht als „zu kalt bei Ankunft“
- Woche: Gas gesamt, Heizen und Warmwasser kommen aus denselben Stunden. Stunden ohne Warmwasser-Angabe zählen nur, wenn die Anlage gar kein Warmwasser-Signal hat. Brennerstarts zählen erst ab dem ersten aufgezeichneten Brennerereignis (bei einer Erstinstallation mit 10 Tagen Recorder zeigte die Woche sonst wochenlang zu wenige Starts)
- Woche „Tado-Soll“ zeigt nur eingeschaltete Räume; neu ist „Tado aus“ (Anteil der Räume auf „aus“)
- Woche „Gas wetterbereinigt“: Heizgas im Verhältnis zum Bedarf laut Hausmodell. Durchgehend nach Modell geheizt ergibt das genau den Wärmeverlust; Absenken macht es kleiner, Aufheizen größer
- Beim Update wird der Lernstand einmal neu berechnet, die Empfehlungen werden neu bewertet

## 0.31.1
- Logo: Die linke Kante der Flammenspitze ist jetzt wie die rechte mit einer Linie verbunden (Symbol, Logo, Browser-Symbol und Zertifikat)

## 0.31.0
Hausmodell genauer, nachgerechnet mit dem Export vom 18.10. (abgesprochen):
- **Auskühlen in zwei Phasen.** Direkt nach dem Abschalten geben Luft und Heizkörper ihre Wärme schnell ab, typisch knapp 1 K in den ersten Stunden. Danach kühlen nur noch die Wände langsam aus. Mit einer einzigen Zeitkonstante kühlte das Haus in der Rechnung nach einem Tag ohne Heizung doppelt so schnell aus wie in Wirklichkeit. Mit zwei Phasen ist der Fehler um 30 % kleiner. Die „Haus-Trägheit“ zeigt jetzt die der Wände, die Ersparnis-Schätzung rechnet mit beiden Phasen
- **Warmwasser aus den Altdaten herausgerechnet.** Die Stunden aus der Home-Assistant-Statistik vor HeatPilot enthielten auch das Warmwasser-Gas, zum Beispiel eine wöchentliche Legionellenschaltung. Jetzt wird vor dem Lernen der übliche Sommerbedarf dieser Wochentags-Stunde abgezogen. Der Wärmeverlust wird dadurch etwas kleiner und der Modellfehler sinkt. Der Wärmebedarf-Graf rechnet genauso
- Beim Update wird der Lernstand einmal neu berechnet

## 0.30.2
Hausmodell aus der Prüfung des Exports vom 18.10. Das Modell selbst passt zu den Daten: Normheizlast 3,9 kW, an den Tagesmitteln 2–5 % Abweichung. Korrigiert wurden:
- **Ersparnis-Schätzung zeigte 71 % statt 2 %.** Während der 19 Tage Abwesenheit im September war die Heizung aus. Wärmte die Sonne das echte Haus, blieb das simulierte abgesenkte Haus kalt, und der Unterschied wurde als Ersparnis gutgeschrieben. Jetzt bekommen beide Häuser in gasfreien Stunden dieselbe Sonne. Außerdem kann aufsummiert nie mehr gespart werden, als wirklich Heizgas verbraucht wurde
- **Neuberechnung beim Update:** Ältere Stunden, die HeatPilot schon aus eigenen Messwerten gebildet hatte, wurden mit der Langzeitstatistik überschrieben. Damit gingen Warmwasser-Anteil, Anwesenheit und Urlaub verloren. Diese Stunden bleiben jetzt erhalten
- Woche „Gas wetterbereinigt“: Erklärtext präzisiert (je Stunde nachts niedriger, morgens höher)

## 0.30.1
Zeitumstellung (25.10.) geprüft. Gelernt und gespeichert wird in absoluter Zeit (Unix-Sekunden), das Lernen bleibt also unberührt. Drei Anzeigen lagen am Umstellungstag bzw. über die Umstellung hinweg eine Stunde daneben:
- **Tagesgrenzen** (Brennerstarts heute, Tagesbalken): Mitternacht wird jetzt je Kalendertag bestimmt. Der 25-Stunden-Tag zählt also vollständig
- **Warmwasser:** Zapfprofil, Trefferquote und „Nächste Ladung“ lesen die richtige Stunde, auch wenn die Vorhersage über die Umstellung reicht
- **Anwesenheit:** Eine gewohnte Heimkehr (z. B. sonntags 17:00) bleibt 17:00 nach Wanduhr und rutscht nicht auf 16:00

## 0.30.0
Raummodelle aus der Prüfung des Exports vom 18.10. Jeder Punkt wurde mit den echten Daten nachgerechnet und gegengeprüft:
- **Ein einzelner Schritt warf ein Raummodell um.** Alle Parameter starteten mit derselben, viel zu großen Unsicherheit. Im Arbeitszimmer genügte ein Schritt mit kurz offenem Ventil (+0,4 K beim Start des Tagbetriebs): Die Heizwirkung stieg dadurch von 0,02 auf 0,24 und blieb dort. Jetzt hat jeder Parameter eine eigene Startunsicherheit. Das Auskühlen startet beim Wert eines typischen Hauses (≈ 55 h).
- **Seltene Heizschritte galten als Ausreißer.** In selten beheizten Räumen wurde ausgerechnet der informative Heizschritt gekappt. Im Bad lag die Heizwirkung deshalb etwa beim Drittel. Die Ausreißer-Schwelle berücksichtigt jetzt, wie unsicher die Vorhersage für diesen Schritt ist. Auf das Hausmodell wirkt sich das nicht aus, das wurde an den echten Daten nachgerechnet.
- **Gedächtnis der Raummodelle von ~10 Tagen auf ~6 Wochen.** Die Auskühlrate ist eine Gebäudegröße und lässt sich im Herbst nur langsam von der Fremdwärme trennen.
- **Ergebnis:** Kein Raum kühlt mehr rechnerisch unter die Außentemperatur. Räume ohne genug Daten zeigen weiter „lernt noch“ mit Grund: zu wenig Heizbetrieb, ein für Tados kleine Ventilöffnungen unrealistisch hohes Verhältnis von Heizwirkung zu Auskühlen, oder Fremdwärme unter außen.
- Beim Update wird der Lernstand einmal neu berechnet.

## 0.29.1
Nachbesserungen aus der Gegenprüfung von 0.29.0:
- **Vorlauf-Studie:** Mit Hausmodell zählen nur Stunden mindestens 2 K über der Heizgrenze. Darunter sagt das Modell kein Gas voraus, und das Herausrechnen der Fremdwärme hätte das Urteil zu „lohnt“ gekippt
- **Balkengrafen mit lauter Nullen** (Brenner ohne Wärmebedarf, Taktsperre, Ersparnis pro Tag) sind jetzt wirklich sichtbar, mit einem Satz. Bisher wurde die Karte trotzdem ausgeblendet
- **Zertifikat:** Stunden aus der Langzeitstatistik ohne Warmwasser-Angabe zählen bei den Takt-Mehrkosten nicht mehr als Heizgas
- **Ersparnis:** In der Jahres-Hochrechnung zählen Urlaubstage als Tage ohne Ersparnis. Ohne Warmwasser-Signal steht „vom gesamten Gas“ statt „vom Heizgas“
- **Vorheizplan:** Wird ein Raum selbst mit dem höchsten Vorlauf nicht warm, wird er genannt, statt „Modell lernt noch“ anzuzeigen
- „Empfehlung jetzt: lernt noch“ erscheint nur noch mit Speicherfühler
- Texte zur Fremdwärme richtiggestellt: Sie wird wieder hinzugezählt, der Wert entspricht dem Wärmeverlust

## 0.29.0
Die Anzeigen der Übersicht passen jetzt zum Modell. Grundlage war eine Prüfung jeder Kachel, jedes Grafen und des Zertifikats gegen den Code und im Simulator:
- **Ersparnis-Schätzung:** Die Prozentangabe bezog sich auf das gesamte Gas mit Warmwasser. Sie bezieht sich jetzt nur noch auf das Heizgas. Stunden aus der Langzeitstatistik ohne Warmwasser-Angabe zählen nicht mit. In gasfreien Stunden klingt die Absenkung mindestens mit der Trägheit ab: Sonne wärmt das abgesenkte Haus genauso wie das echte. Ist das Hausmodell unsicher, steht der Hinweis „vorläufig“ beim Text.
- **Zertifikat:**
  - Die Mehrkosten durch Takten wurden aus wenigen Wochen aufs Jahr hochgerechnet. Jetzt stehen dort die Kosten im gemessenen Zeitraum („in 40 Tagen“), bis ein volles Jahr vorliegt. Der Warmwasser-Anteil wird nach Energie gerechnet.
  - Steht kein Urteil zur Kesselgröße da, erscheint der Kostenhinweis beim Taktverhalten.
  - „Im Schnitt – Heizstarts“ ist behoben. Ohne Heizstart-Zähler heißt es „Brennerstarts (mit Warmwasser)“. Der angefangene Tag zählt nicht mehr ins Mittel.
  - Fehlt die Wohnfläche, steht der Hinweis darauf bei der Gesamtbewertung. Lädt das Zertifikat nicht, erscheint eine Fehlermeldung.
- **Räume:** Für Räume, die die Leitplanken nicht bestehen, steht „lernt noch“ (mit Grund) statt Zeitkonstante, Aufheizzeit, Vorlauf und Sonne.
  - **Fußbodenräume** zeigten „nicht erreichbar“, obwohl der Vorlauf für 21 °C niedrig war. Ursache: Der Estrich wurde beim Aufheizen als kalt angenommen. Jetzt heizt er im Dauerbetrieb mit, und die Aufheizzeit wird mit der Estrich-Verzögerung berechnet. Das korrigiert auch den Vorheizplan.
  - Liegt der Vorlauf über dem eingestellten Maximum, steht das so da. Ohne Außenfühler steht dabei, dass 5 °C angenommen sind.
- **Warmwasser:** Bei unsicherem Modell sind Bereitschaftsverlust, nächste Ladung und Ersparnis als „vorläufig“ gekennzeichnet und die Modelllinie ist gestrichelt. „Empfehlung jetzt“ zeigt dann „lernt noch“ mit Grund, statt zu verschwinden.
  - Die Texte zum Zapfprofil wurden korrigiert: Trefferquote, „nach etwa 6 Wochen“, große Zapfungen „im Profil nur gedeckelt“.
  - Die Legionellenschaltung erscheint auch, wenn der Regler nur die Uhrzeit liefert.
- **Wärmebedarf des Hauses:** Wie beim Lernen zählen keine Stunden mit Warmwasserladung. Vorher waren Stunden mit bis zu 10 % Ladezeit dabei. Ist das Modell unsicher, ist die Linie gestrichelt.
- **Vorlauf-Studie:** In „Gas je K·h“ ist der Achsabschnitt des Hausmodells herausgerechnet. Bei Fremdwärme wird sie also wieder hinzugezählt, der Wert entspricht dem Wärmeverlust. Sonst sah der höhere Vorlauf schon deshalb teurer aus, weil der Regler ihn bei Kälte fährt. Stunden mit Warmwasser zählen nicht mehr. Im Heizkurven-Hinweis sind der Offset und das Raum-Soll eingerechnet.
- **Woche:**
  - „Gas wetterbereinigt“ rechnet mit plausiblem Hausmodell den Achsabschnitt heraus (Wärmeverlust je Kelvin).
  - Brennerstarts stehen in „Starts je Tag“ statt in „je h je Tag“.
- **Vorheizplan:** Das Gas fürs Heizen berücksichtigt die Fremdwärme.
- **Laufzeit je Heizstart:** Ohne Heizlaufzeit-Zähler wird sie aus Brennerläufen ohne Warmwasser berechnet, in der Kachel und im Grafen.
- **Leitplanken:** Als feste Untergrenzen stehen die eingestellten Temperaturen da. Daneben steht, mit welchen aus Tado gelernten Werten die Ersparnis rechnet. Für Fußbodenräume gibt es einen eigenen Text bei der Prüfung je Raum.
- **Kleinigkeiten:**
  - Belege der Empfehlungen in Prozent mit Komma.
  - Der Komfort-Hinweis fehlte beim Jahreswert der Ersparnis.
  - Die Balkengrafen zeigen bei lauter Nullen einen Satz statt „Noch keine Daten“.
  - Anwesenheit: Bei einer Rast auf der Heimfahrt bleibt die GPS-Ankunftszeit stehen.
  - Raum- und Personennamen werden sicher dargestellt.

## 0.28.0
Korrekturen am Warmwasser aus der Export-Prüfung (jeder Punkt gegengeprüft):
- **Ladekosten wurden nie gelernt**, wenn der Kessel seine Nennleistung nicht als Zahl meldet – die Nennleistung aus den Einstellungen wurde beim Warmwasser nicht verwendet. Folge waren „Modell unplausibel“, keine Empfehlung, Bereitschaftsverlust „–“ und Ersparnis 0. Betraf auch „Brenner ohne Wärmebedarf“ (kWh) und die Ersparnis-Simulation
- **Legionellenschaltung** wird jetzt auch ohne Kesselschalter erkannt: eine Ladung weit über das Soll (mehr als 8 K) zählt als Sonderladung und wird nicht gelernt
- **Gleichzeitig gezapft** (z. B. Wanne beim Ladestart): die Ladung zerfiel bisher in Stücke und lieferte falsche Ladekosten. Nach dem Ladezähler bleibt „lädt“ bestehen, bis der Brenner aus ist; Ladungen mit Zapfung zählen, lernen aber keine Kosten
- Ladung aus dem Temperaturanstieg nur, wenn das Kesselwasser heißer ist als der Speicher (der erste Heizschritt nach einer Ladung galt sonst als Warmwasser)
- **Empfehlung:** seltene, aber regelmäßige Nutzung (z. B. Wanne am Sonntag) verschwand im Mittelwert – jetzt zählt auch, *wie oft* in einer Stunde gezapft wird, und wiederkehrende große Zapfungen. Die Reserve nach zu kalten Zapfungen hebt auch das Minimum an. Die Empfehlung gibt es direkt nach dem Start
- Ladekosten-Mittel nach Zahl der Messungen gewichtet; „noch nicht gemessen“ statt „außerhalb –“ in den Leitplanken
- Beim Update wird der Lernstand einmal neu berechnet

## 0.27.0
Korrekturen an den Raummodellen aus der Export-Prüfung (jeder Punkt gegengeprüft):
- **Wärme kommt über die Pumpe:** bisher zählte Wärme nur, solange der Brenner brannte. Bei taktenden Kesseln läuft die Heizungspumpe aber 3- bis 4-mal so lange und liefert dabei Wärme. Dadurch war die Heizwirkung je Raum zu hoch gelernt – „Vorlauf für 21 °C“ und Aufheizzeiten waren unrealistisch niedrig. Live zeigt die Pumpe jetzt nach ihrer Drehzahl
- **Kein Aufblähen in Aus-Phasen:** lange Zeiten ohne Heizbetrieb machten das Lernen instabil, ein einzelner Heizschritt danach konnte das Modell umwerfen (gerichtetes Vergessen)
- **Sonne kann nicht kühlen:** negative Sonnenwerte werden nicht mehr gelernt; ein Raum kühlt rechnerisch nie unter die Außentemperatur
- **Strengere Leitplanken je Raum:** unplausibles Verhältnis Heizwirkung/Auskühlen, zu wenig gesehener Heizbetrieb, unsichere Zeitkonstante oder Endtemperatur unter außen → keine Empfehlungen und keine Vorlauf-/Komfortaussagen für diesen Raum, bis er genug gelernt hat
- **„Soll nicht erreichbar – Vorlauf am Limit“:** der Höchstwert stammte aus Warmwasser- bzw. Legionellenladungen; jetzt zählt nur der Vorlauf, der wirklich zu den Heizkörpern geht
- **Ersparnis-Schätzung:** Stunden, in denen die Heizung ohnehin aus war, bringen keine Ersparnis mehr; nie negative Ersparnis
- Beim Update wird der Lernstand einmal neu berechnet

## 0.26.0
Korrekturen am Hausmodell aus der Prüfung eines echten Exports (jeder Punkt gegengeprüft):
- **Fremdwärme statt gekappter Grundlast:** Sonne, Personen und Geräte decken einen Teil der Verluste – der gelernte Achsabschnitt ist negativ und wurde bisher auf 0 gesetzt. Heizlast, „Heizlast jetzt“, Zertifikat, Wochenansicht „Abweichung vom Hausmodell“ und die Linie im Wärmebedarf-Grafen lagen dadurch rund 0,8 kW zu hoch. Neue Kachel „Fremdwärme“ mit Heizgrenze
- **Trägheit gemessen:** ein eigenes Modell lernt in gasfreien Nächten, wie schnell das Haus auskühlt. Vorher kam die Trägheit aus der Gasbilanz (Speicher/Wärmeverlust) und war 3- bis 4-mal zu kurz – die Ersparnis-Schätzung hat damit das Auskühlen bei Abwesenheit überschätzt
- **Warmwasser raus aus dem Hausmodell:** jede Stunde mit Ladung bleibt draußen (vorher erst ab 30 % der Stunde – eine typische 15-min-Ladung mit voller Leistung zählte als Heizen)
- **Wochenansicht:** Gas fürs Warmwasser nach Brennerleistung statt nach Zeitanteil aufgeteilt (war rund 3× zu niedrig)
- **Mittige Ableitung:** die Temperaturänderung passt jetzt zeitlich zum Gas der Stunde (vorher eine halbe Stunde versetzt)
- **Heizperiode** über das 24-h-Mittel außen: warme Sommertage mit kühlen Nächten werden nicht mehr gelernt
- Langzeitstatistik: Legionellen- und Aufheizstunden nach ruhigen Tagen galten als Zählersprung, gesunkene Zählerstände wurden mitgezählt
- Beim Update wird der Lernstand einmal neu berechnet. Mit den geprüften Daten: Modellfehler 0,83 → 0,55 kW

## 0.25.4
- **Empfehlungen:** „unnötig früh warm“ kam auch, wenn der Raum einfach noch warm war und Tado das Ventil gar nicht geöffnet hatte (der Zeitplanblock ist nur ein Soll, es floss keine Wärme). Jetzt zählt das nur noch, wenn Tado vor dem Block mit offenem Ventil vorgeheizt hat. Räume, die ohnehin warm sind, bekommen weder Spar- noch Komfort-Hinweise zum Zeitplan. Die alten Hinweise werden zurückgezogen, nicht als „behoben“ gemeldet
- Zertifikat: die Fußzeile lag auf dem Rahmen – sie steht jetzt innerhalb; reicht der Platz nicht, wird der Inhalt enger gesetzt

## 0.25.3
- Zertifikat rein sachlich: bezieht sich nur auf die letzten 12 Monate Messung (keine Werte „seit Einbau“ mehr) und nicht mehr auf Vermietung

## 0.25.2
- Zertifikat: bei zu großem Kessel bzw. sehr kurzen Läufen ein Hinweis auf die **Ineffizienz** – „Mehrkosten durch Takten (Schätzung)“ in € pro Jahr, gerechnet mit Erfahrungswerten von 5–15 % des Heizgases und deutlich als Schätzung gekennzeichnet
- Zertifikat: „Laufzeit je Heizstart“ auch ohne Heizlaufzeit-Zähler des Kessels – aus den aufgezeichneten Brennerläufen der letzten 30 Tage (ohne Warmwasserladungen); „seit Einbau“ notfalls aus Gesamtlaufzeit und allen Starts

## 0.25.1
- Diagnose: die langen Listen „Alle Sensoren“ und „Log“ stehen jetzt am Ende der Seite
- Behoben: der Abschnitt „Anwesenheit“ war seit 0.22 versehentlich in die Log-Karte der Diagnose gerutscht – er steht wieder am Ende des Live-Reiters

## 0.25.0
- **Mehr EMS-ESP-Daten im Modell** (wenn der Kessel sie liefert):
  - Warmwasser-**Ladezähler**: jede Speicherladung wird exakt erkannt statt nur aus dem Temperaturanstieg
  - **Legionellenschaltung** und **Einmalladung** laufen mit, werden aber nicht gelernt (weder Ladekosten noch Zapfprofil); Tag/Uhrzeit der Legionellenschaltung als Kachel
  - **Nächste Ladung**: aus Soll und Einschalt-Hysterese des Kessels (z. B. 55 − 10 = 45 °C) plus gelerntem Auskühlen und Zapfprofil
  - **Heizkurve des Reglers** in „Vorlauf gegen Takten“: +5 K Vorlauf als konkrete Auslegungstemperatur am ES73 (z. B. 60 → 68 °C)
  - Live: **Kesselstatus** (Servicecode mit Klartext, z. B. „0Y – Kessel wärmer als Soll“), **Anlagendruck**, Pumpennachlauf
  - Diagnose: Anlagendruck (Warnung unter 1,0 bar), Wartungsmeldung des Kessels, Fehlercodes der letzten 14 Tage
- **Export „Gelernte Werte“** enthält jetzt auch Selbsttest, rohe EMS-ESP-Werte, gelernte Zeiten, Warmwasser-Auswertung (inkl. nächster Ladung), Vorlauf-Studie, Wochenraster und je Person Gewohnheit, Heimkehr-Kontrolle und Vorhersagegüte – alles zum Gegenprüfen in einer Datei

## 0.24.5
- **EMS-ESP auf Deutsch:** „an“/„aus“ werden jetzt erkannt – vorher galten Brenner, Pumpe usw. beim direkten Lesen als „aus“, sobald EMS-ESP deutsche Werte lieferte
- Warmwasser lädt: wenn der Kessel kein Ladesignal hat, zählt auch die Speicherladepumpe (`dhw_chargepump`) bzw. das 3-Wege-Ventil; die Erkennung über den Temperaturanstieg bleibt zusätzlich aktiv
- Diagnose → Alle Sensoren: Werte, die der Kessel laut EMS-ESP gar nicht kennt, heißen jetzt „Kessel liefert nicht“ statt „fehlt“ – da lässt sich nichts freischalten

## 0.24.4
- „Gas und Außentemperatur“: Marker verschiebbar wie in den anderen Grafen – zeigt Uhrzeit, Außentemperatur und das Gas der Stunde (Balken wird hervorgehoben)

## 0.24.3
- Grafen am Handy: Hinweisfeld steht etwa einen halben Zentimeter höher über dem Finger

## 0.24.2
- Grafen am Handy: Marker mit dem Finger **verschieben** (waagerecht wischen; senkrecht scrollt weiter die Seite). Das Hinweisfeld erscheint links über dem Finger mit etwas Abstand und verschwindet nach 3 s – auch Marker und Punkt; es bleibt nicht mehr hängen

## 0.24.1
- Live: Warmwasser-Graf steht jetzt vor „Außen & innen“

## 0.24.0
- **Heizen** ist jetzt der erste Reiter und öffnet beim Start
- Räume umbenennen: Spalte **Anzeigename** unter Einstellungen → Räume – gilt nur in HeatPilot, in Home Assistant bleibt der Name (z. B. „Wohnzimmer Heizung“ für Siri). Der neue Name gilt überall, auch für bereits gelernte Raummodelle

## 0.23.1
- Handy: Seite scrollt nicht mehr seitlich – Raum-Legende und Legenden brechen um, Grafen und Kacheln passen auch auf schmale Bildschirme (ab 320 px)
- Raumnamen kürzer: „Katzenzimmer Heizung“ erscheint in Legende, Boost und Kacheln als „Katzenzimmer“

## 0.23.0
- Neuer Reiter **Heizen** – Tado bedienen, nur auf Knopfdruck (HeatPilot schaltet weiterhin nie von selbst):
  - **Heiz-Boost:** Räume wählen, Temperatur und Dauer einstellen, Starten – nutzt den **Tado-Timer** (`tado.set_climate_timer`), nach Ablauf gilt in Tado wieder der Zeitplan. „Zeitplan“ beendet ihn sofort
  - **Raumkacheln** farbig nach Soll: Ist, Ventil, Feuchte, Soll −/+ und Zeitplan / Manuell / Aus, Restzeit eines laufenden Timers
  - Erlaubt sind nur Tado-Timer, Soll und Betriebsart auf die gewählten Räume; alles andere (auch EMS-ESP) bleibt im Code gesperrt
- Handy: Reiterleiste wischbar statt über den Rand

## 0.22.0
- Live: **alle Räume gemeinsam** in drei Grafen – Raumtemperatur, Luftfeuchte und Heizbedarf (Ventile), eine Farbe je Raum; Räume per Antippen aus- und einblenden (bleibt gemerkt). Die Einzelgrafen je Raum stehen aufklappbar darunter
- Live: neuer Graf **Gas und Außentemperatur** – Gas je Stunde als Balken, Außentemperatur als Linie
- Kurven ruhiger und schärfer: Messwerte werden auf die Bildschirmbreite gemittelt und weich gezeichnet (keine Treppen aus 0,1-K-Sprüngen mehr), dünnere Linien, höhere Grafen, Lücken (z. B. Neustart) werden nicht überbrückt

## 0.21.1
- Live und alle anderen Ansichten: statt „The string did not match the expected pattern“ (HA-App und Browser auf iPhone/iPad, wenn die Antwort kein gültiges JSON war) steht jetzt die Ursache da – z. B. „Add-on antwortet nicht (HTTP 502) – startet es gerade neu?“ oder der Fehler aus dem Add-on. Live versucht es nach 15 s selbst erneut
- Add-on: Fehler einer Abfrage kommen als lesbare Meldung zurück und stehen mit Ursache im Protokoll; ungültige Zahlen (NaN, unendlich) werden zu „kein Wert“, statt die ganze Antwort unlesbar zu machen

## 0.21.0
- **Die Woche im Blick** (Übersicht): Wärmekarte Montag bis Sonntag × Stunde für das ganze Haus, nicht nur fürs Warmwasser – umschaltbar: Gas gesamt, Gas fürs Heizen, Gas für Warmwasser, **Gas wetterbereinigt** (W je K innen–außen, damit eine kalte Woche nicht wie ein „teurer Wochentag“ aussieht), **Abweichung vom Hausmodell** (zeigt, welche wiederkehrenden Zeiten das Modell noch nicht erklärt), Brennerstarts, jemand zu Hause, Tado-Soll und Ventile (auch je Raum). Summe bzw. Mittel je Tag, Klartext zu Spitzen, stärkstem Wochentag und Wochenende; Zeitraum 4 Wochen bis 1 Jahr, Urlaub zählt nicht
- **Anwesenheit im Live-Tab:** je Person die Entfernung im Verlauf (12 h bis 7 Tage, zu Hause hinterlegt), wie HeatPilot die Lage gerade deutet (zu Hause · Heimfahrt erkannt · kommt näher · entfernt sich · steht), erwartete Ankunft mit Quelle, die gelernte Gewohnheit als Wochenraster und eine **Heimkehr-Kontrolle**: was 60, 30 und 15 min vor jeder tatsächlichen Ankunft erwartet wurde und wie weit das daneben lag. Nur Entfernungen, keine Koordinaten
- Übersicht „Anwesenheit“: Status zeigt die Deutung (z. B. „kommt näher (35 km/h)“) statt nur „unterwegs“

## 0.20.2
- Warmwasser „Wann gezapft wird“: Umschalter **Typischer Tag / Woche**. Die Woche zeigt als Wärmekarte die Vorhersage je Wochentag und Stunde, so wie HeatPilot sie zum Planen nutzt, und wie stark der Wochentag schon zählt (wächst mit jeder gelernten Woche, höchstens 70 %)

## 0.20.1
- Live: Luftfeuchte je Raum – im Kopf jeder Raumkarte, als gepunktete Linie im Raum-Grafen (rechte Skala) und als Kachel „Luftfeuchte Ø“ mit trockenstem und feuchtestem Raum (ab 65 % Hinweis „lüften“)

## 0.20.0
- **Sonne als Wärmequelle je Raum:** Sonnenstand wird aus Standort und Uhrzeit berechnet, die Bewölkung kommt aus der Wetter-Integration. Jeder Raum lernt selbst, wie stark und aus welcher Richtung (Ost/Süd/West) die Sonne ihn heizt – Räume ohne Sonnenfenster lernen „kaum Sonne“. Neue Spalte „Sonne“ in der Raumtabelle; bestehende Raummodelle werden erweitert, nicht verworfen
- **Vorlauf gegen Takten:** HeatPilot misst an den eigenen Heizstunden (gleiche Außentemperatur, nur Beharrung, ohne Warmwasser), ob ein höherer Vorlauf weniger Starts und weniger Gas je Grad bringt – oder durch warmen Rücklauf Verschwendung ist. Mit klarem Urteil, Tabelle je Außentemperatur und Versuchsvorschlag, wenn die Daten nicht reichen. Nur Beobachtung
- Beim Update wird der Lernstand einmal neu berechnet (Sonne in der Historie)

## 0.19.0
- Zertifikat: **HeatPilot-Gesamtbewertung** – alles auf einen Nenner: 0–100 Punkte und Klasse A+ bis H aus Gebäude (40 %), Kesselgröße (25 %), Taktverhalten (20 %) und Warmwasser (15 %). Erscheint erst, wenn das Gebäude und mindestens zwei weitere Bereiche bewertet sind. Im PDF, in der Druckansicht und in der Übersicht

## 0.18.4
- Zertifikat: neue **Druckansicht** in derselben Seite (auch in der Home-Assistant-App). Über „Drucken / als PDF sichern“ erzeugt das Gerät selbst ein PDF – z. B. unter iOS zum Weitergeben an WhatsApp, wo die direkt erzeugte Datei beim Teilen leer ankam (die Datei selbst ist laut qpdf-Prüfung fehlerfrei)

## 0.18.3
- Zertifikat: Die Seite lädt das PDF erst und prüft es, bevor es gespeichert oder angezeigt wird. Eine Fehlerantwort landet nicht mehr als „leeres PDF“ auf dem Gerät, sondern erscheint als Meldung unter den Knöpfen; Fehler beim Erstellen stehen mit Details im Log. Zusätzlich ein direkter Link als Ausweichweg

## 0.18.2
- Oberfläche: Kacheln ohne Wert und Karten ohne Daten (z. B. leere Diagramme, Empfehlungen, Vorheizplan, Personen) werden ausgeblendet und erscheinen von selbst, sobald Daten da sind – auch im Reiter Live
- Hauswerte (Wärmeverlust, Heizlast, Trägheit) erscheinen erst, wenn das Hausmodell plausibel ist

## 0.18.1
- Empfehlungen für Tado werten Zeitpläne mit „aus“-Blöcken aus: „aus“ zählt als Absenkung (Frostschutz 5 °C), das Einschalten (z. B. 16:00) als Zeitplanwechsel und das Anheben bei Heimkehr als Geofencing – vorher fehlten genau diese Wechsel. Komfort-Sollwerte werden ohne „aus“-Zeiten bestimmt

## 0.18.0
- **Warmwasserladung ohne Ladesignal erkennen:** Meldet der Kessel „Warmwasser lädt“ nicht (oder nie), erkennt HeatPilot die Ladung am schnellen Anstieg der Speichertemperatur bei laufendem Brenner. Vorher wurden Ladungen als „Auskühlen“ gelernt und Ladekosten nie bestimmt
- Warmwasser-Auskühlen wird über ruhige 30-min-Abschnitte gelernt statt über einzelne Messschritte – bei 1–2-min-Abtastung und 0,1 K Fühlerauflösung war das zu verrauscht
- Tado-Räume auf „aus“ zählen beim Lernen der Zeiten als Absenkung (Frostschutz 5 °C) statt als „kein Soll“
- Auswertungen rechnen mit der Zeit statt mit „12 Messpunkte = 1 Stunde“ – stimmt jetzt bei jedem Abtastintervall
- Historie neu einlesen ersetzt die gespeicherten Messwerte des Zeitraums (keine zwei Raster nebeneinander, keine doppelten Brennerereignisse)
- **Diagnose → Alle Sensoren:** Tabelle mit Bereich, Zweck, Sensor/Quelle (HA oder EMS-ESP), Name in HA, aktuellem Wert, Stand und Zustand (ok, fehlt, veraltet, nicht gefunden); filterbar, optional mit allen nicht verwendeten EMS-ESP-Werten
- Export kompakt: Spaltenformat, gerundet, Messwerte auf 5 min verdichtet (14 Tage ≈ 1–3 MB statt bis zu 18 MB); Größe wird vorab aus den Daten geschätzt
- Beim Update wird der Lernstand einmal neu berechnet

## 0.17.2
- Warmwasser „Wann gezapft wird“: seltene große Zapfungen (z. B. Badewanne alle ein, zwei Wochen) überdecken das übliche Profil nicht mehr – sie zählen nur gedeckelt und stehen als Liste unter der Grafik (letzte 60 Tage). Erst nach ~2 Wochen je Tagesstunde wird etwas als Ausreißer eingestuft
- Live: eigene Anzeige „Heizungspumpe“ (an/aus und Modulation in %), Pumpe im Brenner-Grafen; Hinweis, wenn der Wert fehlt
- Zertifikat: ungültige Zahlen (NaN aus einem entgleisten Modell) können das PDF nicht mehr unlesbar machen; zusätzlich „Anzeigen“ zum Öffnen im Browser
- Beim Update wird der Lernstand einmal neu berechnet (Zapfprofil)

## 0.17.1
- Behoben: Das Warmwasser-Modell lernte steigende Speichertemperatur ohne Ladesignal (Fühler zieht nach der Ladung nach, Ladesignal fehlt) als „negatives Auskühlen“ – das verbog die Kurve und erzeugte Ausreißer. Jetzt nur echtes Auskühlen, erst 30 min nach Ladeende
- Grafik „Wärmebedarf des Hauses“: standardmäßig Tagesmittel der letzten 12 Monate (Energiesignatur), umschaltbar auf Stunden; einzelne Stunden streuen stark, weil der Kessel taktet. Stunden mit Warmwasserladung zählen nicht
- Grafik „Was Warmhalten kostet“: Skala nach dem Großteil der Messungen, einzelne Ausreißer-Punkte quetschen die Linie nicht mehr an den Rand (werden gezählt); Linie nur im gemessenen Bereich
- Beim Update wird der Lernstand einmal neu berechnet, damit das falsch gelernte Warmwasser-Modell verschwindet

## 0.17.0
- **Gelernte Werte exportieren** (Reiter Diagnose): alle Modelle in Klartext mit Gütemaß (Fehler, gekappte/verworfene Punkte, plausibel ja/nein), Lernkurve, alle Stundenwerte und die Messwerte der letzten 7/14/30 Tage – zum Nachrechnen, ob ein Modell etwas falsch verstanden hat; ohne GPS-Koordinaten
- Warmwasser „Was Warmhalten kostet“: zeigt jetzt die gemessenen Auskühl-Werte (Punkte, letzte 14 Tage) gegen das gelernte Modell (Linie) – sichtbar, ob das Modell passt. Bisher zeigte die Grafik 0 W, solange die Ladekosten noch nicht gelernt waren

## 0.16.3
- Einstellungen werden zusätzlich als `heatpilot-einstellungen.json` im Add-on-Konfigurationsordner gesichert (`/addon_configs/<slug>/`, per Samba erreichbar) und automatisch zurückgeholt, falls sie in `/data` fehlen
- Während HeatPilot nach einem Update die Historie neu einliest, zeigen Übersicht und Einstellungen das klar an („Deine Einstellungen sind gespeichert“) statt nur „Startet“

## 0.16.2
- Tado-Räume: Heizleistung/Ventil wird auch bei deutschen (oder anderen) Entitätsnamen erkannt, z. B. `sensor.kuche_heizleistung` – über den Übersetzungsschlüssel der Tado-Integration, den Namen oder als einziger %-Sensor am Thermostat
- Werden die Sensoren eines Raums geändert oder ein Raum neu gewählt, liest HeatPilot die Historie automatisch neu ein und lernt neu – sonst fehlten diesem Raum die Werte der Vergangenheit

## 0.16.1
- Personen: Fahrzeuge (oder Geräte), die als Person angelegt sind, werden erkannt – Gerät, aber kein Home-Assistant-Benutzer – und nicht automatisch gewählt; Hinweis in der Tabelle
- Räume: Spalte „Quelle“ (Integration) mit Hinweis bei Nicht-Tado-Einträgen, damit sich Klimaanlagen von Fahrzeugen oder Heizkreise leicht abwählen lassen

## 0.16.0
- Einstellungen: neuer Bereich **Personen** – wer für die Anwesenheit zählt, mit Hinweis auf Dummies ohne Gerät; automatisch werden nur Personen mit Gerät gewählt
- Nach geänderter Personenauswahl wird die Anwesenheit in den gespeicherten Daten neu gezählt
- Behoben: abgewählte Räume und Personen flossen über die gespeicherten Daten weiter in Empfehlungen und das Lernen der Zeiten ein

## 0.15.0
- Ersparnis-Schätzung prüft den Komfort **je Raum**: jeder Raum kühlt und heizt nach seinem Modell (höchstens volles Ventil und maximaler Vorlauf), vorgeheizt wird so früh, wie der langsamste Raum braucht; käme ein Raum nicht mehr hoch, wird nicht abgesenkt. Übersicht zeigt geprüfte Räume und zu kalte Stunden je Raum
- EMS-ESP: neben Kessel und Regler werden alle weiteren Geräte gelesen, die EMS-ESP kennt (Mischer, Solar, Sensoren …); Test und Selbsttest zeigen, was ankommt und ob Nennleistung/kleinste Leistung fehlen

## 0.14.0
- **Ausreißer werden nicht gelernt:**
  - Gaszähler: Sprünge/Nachträge (mehr Gas, als der Brenner in der Stunde verbrennen konnte, bzw. ein Vielfaches der Vorwoche) und verpasste Zählungen (Brenner lief, Zähler stand) werden nicht gelernt; Nachträge zählen weiter in Verbrauch und Kosten
  - Messwerte außerhalb physikalischer Grenzen (z. B. EMS-Platzhalter 3276,7) und einzelne Temperaturspitzen werden verworfen; defekter Außenfühler (ab drei Fühlern) wird ignoriert
  - Lernen: stark abweichende Punkte zählen nur begrenzt, grobe Ausreißer gar nicht
  - Übersicht, Selbsttest und Log zeigen, was ignoriert wurde
- Behoben: Der Gasverbrauch je Stunde ließ die letzten 5 Minuten jeder Stunde weg (rund 8 % zu wenig) – Hausmodell und Heizlast waren dadurch etwas zu niedrig
- Beim Update wird der Lernstand einmal mit dem neuen Schutz neu berechnet; „Historie neu einlesen“ lernt jetzt ebenfalls vollständig neu

## 0.13.0
- Neuer Reiter **Live**: Anzeigen und Grafen für Kessel, Brenner, Warmwasser, außen/innen und jeden Raum (3–24 h, aktualisiert alle 30 s)
- **Hydraulischer Abgleich:** Empfehlung je Raum aus den gelernten Raummodellen und der Ventilöffnung – Voreinstellung eine Stufe auf (zu wenig Heizwasser) oder zu (zu viel)
- **Zeiten und Temperaturen lernen:** Nachtzeiten, Nacht- und Abwesenheits-Soll aus Tado (letzte 4 Wochen); Einstellungen sind Startwerte, Temperaturen nie kälter als eingestellt; abschaltbar
- Feld „Empfehlungen“ umfasst jetzt Tado und Ventile

## 0.12.0
- Zertifikat über Haus & Heizung als PDF (Übersicht → „PDF herunterladen“): Gebäude mit Heizlast und Energieklasse, Kesselgröße gegen Heizlast, Takten, Warmwasser, Verbrauch, Urteil und Stempel „GEMESSEN“/„VORLÄUFIG“ – ohne Namen, Adressen oder Standortdaten
- Neue Einstellungen „Haus & Kessel“: Wohnfläche, Nennleistung und kleinste Leistung des Kessels
- PDF wird ohne zusätzliche Bibliothek erzeugt

## 0.11.1
- Behoben: Add-on startete auf Home Assistant OS nicht („auth_invalid“, danach Abbruch nach 60 s). Start jetzt über `run.sh` mit `with-contenv`, damit der Zugangsschlüssel (`SUPERVISOR_TOKEN`) sicher ankommt; notfalls wird er aus der s6-Umgebungsdatei gelesen
- Keine Zeitgrenze mehr beim Verbinden: Oberfläche und Diagnose laufen weiter, das Add-on versucht es erneut; Grund steht oben auf der Seite und im Selbsttest
- Log und Diagnose-Datei zeigen, ob ein Schlüssel vorhanden ist (nur ja/nein, Länge, Quelle – nie den Schlüssel)

## 0.11.0
- Empfehlungen für Tado je Raum: Zeitplan/Frühstart (Frühstart je Raum am Ventil erkannt), Geofencing (Vorheiz-Einstellung Eco ↔ Komfort, Abwesenheitstemperatur), Soll nicht erreichbar – mit Beleg, Leitplanken und „behoben“-Verfolgung
- Neues Feld „Empfehlungen für Tado“ in der Übersicht, Sensor `sensor.heatpilot_tado_empfehlungen`

## 0.10.2
- Seitenleiste: Symbol `mdi:fire` (Home Assistant erlaubt dort nur Material-Design-Icons, keine eigenen Bilder)

## 0.10.1
- Logo: Flamme aus Knoten – `icon.png` und `logo.png` für Home Assistant, Symbol im Kopf der HeatPilot-Seite und als Browser-Symbol, Vorlage als SVG unter `assets/`

## 0.10.0
- Einrichtung ausschließlich über die Weboberfläche: keine YAML-Optionen mehr im Add-on (Reiter „Konfiguration“ entfällt); Werte aus `options.json` älterer Versionen werden weiter übernommen
- Doku ohne YAML-Beispiele, beschreibt die Oberfläche

## 0.9.0
- Diagnose: Reiter „Diagnose“ mit laufendem Selbsttest, Log-Ansicht (filterbar) und Diagnose-Datei zum Weitergeben (ohne GPS-Koordinaten und Zugangsdaten)
- Vollständiges Log: Ringpuffer plus rotierende Datei unter `/addon_configs/<slug>/logs/` (Samba/File-Editor); Zustandswechsel werden protokolliert; optional ausführliches Log je Takt
- Behoben: Datenimport legte vor Beginn der Historie leere Messpunkte an
- Behoben: Standort des Zuhauses stand im Log „Gefunden: …“

## 0.8.0
- Einstellungen komplett in der Weboberfläche: Reiter „Einstellungen“ mit Entitäten-Auswahl (Suche), Raumtabelle, Urlauben, Gas/Kosten, Komfort, Warmwasser, Zuordnungen und Erweitert
- Vorschläge aus der automatischen Erkennung vorausgefüllt; bei Erstinstallation öffnet sich die Seite direkt in den Einstellungen
- Prüfung aller Eingaben mit verständlichen Fehlermeldungen; Speichern wirkt sofort ohne Neustart (Lernstand bleibt)
- EMS-ESP-Verbindungstest, „Historie neu einlesen“
- Einstellungen in `/data/settings.json`, Vorrang vor den YAML-Optionen

## 0.7.2
- Urlaubsrückkehr per GPS nur bei sicherer Heimfahrt: ≥ 30 min ununterbrochen näher, ≥ 15 km und 10 % der Strecke, Schnitt ≥ 20 km/h; Rast/kleine Umwege erlaubt, Kehrtwende oder 45 min ohne Fortschritt heben auf; Ankunft aus Durchschnittstempo der Heimfahrt

## 0.7.1
- Urlaubsrückkehr: schnelle GPS-Annäherung (≥ 20 km/h) schlägt das geplante Ende, auch bei früherer/späterer Rückkehr; geplantes Ende mit Uhrzeit wird genau genommen, nur Datum = `vacation_arrival_time`
- Urlaub endet automatisch, sobald jemand 10 min zu Hause ist (bleibt über Neustarts gespeichert); ohne Rückkehr bis zu 3 Tage nach Plan-Ende aktiv
- Im Urlaub wird die GPS-Position weiter verfolgt, nur Gewohnheiten pausieren

## 0.7.0
- Vorheizplan berücksichtigt, dass Warmwasser und Heizen sich die Therme teilen: erst Speicher laden, direkt danach Räume heizen, gemeinsamer früherer Start plus Puffer; „zu spät“ wird mit Minuten ausgewiesen
- Speicher-Auskühlen bis zum Planstart und Ladedauer aus dem gelernten Modell (vorsichtige 40 K/h, solange das Modell noch lernt)
- Ersparnis-Rechnung: während Warmwasserladung keine Heizleistung für die Räume

## 0.6.0
- Fußbodenheizung ohne Stellventil (`floor_heating_rooms`): zweiter, träger Wärmeeingang im Raummodell, Heizkörper als Boost
- Urlaubsmodus (`vacations`, `vacation_entity`): Gewohnheiten (Anwesenheit, Zapfprofil, Raummodelle) pausieren, Physik lernt weiter, Urlaub zählt nicht zur Ersparnis, Urlaubsende = Ankunft
- Datenbank: Urlaubs-Kennzeichen in Abtast- und Stundenwerten (automatische Migration)
- Neue oder umgestellte Raummodelle lernen sofort aus der gespeicherten Historie

## 0.5.0
- Leitplanken (`guards.py`): Plausibilitätsgrenzen für alle Modelle, keine Empfehlung bei unsicheren/jungen Modellen
- Ersparnis-Rechnung Heizen: realistisches Wiederaufheizen mit begrenzter Brennerleistung, rechtzeitiges Vorheizen, Zählung zu kalter Stunden – vorher heizte die Rechnung sofort wieder auf und schönte die Ersparnis
- Warmwasser: gedeckelte Selbstkorrektur der Reserve nach zu kalten Zapfungen
- Oberfläche: Feld „Leitplanken“ mit Modellstatus und Komfort-Kontrolle

## 0.4.0
- Warmwasser lernen: Auskühlen/Bereitschaftsverlust je Temperatur, Ladekosten je Kelvin (kalter vs. warmer Start), Zapfprofil (Tag + Woche), Nachladegeschwindigkeit
- Warmwasser-Empfehlung nach Anwesenheit, Ankunft und erwarteter Zapfung; Strategie läuft im Schatten mit (Ersparnis, „zu kalt“-Zähler)
- Neue Optionen `dhw_min_temp`, `dhw_comfort_temp`, `dhw_max_temp`; neue Sensoren und Oberflächenbereich „Warmwasser“

## 0.3.1
- Gaszähler am EMS-ESP-Zähleingang (m³) unterstützt; Dezimalkomma wird verstanden
- Fehlt der eingestellte Gaszähler, wird gewarnt und automatisch gesucht
- Optionaler Sensor für die Heizungsanforderung (`demand_sensor`) wird aufgezeichnet; Zähler für Tag/Nacht-Wechsel pro Tag
- Historie beim ersten Start bis 365 Tage einstellbar (Vorgabe 60)

## 0.3.0
- EMS-ESP-Entitäten mit langen Namen (Standard in HA) werden erkannt, auch mit Präfix
- EMS-ESP-Adresse als Option (`emsesp_host`); nur lesend
- Harte Schreibsperre: Add-on darf nur `sensor.heatpilot_*` setzen
- Regler-Betriebsart (Tag/Nacht) als Heizfreigabe; neue Zähler: Startverzögerung bis zur Freigabe, Sperrzeit
- Zusätzlich erfasst: Raum-Soll und Remote-Temperatur am Regler, Pumpenmodulation, Flammenstrom, Speichertemperatur

## 0.2.0
- Räume, Außenfühler (mehrere, Minimum) und Gasabrechnung (Brennwert, Zustandszahl, Arbeits- und Grundpreis) konfigurierbar
- Optional alle Werte direkt von EMS-ESP lesen (`emsesp_host`, nur lesen)
- Regler-Werte (ES73/RC35: berechnete Vorlauftemperatur), „Heizen abschalten“, Zähler der Therme
- Wärmebedarf aus Tado-Soll statt Ventilstellung; ereignisgenaue Zähler für Brenner-Nachlauf ohne Bedarf und Wartezeit durch Taktsperre
- Starts und Laufzeit je Heizstart aus den Zählern der Therme, inkl. Wert seit Einbau
- Gaskosten; Jahreswerte nur noch bei vollem Datenjahr (keine verzerrte Hochrechnung)

## 0.1.0
- Erste Version: Beobachten und Lernen (Haus-, Raum-, Anwesenheitsmodell), Datenübernahme aus HA, Weboberfläche, Sensoren
