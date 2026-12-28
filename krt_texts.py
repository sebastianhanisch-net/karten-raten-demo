"""Texte der App: Einleitung, Erklärung, Annahmen und Formeln. Jede Zahl darin steht in tests/test_claims.py."""

INTRO = """
**Stück der Reihe „Spiele mit verdeckter Information“.** Beim Poker sehen Sie die Karte des anderen nicht. Warum nicht einfach **raten**: jede mögliche Karte annehmen, mit **offenen Karten** rechnen und die Aktion
nehmen, die im Mittel am besten ist? Das Verfahren heißt **Perfect-Information Monte-Carlo (PIMC)**. Hier läuft es am kleinsten Poker (**Kuhn**, drei Karten) und zur Gegenprobe am größeren **Leduc** (sechs Karten),
gegen fünf Gegner und gemessen am **Gewinn je Hand**. Kurz: Gegen wilde Gegner holt Raten viel, aber in Kuhn **blufft** es nie. Unten stehen die Grenzen („🚧 Wo die Annahmen enden“) und die Formeln („📐“).
"""

EXPLAINER = """
1. **Die Regeln (Kuhn).** Jeder zahlt 1 Chip ein und bekommt eine andere Karte (Bube, Dame oder König). Wer beginnt, **passt** oder **setzt** 1 Chip. Nach einem Passen darf der andere passen (die höhere Karte gewinnt 1)
   oder setzen; dann folgt „aufgeben“ (1 Chip verloren) oder „mitgehen“. Nach einem Setzen gibt der andere auf oder geht mit (die höhere Karte gewinnt 2).
2. **Raten.** Sie kennen nur Ihre Karte. Die Karte des anderen ist eine der beiden übrigen, je zur Hälfte: zwei „Welten“.
3. **Offen rechnen.** In jeder Welt sehen beide alle Karten und spielen am besten. Jede Ihrer Aktionen bekommt dort einen Wert in Chips.
4. **Mitteln und wählen.** Die Aktion mit dem größten Mittel über die Welten wird gespielt, bei Gleichstand wird gelost. Die Gewichte kommen nur aus den Karten, **nicht** aus dem, was der andere bisher getan hat.
"""

ASSUMPTIONS_MARKDOWN = """
**Annahmen**
- Gerechnet wird der Grenzfall unendlich vieler Stichproben: In Kuhn und Leduc werden alle möglichen Karten aufgezählt, mit ihrer Wahrscheinlichkeit aus dem Kartenstapel. Endlich viele Stichproben sind nicht untersucht.
- **Keine Schlüsse aus dem Verhalten.** Ein Einsatz ändert die Gewichte der Welten nicht.
- In jeder Welt spielen **beide** Seiten mit offenen Karten bestmöglich, also auch so, als sähe der andere Ihre Karte.
- Bei Gleichstand wird gelost. Zum Vergleich sind „immer die aktivste“ und „immer die passivste“ der gleich guten Aktionen gerechnet (Tabelle unten); Aufgeben wird dabei nur gewählt, wenn nichts anderes gleich gut ist.

**Grenzen**
- Kuhn und Leduc sind winzig. Ob Raten bei großen Spielen (etwa Stichspielen wie Skat) gut ist, sagt die Demo nicht; Long u. a. 2010 berichten dort Erfolge.
- Die Gegner sind feste Strategien. Wer die Strategie kennt, kennt sie ganz.
- „Gleichgewicht“ in Leduc ist eine Näherung (CFR⁺, 1 000 Schritte). Ihre Ausnutzbarkeit, beide Sitze zusammen, ist 0,0005 Chips je Hand. Leduc hat viele Gleichgewichte: Gegen feste Gegner gewinnen sie verschieden viel.
  Bei gelostem Gleichstand haben die fünf Vergleiche dieser Demo für jedes davon dasselbe Vorzeichen (nachgerechnet mit einem linearen Programm in den Tests).

**Bekannte Probleme und Unsicherheiten**
- Vergleich mit Long u. a. 2010 (Tabelle 1, S. 140, Kuhn): Gegen ein Gleichgewicht −0,056 / +0,056 wie hier mit „aktiv“. Gegen die beste Antwort steht dort −0,083 / −0,166, hier −0,167 / −0,167:
  Der zweite Sitz passt, der erste nicht. Woher −0,083 kommt, steht in den gelesenen Teilen der Arbeit nicht.
- Die Leduc-Werte des Gleichgewichts sind Gleitkommazahlen. Eine Störung der Auszahlungen um 10⁻¹² (drei Muster) verschiebt die Gewinne um weniger als 0,001 und dreht keinen Vergleich.
"""

RELATED = (
    "**Verwandte Demos:** [Gleichgewicht bei verdeckten Karten](https://sebastianhanisch-verdeckte-information-demo.streamlit.app/) · "
    "[Teilspiele neu rechnen](https://sebastianhanisch-teilspiel-demo.streamlit.app/) · [Minimax](https://sebastianhanisch-minimax-demo.streamlit.app/) · "
    "[Monte-Carlo-Baumsuche](https://sebastianhanisch-mcts-demo.streamlit.app/)"
)

MATH_MARKDOWN = r"""
**Lesehilfe.** Gegeben: ein Spiel mit verdeckten Karten als Baum. Gesucht: in jeder Lage eine Aktion und der Gewinn der so entstehenden Strategie.

| Symbol | Bedeutung |
|---|---|
| $I$ | Lage (Informationsmenge): eigene Karte und bisheriger Verlauf |
| $w \in I$ | eine Welt: die Lage zusammen mit einer bestimmten Karte des anderen |
| $P(w \mid I)$ | Wahrscheinlichkeit der Welt aus den Karten allein |
| $V^*(w, a)$ | Wert der Aktion $a$ in der Welt $w$ bei offenen Karten, aus Sicht des Spielers am Zug |
| $u_1, u_2$ | Gewinn je Hand als erster bzw. zweiter Spieler |

**Karten raten.** In jeder Lage

$$a^*(I) \in \arg\max_a \; \sum_{w \in I} P(w \mid I)\, V^*(w, a),$$

bei mehreren Maxima gleichverteilt. $V^*$ kommt aus der Rückwärtsrechnung: Der Zufall wird gemittelt, der erste Spieler nimmt das Maximum, der zweite das Minimum (aus Sicht des ersten).

**Gemessen.** Gewinn gegen einen festen Gegner $\tau$: $G = \tfrac12\,\big(u_1(\sigma,\tau) + u_2(\sigma,\tau)\big)$. Gegen den, der die Strategie kennt, ist $-G$ die **Ausnutzbarkeit** im Mittel beider Sitze
(wo ein Stück der Reihe die Summe beider Sitze nennt, ist es das Doppelte).

**Literatur.** Long, Sturtevant, Buro, Furtak (2010): *Understanding the Success of Perfect Information Monte Carlo Sampling in Game Tree Search*, AAAI-10, S. 134–140; dort auch die Begriffe *strategy fusion* und *non-locality*.
"""
