# PythonProjekt

Ein Konsolenprogramm für in USD gehandelte Aktien. Es fragt den zuletzt verfügbaren Kurs bei Alpha Vantage ab und berechnet bei Eingabe einer Kaufposition den Gewinn oder Verlust vor Gebühren und Steuern. Der Standardzugang liefert Tagesendkurse.

## Start auf Windows

Python 3.10 oder neuer genügt. Im Projektordner in PowerShell ausführen:

```powershell
$env:ALPHA_VANTAGE_API_KEY = Read-Host "Alpha-Vantage-Schlüssel" -MaskInput
py main.py
```

`-MaskInput` benötigt PowerShell 7.1 oder neuer. In Windows PowerShell 5.1 kannst du stattdessen `$env:ALPHA_VANTAGE_API_KEY = [System.Net.NetworkCredential]::new('', (Read-Host 'API-Schlüssel' -AsSecureString)).Password` verwenden. Der Schlüssel gilt für diese Sitzung.

In der Windows-Eingabeaufforderung (CMD) kannst du den Schlüssel für das aktuelle Fenster so setzen. Ersetze den Platzhalter durch deinen Schlüssel.

```cmd
set "ALPHA_VANTAGE_API_KEY=DEIN_API_KEY"
py main.py
```

## Menü

1. **Kurs oder Gewinn abfragen** – Gib `NVDA` für einen Kurs oder `10xNVDA@80.2` für zehn Aktien zum Kaufpreis von je 80,20 USD ein (Leerzeichen wie `10 x NVDA @ 80,2` sind erlaubt). Bei einem Beispielkurs von 123,62 USD beträgt der Gewinn 434,20 USD (54,14 %). Das Programm fragt danach die nächste Eingabe ab; mit `q` oder Strg+C beendest du es.

2. **Position hinzufügen** – Gib `3xNVDA@111.2# PythonProjekt

Ein Konsolenprogramm für in USD gehandelte Aktien. Es fragt den zuletzt verfügbaren Kurs bei Alpha Vantage ab und berechnet bei Eingabe einer Kaufposition den Gewinn oder Verlust vor Gebühren und Steuern. Der Standardzugang liefert Tagesendkurse.

## Start auf Windows

Python 3.10 oder neuer genügt. Im Projektordner in PowerShell ausführen:

```powershell
$env:ALPHA_VANTAGE_API_KEY = Read-Host "Alpha-Vantage-Schlüssel" -MaskInput
py main.py
```

`-MaskInput` benötigt PowerShell 7.1 oder neuer. In Windows PowerShell 5.1 kannst du stattdessen `$env:ALPHA_VANTAGE_API_KEY = [System.Net.NetworkCredential]::new('', (Read-Host 'API-Schlüssel' -AsSecureString)).Password` verwenden. Der Schlüssel gilt für diese Sitzung.

In der Windows-Eingabeaufforderung (CMD) kannst du den Schlüssel für das aktuelle Fenster so setzen. Ersetze den Platzhalter durch deinen Schlüssel.

```cmd
set "ALPHA_VANTAGE_API_KEY=DEIN_API_KEY"
py main.py
```

## Menü

1. **Kurs oder Gewinn abfragen** – Gib `NVDA` für einen Kurs oder `10xNVDA@80.2` für zehn Aktien zum Kaufpreis von je 80,20 USD ein (Leerzeichen wie `10 x NVDA @ 80,2` sind erlaubt). Bei einem Beispielkurs von 123,62 USD beträgt der Gewinn 434,20 USD (54,14 %). Das Programm fragt danach die nächste Eingabe ab; mit `q` oder Strg+C beendest du es.

 mit Kaufpreis ein oder `3xNVDA` für den letzten verfügbaren Kurs. Das Kaufdatum ist standardmäßig heute. Für einen früheren Kauf gib Preis und Datum an, etwa `3xNVDA@111.2$ 2026-01-15`.
3. **Portfolio** – Zeigt alle Käufe einzeln mit Kurs, Gewinn oder Verlust und die Gesamtrendite bezogen auf den gesamten Einsatz. Pro Kürzel wird einmal je Übersicht ein Kurs abgerufen. Bei fehlenden Kursen entfällt das Gesamtergebnis.

Direkt im Hauptmenü funktionieren auch `NVDA` und `10xNVDA@80.2` für reine Abfragen sowie `Add 3xNVDA` zum Speichern. Jeder Kauf erzeugt einen eigenen Eintrag in der lokalen Datei `positions.json` neben `main.py`. Git ignoriert diese Datei.

Unterstützt werden US-Kürzel mit bis zu fünf Buchstaben, auch Aktienklassen wie `BRK.B`. Kürzel mit Börsensuffix wie `MBG.DEX` werden abgelehnt, weil deren Kurse nicht in USD geliefert werden. Kurse unter 1 USD werden mit vier Nachkommastellen angezeigt.

## Aufbau

- `main.py` verbindet die Konsole mit der Kursquelle und dem Portfolio.
- `portfolio.py` definiert die Schnittstellen für Kurse und Speicherung und berechnet die Gesamtrendite.
- `json_store.py` lädt und speichert Käufe.
- `stock_input.py` übersetzt die Eingabe in ein Kürzel oder eine Position.
- `position.py` berechnet die Wertentwicklung mit Dezimalzahlen.
- `alpha_vantage.py` enthält den REST-Client und verarbeitet die Antwort von Alpha Vantage.

Die Tests laufen mit `py -m unittest -v` und verwenden feste Kursdaten.
