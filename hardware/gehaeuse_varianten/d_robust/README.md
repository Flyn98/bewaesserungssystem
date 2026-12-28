# Gehäuse-Variante D: robust, verschraubt, beschriftet

![Teile einzeln](vorschau.png)

![Unterteil mit Platine](vorschau_mit_platine.png)

Die Schraubklemmen, der ESP32, der Dupont-Stecker an J10 und die Kabel sind in der Vorschau vereinfacht als Blöcke gezeichnet.
Die dunkle Schrift zeigt nur, wo die Beschriftung eingetieft ist. Gedruckt ist sie gleichfarbig. Wer sie besser lesen will, malt sie mit einem Lackstift aus.

## Idee

- **Deckel verschraubt:** 4 Schrauben in 4 Ecksäulen. Die Säulen stehen links und rechts **neben** der Platine (je 7,5 mm Rand), damit sie keiner Klemme im Weg sind.
- **Ein Schlitz pro Kabel (Kamm):** hinten 5 Schlitze (12 V, P1–P4), 11 mm breit, vorne 4 Schlitze (S1–S4), 9 mm breit, rechts einer für das USB-Kabel.
  Zungen am Deckel greifen von oben in die Schlitze und schließen sie bis auf die Kabelöffnung (hinten 11 × 10 mm, vorne 9 × 8 mm, USB 14 × 13 mm). Die Kabel liegen locker darin.
- **Zugentlastung:** Unter jedem Schlitz sitzt außen ein Kabelbinder-Steg. Das Kabel liegt oben auf dem Steg, ein Kabelbinder (bis 3,6 mm breit) geht durch den Tunnel im Steg und um das Kabel.
- **Beschriftung, vertieft:** „12V“, „P1“–„P4“, „S1“–„S4“ auf der Stirnseite jedes Stegs, „USB“ an der rechten Wand, und alle Namen noch einmal am Rand des Deckels über ihren Schlitzen.
- **Display:** im Deckel in einem Halterahmen (Modul 89,5 × 38 mm, 0,4 mm Spiel) hinter einem Fenster von 80 × 33 mm.
- **Kondenswasser:** 4 Ablauflöcher (3 mm) im Boden. Die Platine liegt 5 mm über dem Boden.

## Außenmaße

| | |
|---|---|
| Unterteil | 119,8 × 86,8 mm, mit den Kabelbinder-Stegen 119,8 × 100,8 mm, 36,6 mm hoch |
| mit Deckel | 39,0 mm hoch |
| Material | ca. 59 cm³ (Unterteil) + 23 cm³ (Deckel) bei 100 % Füllung |

## Montage

1. Unterteil festschrauben (optional): 2 Löcher mit 4,5 mm im Rand links und rechts. Sie sind auch mit eingebauter Platine erreichbar. Der Schraubenkopf darf höchstens 7 mm breit sein.
2. Platine auf die 4 Abstandshalter legen und mit 4 Schrauben festschrauben.
3. Kabel anklemmen, jedes in seinen beschrifteten Schlitz legen, auf dem Steg mit einem Kabelbinder festziehen.
4. Display mit doppelseitigem Klebeband in den Rahmen im Deckel kleben. Das Kabel an J10 stecken.
5. Deckel aufsetzen (die Zungen gehen in die Schlitze) und mit 4 Schrauben festschrauben.

| Teil | Anzahl |
|---|---|
| Schraube für die Platine: Blechschraube 2,9 × 6,5 mm (nicht länger, die Bohrung ist 6 mm tief) | 4 |
| Schraube für den Deckel: Blechschraube 2,9 × 13 mm oder Kunststoffschraube 3 × 12 mm, Flach- oder Linsenkopf | 4 |
| Kabelbinder bis 3,6 mm breit, UV-beständig (schwarz) | 9 |
| Doppelseitiges Klebeband | 1 Streifen |

## Drucken

| Einstellung | Wert |
|---|---|
| Material | PETG oder ASA, **kein PLA** (wird im Gewächshaus bei 50 °C weich) |
| Schichthöhe | 0,2 mm |
| Wände | 3 Perimeter, 20 % Füllung |
| Stützen | **keine**. Beide STL-Dateien liegen schon richtig: Unterteil mit dem Boden aufs Bett, Deckel mit der Außenseite aufs Bett |

Die Tunnel in den Stegen haben ein Treppendach mit 45°, die größte Überhangstufe ist 1 mm breit.
Beim Deckel überbrückt der Drucker nur die Schrift auf der Bettseite (höchstens 3,2 mm).
Bei JLC3DP kannst du die beiden STL-Dateien direkt hochladen.

## Vor- und Nachteile

**Vorteile**
- Der Deckel sitzt fest und klappert nicht, auch wenn man am Gehäuse oder an den Kabeln zieht.
- Kabel können nicht verwechselt werden, die Beschriftung ist am Unterteil und am Deckel.
- Ein Zug am Kabel geht auf den Steg, nicht auf die Schraubklemme.
- Die Platine ist auch mit festgeschraubtem Gehäuse ein- und ausbaubar.

**Nachteile**
- Größer als das Referenzgehäuse (106 × 86 mm): 14 mm breiter wegen der Säulen, die Stege stehen vorne und hinten je 7 mm über.
- Zum Öffnen braucht man einen Schraubendreher. Selbstschneidende Schrauben in Kunststoff vertragen nicht beliebig oft Auf- und Zuschrauben (nicht zu fest anziehen).
- Die Schrift auf den Stegen liegt unter dem Kabel. Hängt das Kabel nach unten, verdeckt es die Schrift. Dann hilft die Schrift auf dem Deckel.
- Die vertiefte Schrift ist ohne Farbe nur im Streiflicht gut lesbar.
- Für Kabel über 8 mm (hinten) bzw. 6 mm (vorne) müssen in `gehaeuse.py` `NW_BACK`/`OPEN_BACK` bzw. `NW_FRONT`/`OPEN_FRONT` größer werden.

## Was geprüft ist und was nicht

Geprüft (vom Skript, bei jedem Lauf ausgegeben):
- Beide STL-Dateien sind geschlossen: 0 offene Kanten, jede Kante gehört genau zu 2 Flächen. Geprüft an den Dateien selbst.
- Ohne Stützen druckbar: Die größte nach unten zeigende Fläche ist 1,0 mm (Unterteil) bzw. 3,2 mm breit (Deckel, Schrift).
- Wandstärke 2,4 mm, unter der Schrift 1,8 mm, Boden 2,0 mm, Deckel 2,4 mm (1,8 mm unter der Schrift).
- Freiräume (aus den Maßen der Bauteile berechnet):

| Stelle | Abstand |
|---|---|
| Platinenkante zu Ecksäule / zu Wand vorne und hinten | 1,0 / 1,0 mm |
| Klemmenkörper J1–J5 zur Schlitzkante | 0,25 mm je Seite |
| Kabel 8 mm im hinteren Schlitz: seitlich / nach oben | 1,5 / 2,0 mm |
| Kabel 6 mm im vorderen Schlitz: seitlich / nach oben | 1,5 / 2,0 mm |
| Schlitzunterkante unter der Kabeleinführung der Klemmen | 1,5 mm |
| ESP32-Oberkante zur Display-Rückseite mit Stecker (angenommen 8,8 mm dick) | 5,7 mm |
| Dupont-Stecker an J10 (17 mm) zur Deckelunterseite | 11 mm |
| USB-Buchse zur Schlitzkante unten / oben | 4,5 / 5,5 mm |
| USB-Stecker 11 × 8 mm im Schlitz: seitlich je Seite | 1,5 mm |
| Weg von der USB-Buchse bis zur Außenwand (der Steckergriff steckt so weit im Gehäuse) | 10,4 mm |

Nicht geprüft:
- Nichts davon ist gedruckt oder anprobiert.
- Die Lage der Anzeigefläche auf dem Display-Modul ist nicht bekannt. Das Fenster ist großzügig und mittig. Hast du das Display, prüfe die Lage und ändere sonst `WIN_DX`, `WIN_DY`, `WIN_W`, `WIN_H`.
- Wo der Stecker hinten auf dem Display sitzt und wie das 20-cm-Kabel liegt, ist nicht geprüft. Unter dem Display sind mindestens 5,7 mm Platz.
- Der Griff des USB-Steckers steckt 10,4 mm tief im Gehäuse und muss deshalb durch den Schlitz passen: höchstens 14 mm breit und 13 mm hoch (die meisten Micro-USB-Kabel: ca. 11 × 8 mm). Nicht mit einem echten Kabel geprüft.
- Halt der selbstschneidenden Schrauben in PETG/ASA und der Druck der Schrift (0,8 mm Pixel auf den Stegen) sind nicht getestet.

## Neu erzeugen

```powershell
& "$env:LOCALAPPDATA\Programs\KiCad\10.0\bin\python.exe" -X utf8 hardware\gehaeuse_varianten\d_robust\gehaeuse.py
```

Alle Maße stehen oben in `gehaeuse.py`. Mit `--ohne-bilder` entstehen nur die STL-Dateien (5 s statt 1 min).
Das Skript nutzt aus `hardware\gehaeuse\gehaeuse.py` den Zellkörper, die Vorschau und die Prüfung, und aus `vorschau_platine.py` das Laden des 3D-Modells der Platine (über `kicad-cli`).
