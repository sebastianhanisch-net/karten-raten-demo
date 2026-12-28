# Karten raten: warum nicht einfach raten, was der andere hat? – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-karten-raten-demo.streamlit.app/)**

Stück 1 der Reihe „Spiele mit verdeckter Information“ in der „Konzepte“-Reihe für die Website „Sebastian Hanisch – Operations Research und Machine Learning“. Ausgangspunkt ist
[`verdeckte-information-demo`](https://github.com/sebastian-hanisch/verdeckte-information-demo): Dort wird gezeigt, wie man das **Gleichgewicht** bei verdeckten Karten rechnet. Hier steht der naheliegende Weg dagegen:
die Karte des anderen **raten** und dann mit offenen Karten rechnen (**Perfect-Information Monte-Carlo, PIMC**). Das nächste Stück, [`teilspiel-demo`](https://sebastianhanisch-teilspiel-demo.streamlit.app/), fragt, ob man bei verdeckten Karten während
der Partie nur den Rest neu rechnen darf. Lehrspiele sind Kuhn-Poker (drei Karten) und Leduc-Poker (sechs Karten); Einsätze und Regeln sind **Modellannahmen**, keine Aussagen über echte Spieler.

## Warum dieses Problem

Beim Poker sieht man die Karte des anderen nicht. Der erste Einfall ist, sie zu raten: jede mögliche Karte annehmen, mit offenen Karten rechnen und die Aktion nehmen, die im Mittel am besten ist. Ob das funktioniert, hängt davon ab, gegen wen man spielt.
**Die Antwort dieser Demo:** Raten holt viel gegen Gegner, die wild spielen (zufällig oder immer setzend), aber in Kuhn **blufft es nie**. Gegen jemanden, der bei jedem Einsatz aufgibt, holt das Gleichgewicht mehr. Und wer die
Strategie kennt, gewinnt gegen sie.

## Modell

**Kuhn-Poker:** Jeder zahlt 1 Chip ein und bekommt eine andere Karte (Bube, Dame, König). Wer beginnt, passt oder setzt 1 Chip. Nach einem Passen darf der andere passen (höhere Karte gewinnt 1) oder setzen, dann gibt der
erste auf oder geht mit. Nach einem Setzen gibt der andere auf oder geht mit (höhere Karte gewinnt 2). **Leduc-Poker** (Regeln wie in der Wurzeldemo): drei Ränge je zweimal, eine private und eine öffentliche Karte, zwei Setzrunden
mit höchstens zwei Erhöhungen. Der Leduc-Baum hat 1.939 Knoten und 144 Informationsmengen je Spieler.

**Gemessen** wird der **Gewinn in Chips je Hand, im Mittel beider Sitze** (der Anfangseinsatz jedes Spielers ist 1 Chip). Die **Ausnutzbarkeit** ist hier, was der Gegner, der die Strategie kennt, je Hand gewinnt, im Mittel beider Sitze;
wo ein Stück der Reihe die Summe beider Sitze nennt, ist es das Doppelte (bei „Raten“ 1/3 in Kuhn und 1 in Leduc).

Fünf Gegner, jeweils fest:

| Gegner | was er tut |
|---|---|
| spielt zufällig | jede erlaubte Aktion gleich wahrscheinlich |
| setzt und erhöht immer | die aktivste erlaubte Aktion |
| gibt bei Einsatz immer auf | setzt nie selbst, gibt bei jedem Einsatz auf |
| spielt im Gleichgewicht | Kuhn: das Mitglied der Gleichgewichtsfamilie mit α = 1/6; Leduc: CFR⁺ nach 1 000 Schritten |
| kennt die Strategie | beste Antwort auf die gewählte Strategie |

## Methodik

* **Raten** (`krt_raten.py`): Für jede Lage (eigene Karte und Verlauf) wird jede mögliche Karte des anderen als eine „Welt“ genommen, mit ihrer Wahrscheinlichkeit aus dem Kartenstapel. In jeder Welt sehen beide alle Karten und
  spielen bestmöglich (Rückwärtsrechnung auf dem Baum). Gewählt wird die Aktion mit dem größten Mittel, bei Gleichstand gleichverteilt. Alle möglichen Karten werden mit ihrer Wahrscheinlichkeit aufgezählt (Grenzfall unendlich vieler Stichproben), gerechnet in Brüchen; es wird nichts gewürfelt.
* **Gleichgewicht:** Kuhn analytisch (`krt_kuhn.py`, α = 1/6), Leduc CFR⁺ (`krt_cfr.py`), vorgerechnet in `data/tables.json` (`tools/make_grid.py`). Die Ausnutzbarkeit dieser Näherung, beide Sitze zusammen, ist 0,0005 Chips je Hand.
* **Beste Antwort** durch Baumdurchlauf (`krt_strategy.py`), unabhängig von jeder Näherung.

## Befunde (gemessen, keine Behauptungen)

**Gewinn in Chips je Hand, Mittel beider Sitze** (`tests/test_claims.py`):

| Gegner | Kuhn: Raten | Kuhn: Gleichgewicht | Leduc: Raten | Leduc: Gleichgewicht |
|---|---|---|---|---|
| spielt zufällig | +0,19 | +0,14 | +0,99 | +0,71 |
| setzt und erhöht immer | +0,33 | +0,11 | +1,47 | +0,34 |
| gibt bei Einsatz immer auf | 0,00 | +0,17 | +0,20 | +0,57 |
| spielt im Gleichgewicht | −0,02 | 0,00 | −0,03 | 0,00 |
| kennt die Strategie | −0,17 | 0,00 | −0,50 | 0,00 |

* **Gegen wilde Gegner holt Raten mehr,** gegen den, der bei Einsatz immer aufgibt, weniger als das Gleichgewicht, und gegen den, der die Strategie kennt, verliert es. Bei gelostem Gleichstand haben diese fünf Vergleiche in beiden Spielen **für jedes Gleichgewicht** dasselbe
  Vorzeichen: In Kuhn gewinnt das Gleichgewicht je nach α zwischen 0,11 und 0,17 gegen den Zufall und zwischen 0,11 und 0,22 gegen den Aufgeber; in Leduc reicht die Spanne über alle Gleichgewichte (lineares Programm) von 0,54 bis 0,75 gegen den Zufall,
  0,23 bis 0,38 gegen den, der immer setzt, und 0,570 bis 0,573 gegen den Aufgeber. Raten selbst holt gegen jedes Leduc-Gleichgewicht −0,040 bis −0,031.
* **In Kuhn setzt Raten mit dem Buben nie und geht mit der Dame bei jedem Einsatz mit.** Der Bube setzt in keiner der beiden Lagen, in denen er selbst setzen könnte (Gleichgewicht mit α = 1/6: 17 % als erster, 33 % als zweiter Spieler). Die Dame geht in Kuhn gegen
  einen Einsatz immer mit, obwohl gegen das Gleichgewicht in 3 von 4 Fällen der König dahinter steckt. In 5 von 12 Lagen spielt Raten anders als das Gleichgewicht mit α = 1/6.
  In Leduc erhöht Raten mit dem Buben ohne Paar in keiner von 44 Lagen; die Dame ohne Paar gibt dort gegen einen Einsatz in 20 von 44 Lagen auf.
* **Bei gelostem Gleichstand wiegt das Mitgehen schwerer als das fehlende Bluffen** (wird bei Gleichstand immer gesetzt, ist es umgekehrt). Gewinn gegen den, der die Strategie kennt (Kuhn, Mittel beider Sitze), wenn man in „Raten“ nur eine Regel durch die des Gleichgewichts ersetzt (α = 1/6):

  | Strategie | Gewinn |
  |---|---|
  | Raten, unverändert | −0,17 |
  | Bube blufft wie im Gleichgewicht | −0,14 |
  | Dame geht seltener mit, wie im Gleichgewicht | −0,07 |
  | beides | −0,04 |
  | beides, dazu der König wie im Gleichgewicht | 0,00 |

  Bei gelostem Gleichstand nimmt die Dame für die Ersetzungen mit α = 0, 1/60, …, 1/3 in 21 von 21 Fällen mehr weg als der Bluff. Der erste Sitz erreicht den Gleichgewichtswert sogar **ganz ohne Bluff** (Dame geht zu 1/3 mit, der König eröffnet nie); das passt zur Wurzeldemo, in der ein Bluffverbot den ersten Spieler nichts kostet.
* **Ob Raten in Kuhn gegen ein Gleichgewicht verliert, hängt allein an der Gleichstandsregel.** Wird bei Gleichstand immer gesetzt („aktiv“), ist der Gewinn gegen jedes Gleichgewicht der Familie 0; gelost und „passiv“ verlieren (Zahlen im nächsten Punkt).
* **Gleichstandsregel** (Gewinn von Raten: gelost / aktiv / passiv). Gegen das Gleichgewicht in Kuhn −0,02 / 0,00 / −0,04. Gegen den Aufgeber ändert die Regel nichts. In Leduc gegen den Zufall +0,99 / +1,22 / +0,71 (mit „passiv“ gleichauf mit dem Gleichgewicht), gegen den, der die Strategie kennt, −0,50 / −0,60 / −0,43.

## Ehrliche Grenzen

* Kuhn und Leduc sind winzig. Ob Raten bei großen Spielen gut ist, sagt die Demo nicht. Long u. a. 2010 berichten Erfolge in Stichspielen und führen sie auf drei Eigenschaften zurück (Korrelation der Blätter, Schieflage und wie schnell Karten sichtbar werden); Kuhn sehen sie auf der schlechten Seite (S. 140).
* Raten zieht **keine Schlüsse aus dem Verhalten** des anderen und rechnet mit allen Karten, nicht mit endlich vielen Stichproben. Beides kann Ergebnisse verschieben und ist nicht untersucht.
* Die Gegner sind feste Strategien. „Kennt die Strategie“ setzt voraus, dass jemand die ganze Strategie kennt.
* „Gleichgewicht“ in Leduc ist eine Näherung (CFR⁺, 1 000 Schritte). Leduc hat viele Gleichgewichte; die Zahlen in der Tabelle gelten für dieses, die Vorzeichen für alle (siehe oben). Eine Störung der Auszahlungen um 10⁻¹² (drei Muster) verschiebt die Gewinne um weniger als 0,001 und dreht keinen Vergleich.
* Long u. a. (S. 134–135) beschreiben zwei Fehlerarten dieses Verfahrens: „strategy fusion“ (in jeder Welt anders handeln, obwohl man die Welten nicht unterscheiden kann) und „non-locality“ (der Wert einer Stelle hängt an anderen Stellen des Baums).

## Befunde und Korrekturen gegenüber dem Plan

* **Alle Zahlen des Plans sind mit dem Code der Demo neu gerechnet und bestätigt** (Kuhn und Leduc; die Tabelle des Plans stimmt).
* **Vergleich mit Long u. a. (Tabelle 1, S. 140, Kuhn):** gegen ein Gleichgewicht −0,056 / +0,056, hier mit „aktiv“ ebenso. Gegen die beste Antwort stehen dort −0,083 / −0,166, hier −0,167 / −0,167: Der zweite Sitz passt, der erste nicht. −0,083 entsteht hier, wenn die Dame nach Pass und Setzen
  in einem Viertel bis zur Hälfte der Fälle mitgeht **und der König nie eröffnet** (bei halber Eröffnung nur bei genau der Hälfte, bei sicherer Eröffnung nie). Woher die Zahl in der Arbeit kommt, steht in den gelesenen Teilen nicht; das ist keine Feststellung eines Fehlers der Arbeit.
* **Neu gegenüber dem Plan:** die Spanne über alle Gleichgewichte (lineares Programm, `tests/seqform_oracle.py`), die Störungsprüfung, das Experiment „nur eine Regel ändern“, die Ansicht „Was der Einsatz verrät“ und eine Auswahl der Lage neben der Kopfansicht (Presets setzen sie mit).
* Die Auswahl heißt „kennt die Strategie“ statt „kennt deine Strategie“.
* `vdi_rng.py` ist nicht kopiert (nichts wird gewürfelt); zusätzlich kopiert ist `vdi_kuhn.py` für die Gleichgewichtsfamilie.

## Tests

144 Tests: Handrechnung der zwölf Kuhn-Lagen in Brüchen; Orakel mit eigenem, zweitem Rechenweg (Spiele als Verlaufstexte, Aufzählung aller reinen Strategien, lineares Programm); jede Zahl dieser README; Verdikte, Presets, AppTest, Layout, Footer, Kopien der Wurzeldemo (`tests/test_copies.py`, übersprungen, wenn die Wurzeldemo nicht daneben liegt).
Die Suite rechnet CFR⁺ einmal neu (rund 15 s) und läuft auf dem Entwicklungsrechner ohne Parallelisierung zwei bis vier Minuten.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `app.py` | Streamlit-App |
| `krt_raten.py` | „Raten“: Werte bei offenen Karten, Welten, Wahl, feste Gegner |
| `krt_evaluation.py` | Gewinne, Kopfansicht, Experiment, Verdikte |
| `krt_games.py`, `krt_tree.py`, `krt_strategy.py`, `krt_cfr.py`, `krt_exact.py`, `krt_kuhn.py` | wörtliche Kopien aus der Wurzeldemo (Spiele, Baum, beste Antwort, CFR, Bruch-Simplex, Kuhn-Familie) |
| `krt_tables.py`, `data/tables.json`, `tools/make_grid.py` | vorgerechnetes Leduc-Gleichgewicht samt Störungsprüfung |
| `krt_texts.py`, `krt_visualization.py`, `krt_pdf_export.py`, `krt_layout.py` | Texte, Diagramme, PDF, fester Kopf |
| `krt_constants.py`, `krt_presets.py` | Gegner, Lagen, Presets, Permalink |
| `modul_frisch.py` | lädt geänderte Hilfsmodule nach einem Update neu |
| `requirements.txt`, `requirements-dev.txt` | Laufzeit; dazu pytest, numpy und scipy für die Tests |
| `tests/` | Tests |

## Bewusst nicht umgesetzt

* Endlich viele Stichproben, Schlüsse aus dem Verhalten (Gewichte nach den gesehenen Aktionen) und größere Spiele. Das Gewichten nach dem Verhalten zeigt nur die Zeile „Was der Einsatz verrät“.
* Weitere Verfahren (CFR-Varianten, Teilspiele): in der Wurzeldemo und den folgenden Stücken.

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

Zum Testen: `pip install -r requirements-dev.txt` und `pytest tests/ -v`.

Gebaut mit Streamlit, Plotly und fpdf2.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
