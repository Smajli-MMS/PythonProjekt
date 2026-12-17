# PythonProjekt

Ein Konsolenprogramm für in USD gehandelte Aktien. Es fragt den zuletzt verfügbaren Kurs bei Alpha Vantage ab und berechnet bei Eingabe einer Kaufposition den Gewinn oder Verlust vor Gebühren und Steuern. Der Standardzugang liefert Tagesendkurse.

## Start auf Windows

Python 3.10 oder neuer genügt. Im Projektordner in PowerShell ausführen:

```powershell
$env:ALPHA_VANTAGE_API_KEY = Read-Host "Alpha-Vantage-Schlüssel" -MaskInput
py main.py
```

`-MaskInput` benötigt PowerShell 7.1 oder neuer. In Windows PowerShell 5.1 kannst du stattdessen `$env:ALPHA_VANTAGE_API_KEY = [System.Net.NetworkCredential]::new('', (Read-Host 'API-Schlüssel' -AsSecureString)).Password` verwenden. Der Schlüssel gilt für diese Sitzung.

Gib `NVDA` für einen Kurs oder `10xNVDA@80.2` für zehn Aktien zum Kaufpreis von je 80,20 USD ein (Leerzeichen wie `10 x NVDA @ 80,2` sind erlaubt). Bei einem Beispielkurs von 123,62 USD beträgt der Gewinn 434,20 USD (54,14 %). Das Programm fragt danach die nächste Eingabe ab; mit `q` oder Strg+C beendest du es.

Unterstützt werden US-Kürzel mit bis zu fünf Buchstaben, auch Aktienklassen wie `BRK.B`. Kürzel mit Börsensuffix wie `MBG.DEX` werden abgelehnt, weil deren Kurse nicht in USD geliefert werden. Kurse unter 1 USD werden mit vier Nachkommastellen angezeigt.

## Aufbau

- `main.py` verbindet die Konsole mit der Kursquelle über das Interface `PriceProvider`.
- `stock_input.py` übersetzt die Eingabe in ein Kürzel oder eine Position.
- `position.py` berechnet die Wertentwicklung mit Dezimalzahlen.
- `alpha_vantage.py` enthält den REST-Client und verarbeitet die Antwort von Alpha Vantage.

Die Tests laufen mit `py -m unittest -v` und verwenden feste Kursdaten.
