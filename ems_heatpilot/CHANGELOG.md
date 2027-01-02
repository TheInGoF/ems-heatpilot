# Änderungen

Kurzfassung der letzten Versionen. Ausführlich: CHANGELOG.md im Repository.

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

## 0.77.2
- Behoben: Kessel heizte nach dem Wiedereinschalten minutenlang mit 90 °C und voller Leistung – HeatPilot hielt das für eine Warmwasser-Ladung, jetzt senkt er sofort
- Behoben: Ventilgeführte Räume (z. B. Flur mit Shelly) – Ventil stand bei kaltem Kessel weit offen und beim Heizen fast zu; jetzt öffnet es, wenn Wärme kommt
- Behoben: Warnungen „Sensor nicht gesetzt: HTTP 400“, wenn ein Thermostat keine Temperatur meldet

## 0.77.1
- Diagnose: neues Diagnose-Paket als ZIP – alles in einzelnen Dateien, passt in jeden Chat (wird nur gezielt gelesen)
- Diagnose: neuer Kurzbericht (kleine Textdatei, höchstens 80 kB) zum Hochladen in einen Chat – Fehler, Kessel, Protokolle, Log und Verlauf

## 0.77.0
- Heizsperre: „Heizen ist abgeschaltet“ steht jetzt rot oben auf jeder Seite, mit Ursache, Abhilfe und Knopf „Heizen einschalten“
- Knopf „Heizen einschalten“ auch in der Kessel-Zeile (Übersicht → Status) und in „Bereit für die Steuerung?“
- Meldung aufs Handy, wenn „Heizen abschalten“ angeht (mit Herkunft) und wenn es wieder aus ist
- Kessel-Störung, „Kessel heizt nicht“ und Wassermangel stehen ebenfalls rot oben
- Meldungen: Warnungen orange, Hinweise grau – passend zur Wirkung

## 0.76.3
- Live: neue Kachel Gaszähler mit aktuellem Stand und dem Verbrauch seit Mitternacht (m³ und kWh)

## 0.76.2
- Boost: Temperatur mit Komma steht in einer Zeile, das Feld springt nicht mehr

## 0.76.1
- Behoben: Add-on stand mit „Live-Daten nicht ermittelbar“, wenn ein Raumregler-Thermostat keine Temperatur meldete

## 0.76.0
- Störungen des Kessels werden mit Code, Uhrzeit und Anlagendruck festgehalten und ans Handy gemeldet
- Anlagendruck: Warnung unter 1,0 bar, Meldung bei stetigem Druckverlust, Nachfüllen wird erkannt
- Meldung, wenn der Kessel das Vorlauf-Soll 15 min nicht annimmt (heizt nicht)
- Diagnose: Druckverlauf je Stunde neben Pumpe, Brenner, Warmwasser, Außentemperatur und Fußboden
- Pumpe und Warmwasser-Zapfung werden aufgezeichnet
- Behoben: Log lief mit Minutenzeilen zum Vorlauf-Soll voll

## 0.75.4
- Boost, Soll und Betriebsart gehen sofort ans Thermostat, nicht erst mit dem nächsten Takt (bis 5 min)

## 0.75.3
- Karte: Soll −/+ im Pop-up der Raumkachel funktioniert („Keine Antwort von HeatPilot“ behoben)
- Karte: Befehle für viele Räume passen in den Helfer (HeatPilot Card ab 0.8.2)

## 0.75.2
- Fußboden mit RTL-Ventil hält am Soll den Heizbetrieb nicht mehr an – das Ventil macht selbst dicht

## 0.75.1
- „Ventil schließt nicht“ vergleicht mit den anderen Räumen – keine Fehlalarme durch Nachbarwärme und Kochen
- Hinweise mit Gruppe: die Karte blendet z. B. Ventile je Dashboard aus

## 0.75.0
- Schimmelschutz: zu feuchte Räume nachts und bei Abwesenheit nur 1 K absenken (Grenze nach Außentemperatur)
- Neuer Sensor `sensor.heatpilot_hinweise` für die Karte „HeatPilot Hinweise“ – Lüften ohne Handy-Meldung

## 0.74.2
- Weniger Takten: 5-min-Sperre nur bei reichender Abnahme oder angehobenem Soll, 45 min bei sehr kurzen Läufen
- Tado „aus“ von selbst: HeatPilot stellt nach 30 min still den Wunsch wieder her
- Raum über HeatPilot aus: kein Vorlauf mehr dafür

## 0.74.1
- Desinfektion als Taster: nur einschalten, Schalter nicht mehr prüfen oder ausschalten
- Ob sie gelungen ist, zeigt nur noch der Speicher

## 0.74.0
- Vorheizen: lernt nicht aus Boost/Eingriffen, Soll nie unter einem noch kalten Raum
- „Anwesend“/„Tag“ nachts bis zum Nachtende
- Ventilräume: über dem Soll zu, Schritte ab 5 %, fordern nur unter Soll Wärme an
- Neuer Raum ohne Raummodell: mindestens 45 °C Vorlauf
- 30-s-Werte mit Betriebsart; Warmwasser springt nach Neustart nicht mehr

## 0.73.5
- Ventilräume auf der Kachel wie alle anderen
- „Zeitplan“/„Ausschalten“ zählen nach HeatPilots Betriebsart

## 0.73.4
- Fix: Shelly-Ventil hing in der 60-min-Wartezeit (verzögerte Rückmeldung)

## 0.73.3
- Fix: „Zeitplan“ beendet auch alte Boosts, HeatPilot übernimmt wieder
- Fix: eigene Boosts in Boost-Anzeige und Karte sichtbar

## 0.73.2
- Fix: Übersicht → Räume passt aufs Handy

## 0.73.1
- Fix: gewählte Betriebsart sofort am Knopf sichtbar

## 0.73.0
- Eigenes Climate je Raum: Zeitplan, Manuell, Aus, Boost
- Thermostat nur noch Einrichtung; Tado nur Temperaturen
- Kachelfarben nach Soll; Karte 0.6.0 mit eigenem Raum-Dialog

## 0.72.0
- Nachts keine Meldungen, morgens nur, was noch gilt
- Shelly-Thermostate: nur Ventil, nie Soll oder Betriebsart

## 0.71.0
- Stufe 3: keine Betriebsart mehr ans Thermostat
- Eigene Betriebsarten für ventilgeführte Räume (Aus, Manuell, Boost, Zeitplan)
- Tado bleibt auf manuell, „Automatik“ = HeatPilots Plan
- Knopf „Tag“: Nacht sofort beenden
- Knöpfe „nur jetzt“ werden nicht gelernt

## 0.70.0
- Raum wird nicht warm: erst Deckel weg, dann Abgleich, zuletzt Vorlauf
- Ventile: gelernte Wirkungsgrenze für den PID
- Meldung „Ventil schließt nicht“

## 0.69.0
- Fahrt zur Unzeit Richtung Zuhause: erst bestätigte Heimfahrt zählt

## 0.68.0
- Warmwasser nachts fertig 5 min vor dem Heizstart
- Ladedauer ab aktueller Speichertemperatur
- Fix: keine Kessel-Pause mehr durch Warmwasser-Ladung
- Fix: Soll nach Thermostat-Ausfall erneut geschrieben
- 30-s-Werte mit Anwesenheit je Person
- Fehlerbericht ohne Daten je Person

## 0.67.1
- Fix: Menü der Übersicht überlappte in der Seitenleiste
- Lange Kacheltitel brechen um

## 0.67.0
- Übersicht → Gewohnheiten: schlafend / wach / abwesend je Wochentag
- „Strom & Aktivität“ heißt „Gewohnheiten erkennen“
- Fix: Gruppen im Sensor-Eimer wählbar

## 0.66.0
- Einstellungen: nur Kacheln, Klick öffnet Unterseite
- Experte als Kacheln statt Aufklapper
- Strom & Aktivität als eigene Kachel unter Haus

## 0.65.1
- Fix: Lampen und Mediaplayer im Sensor-Eimer wählbar

## 0.65.0
- Räume, die keine sind, dauerhaft ausblenden

## 0.64.0
- Ersparnis: Stunden weniger geheizt als fester Zeitplan
- Vergleich mit früher je Gradtag, Zeitraum wählbar

## 0.63.0
- Sensor-Eimer: Lampen, Bewegungsmelder für die Nachtzeiten
- Licht nachts kurz an weckt nicht
- Aufwachzeit mit Sicherheitsangabe

## 0.62.0
- Nur jetzt: Nacht, Anwesend, Abwesend fürs ganze Haus
- Endet von selbst am nächsten Schaltpunkt
- Neue Karte heatpilot-mode-card (HACS)
- Fix: Raumkacheln im Reiter Heizen

## 0.61.0
- Kessel und Haus auf einen Blick als Gerätekarten

## 0.60.0
- Räume als Kacheln mit Qualitätsanzeige
- Klick öffnet die Raumansicht mit Gerätekarten
- tado: Hinweis „indirekte Regelung, träge“

## 0.59.2
- Anonymisierter Fehlerbericht zum Herunterladen
- Knopf „Fehler auf GitHub melden“ mit Datenschutz-Rückfrage
- Volle Daten eingeklappt mit Warnung

## 0.59.1
- Klimaanlagen werden nicht mehr als Raum vorgeschlagen

## 0.59.0
- Kein Rückfall-Vorlauf mehr
- Wächter meldet nur noch, schreibt nichts
- Wächter-Automation bitte neu kopieren
- Doku: Notfallanleitung Drehschalter

## 0.58.1
- Doku: was unterstützt wird, Thermostatstufen
- Doku: externe Regler wie ES73 vorher abbauen

## 0.58.0
- Einstellungen: drei Kacheln Räume, Kessel, Haus
- Seltenes unter „Experte“ am Seitenende
- Diagnose jetzt im Reiter Live
- Einheitliche Schriftgrößen und Karten
- Übersicht: Räume als Balken, Kessel als Kacheln
- Modelle jetzt unter Live → Diagnose

## 0.57.1
- Räume warten: Antipendelzeit 5 statt 10 min

## 0.57.0
- Warmwasser-Ladung löst keine Pause mehr aus
- 30-s-Protokoll: Spalte „hp_geschrieben“

## 0.56.9
- Vorheizen: alle Räume beginnen gemeinsam
- Vorheizen nie kürzer als das Raummodell

## 0.56.8
- Desinfektion: Kessel in Ruhe lassen, bis sein Vorlauf-Soll wieder niedrig ist
- Kurzes Changelog für Home Assistant

## 0.56.7
- Taster-Erkennung wieder entfernt

## 0.56.5
- Desinfektion: kein Vorlauf-Schreiben mehr während der Ladung

## 0.56.4
- Einstellungen → Erweitert: „Karten für Home Assistant“ mit YAML
- Karten senden nur Boost, Zeitplan, Aus

## 0.56.3
- Raum-Sensoren heißen nach dem Raum

## 0.56.2
- Raum-Sensoren vollständig für die Kacheln

## 0.56.1
- Übersicht: Wetter jetzt wie eine Wetter-Karte

## 0.56.0
- Sensoren und Befehls-Helfer für die HeatPilot-Karten (HACS)

## 0.55.2
- Übersicht: Wetter 24 h als Stundenbalken

## 0.55.1
- Wächter-Automation als YAML zum Kopieren

## 0.55.0
- Übersicht neu: Jetzt · Nächste 24 Stunden · Modelle

## 0.54.0
- Wind im Raummodell: Auskühlen je Raum mit Wind gelernt

## 0.53.0
- Raummodell lernt die Form des Heizkörpers
