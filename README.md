# minio-alternatives-benchmark

Testumgebung zur Bachelorarbeit „Open-Source-Alternativen zu MinIO: Vergleich und Evaluation S3-kompatibler Objektspeicherlösungen" (Frankfurt University of Applied Sciences, 2026).

Das Repository enthält den Messaufbau, die Ablaufsteuerung, den erhobenen Datenbestand und die Auswertung. Verglichen werden Ceph, SeaweedFS, RustFS und Garage gegen MinIO als Referenz. 
Die Szenarien stammen aus Abschnitt 3.4 der Arbeit, den Aufbau beschreibt Kapitel 4.

## Inhalt

    compose.<system>.yaml    Ein Compose-Projekt je System (Abschnitt 4.1)
    benchmark_client/        Abbild des Messcontainers mit ossperf und s3cmd
    ceph/bootstrap.sh        Aufbau des Ceph-Clusters (Abschnitt 4.2)
    garage/garage.toml       Konfigurationsdatei von Garage (Abschnitt 4.2)
    .env                     Zugangsdaten für alle fünf Systeme
    run.py                   Ablaufsteuerung der Messläufe (Abschnitt 4.3)
    measurements/            Ergebnisdateien und Protokolle
    analysis/analysis.ipynb  Auswertung (Abschnitt 4.4)
    output/                  Abbildungen und Tabellen für Kapitel 5

## Voraussetzungen

- Docker mit Docker Compose
- Python 3.14 für die Ablaufsteuerung (nur Standardbibliothek)
- Für die Auswertung: Pakete nach `requirements.txt`

Ceph läuft als einziges System in einem privilegierten Container, da der Aufbau des OSD ein Loop-Gerät einbindet.

## Messung ausführen

    python3 run.py <system> <wiederholungen>
    python3 run.py all 10

Systeme: minio, ceph, seaweedfs, rustfs, garage. Über Umgebungsvariablen lassen sich Szenarien und Ausführungsarten einschränken:

    SCENARIOS="K M" MODES=seq python3 run.py minio 10

Die Steuerung stellt jedem System einen Vorlauf mit der Nummer 0 voran, der nicht in die Auswertung eingeht.
Die Ergebnisse liegen danach in `measurements/measurements.csv` und `measurements/resources.csv`, daneben je Lauf ein Protokoll mit der Ausgabe von ossperf.

## Auswertung

    pip install -r requirements.txt
    jupyter lab analysis/analysis.ipynb

Das Notebook liest die Ergebnisdateien ein und erzeugt Kennwerte, Punktzahlen, die Abbildungen in `output/figures/` und die Tabellen in `output/tables/`.

## Datenbestand

`measurements/` enthält die Messwerte, auf denen Kapitel 5 der Arbeit beruht: fünf Systeme, vier Szenarien, zwei Ausführungsarten und je zehn Wiederholungen, also 400 gewertete Läufe zuzüglich fünf Vorläufen. Ein erneuter Messlauf überschreibt die Dateien in `measurements/` und `output/`.

Alle Läufe stammen von einer Maschine mit Apple M4 Pro unter macOS 27.0, auf der OrbStack die Container in einer virtuellen Maschine mit 12 Kernen und 12 GiB Arbeitsspeicher ausführt.

## Messwerkzeug

Die Messungen erfolgen mit [ossperf](https://github.com/christianbaun/ossperf). 
Das Abbild des Messcontainers bezieht das Werkzeug über einen festen Commit.

> Baun, C., Nadar, R., Schwarz, M. et al.: *A benchmark for the performance and
> integrity of object-based storage services.* Journal of Cloud Computing 6, 21
> (2017).
