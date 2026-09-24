<h1 align="center">Open-Source-Alternativen zu MinIO</h1>

<p align="center">
  <strong>Vergleich und Evaluation S3-kompatibler Open-Source-Objektspeicherlösungen</strong><br>
  Bachelorarbeit von <strong>Haki Kafetzi</strong><br><br>
  Frankfurt University of Applied Sciences · Sommersemester 2026<br>
  <strong> Erstprüfer: </strong> Prof. Dr. Christian Baun · <strong> Zweitprüfer: </strong> Prof. Dr. Thomas Gabel<br>
  <a href="./Kafetzi_2026_Bachelorarbeit_MinIO-Alternativen.pdf"><strong>📄 Bachelorarbeit lesen</strong></a>
</p>


<p align="center">
  <img src="https://img.shields.io/badge/Status-abgeschlossen-2ea44f" alt="Status: abgeschlossen">
  <img src="https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white" alt="Python 3.14">
  <img src="https://img.shields.io/badge/Jupyter-Notebook-F37626?logo=jupyter&logoColor=white" alt="Jupyter Notebook">
  <img src="https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white" alt="Docker Compose">
  <img src="https://img.shields.io/badge/Platform-linux%2Farm64-555555" alt="linux/arm64">
  <br>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/Code-MIT-yellow" alt="Code: MIT"></a>
  <a href="https://creativecommons.org/licenses/by/4.0/deed.de"><img src="https://img.shields.io/badge/Arbeit-CC%20BY%204.0-lightgrey" alt="Arbeit: CC BY 4.0"></a>
</p>

---

## Über das Projekt

Dieses Repository enthält die im Rahmen der Bachelorarbeit

**„Open-Source-Alternativen zu MinIO: Vergleich und Evaluation S3-kompatibler Objektspeicherlösungen“**

entwickelte Testumgebung sowie die erhobenen Messdaten und die zugehörige Auswertung.

Untersucht werden vier Open-Source-Objektspeicherlösungen mit S3-kompatibler Schnittstelle, wobei MinIO dabei als Referenzsystem dient.

| System | Rolle in der Evaluation |
| --- | --- |
| MinIO | Referenzsystem |
| Ceph | Evaluierter Kandidat |
| SeaweedFS | Evaluierter Kandidat |
| RustFS | Evaluierter Kandidat |
| Garage | Evaluierter Kandidat |


Die Evaluation bewertet die untersuchten Systeme auf zwei Ebenen: dem Betriebsverhalten unter einheitlichen Bedingungen (Durchsatz, Verwaltungsoperationen, Arbeitsspeicherbedarf) und der Kontinuität des jeweiligen Projekts.

Die verwendeten Testszenarien werden in **Abschnitt 3.4** der Bachelorarbeit beschrieben. Aufbau und Implementierung der Testumgebung sind Gegenstand von **Kapitel 4**. Die Messergebnisse und deren Auswertung befinden sich in **Kapitel 5**.

## Ergebnis

Als Ersatz für MinIO empfiehlt die Arbeit **Garage**. Werden Versionierung, Bucket-Replikation oder eine S3-seitige Policy-Verwaltung benötigt, bietet sich **Ceph** als Alternative an.

Die vollständige Herleitung der Empfehlung findet sich in **Kapitel 5** der [Bachelorarbeit](./Kafetzi_2026_Bachelorarbeit_MinIO-Alternativen.pdf).

## Repository-Struktur

```text
.
├── analysis/
│   └── analysis.ipynb        Auswertung der Messdaten
│
├── benchmark_client/         Messcontainer mit ossperf und s3cmd
│
├── ceph/
│   └── bootstrap.sh          Aufbau des Ceph-Clusters
│
├── garage/
│   └── garage.toml           Konfiguration von Garage
│
├── measurements/
│   ├── measurements.csv      Ergebnisse der Performance-Messungen
│   └── resources.csv         Messwerte zur Ressourcennutzung
│
├── output/
│   ├── figures/              Erzeugte Abbildungen
│   └── tables/               Erzeugte Tabellen
│
├── compose.ceph.yaml
├── compose.garage.yaml
├── compose.minio.yaml
├── compose.rustfs.yaml
├── compose.seaweedfs.yaml
│
├── .env.example              Vorlage für die lokalen Testzugangsdaten
├── requirements.txt          Python-Abhängigkeiten der Auswertung
├── run.py                    Ablaufsteuerung der Messungen
├── Kafetzi_2026_Bachelorarbeit_MinIO-Alternativen.pdf
└── README.md
```

## Testumgebung

Jedes untersuchte System wird über eine eigene Docker-Compose-Konfiguration bereitgestellt.

Die Messungen der Bachelorarbeit wurden auf folgender Umgebung durchgeführt:

- **Apple M4 Pro**
- **macOS 27.0**
- **OrbStack**
- virtuelle Maschine mit **12 CPU-Kernen**
- **12 GiB Arbeitsspeicher**

Ceph läuft als einziges System in einem privilegierten Container, da beim Aufbau des OSD ein Loop-Gerät eingebunden wird.

Abweichende Hardware-, Betriebssystem- oder Virtualisierungsumgebungen können zu anderen absoluten Messergebnissen führen.

## Voraussetzungen

Für die Durchführung der Messungen werden benötigt:

- Docker mit Docker Compose
- Python 3.14

Vor dem ersten Start die Vorlage für die Zugangsdaten kopieren:

```bash
cp .env.example .env
```

Die enthaltenen Zugangsdaten sind ausschließlich für die lokale Testumgebung gedacht.

Für die Auswertung werden zusätzlich die Python-Pakete aus `requirements.txt` benötigt:

```bash
pip install -r requirements.txt
```

## Messungen durchführen

Die Ablaufsteuerung erfolgt über `run.py`.

### Einzelnes System

```bash
python3 run.py <system> <wiederholungen>
```

Beispiel:

```bash
python3 run.py minio 10
```

### Alle Systeme

```bash
python3 run.py all 10
```

Unterstützte Systeme:

```text
minio
ceph
seaweedfs
rustfs
garage
```

### Szenarien und Ausführungsarten einschränken

Über Umgebungsvariablen können einzelne Szenarien oder Ausführungsarten ausgewählt werden.

Beispiel:

```bash
SCENARIOS="K M" MODES=seq python3 run.py minio 10
```

Vor den gewerteten Messungen führt die Ablaufsteuerung für jedes System einen Vorlauf mit der Nummer `0` durch. Dieser Vorlauf geht nicht in die spätere Auswertung ein.

## Messdaten

Die bei der Evaluation erhobenen Messdaten befinden sich unter `measurements/`.

```text
measurements/
├── measurements.csv
└── resources.csv
```

Der veröffentlichte Datenbestand umfasst:

- **5 Systeme**
- **4 Testszenarien**
- **2 Ausführungsarten**
- **10 Wiederholungen je Kombination**
- insgesamt **400 gewertete Messläufe**
- zusätzlich jeweils einen Vorlauf pro System

Die Daten bilden die Grundlage der in Kapitel 5 der Bachelorarbeit dargestellten Ergebnisse.

> **Hinweis:** Eine erneute vollständige Durchführung der Benchmarks überschreibt die vorhandenen Dateien unter `measurements/` und die daraus erzeugten Inhalte unter `output/`.

## Auswertung

Die Auswertung der Messdaten erfolgt im Jupyter Notebook:

```text
analysis/analysis.ipynb
```

Nach Installation der benötigten Abhängigkeiten kann das Notebook beispielsweise mit JupyterLab geöffnet werden:

```bash
jupyter lab analysis/analysis.ipynb
```

Das Notebook:

- liest die erhobenen Messdaten ein,
- berechnet die verwendeten Kennwerte,
- führt die Bewertung der Systeme durch,
- erzeugt die Abbildungen unter `output/figures/`,
- erzeugt die Tabellen unter `output/tables/`.

## Reproduzierbarkeit

Das Repository enthält die wesentlichen Bestandteile der in der Bachelorarbeit beschriebenen Evaluation:

1. Konfigurationen der untersuchten Objektspeicher
2. Benchmark-Client
3. automatisierte Ablaufsteuerung
4. erhobene Messdaten
5. Auswertungslogik
6. erzeugte Tabellen und Abbildungen

Damit können sowohl die veröffentlichten Messergebnisse nachvollzogen als auch neue Messläufe unter vergleichbaren Bedingungen durchgeführt werden.

## Messwerkzeug

Für die Performance-Messungen wird [ossperf](https://github.com/christianbaun/ossperf) verwendet.

Der Benchmark-Container bezieht ossperf über einen fest definierten Git-Commit, sodass während der gesamten Evaluation dieselbe Version des Messwerkzeugs verwendet wird.

Das Werkzeug wird beschrieben in:

> Baun, C., Nadar, R., Schwarz, M. et al.  
> *A benchmark for the performance and integrity of object-based storage services.*  
> Journal of Cloud Computing 6, 21 (2017).

## Lizenz

Der Quellcode steht unter der [MIT-Lizenz](./LICENSE).
Die Bachelorarbeit (`Kafetzi_2026_Bachelorarbeit_MinIO-Alternativen.pdf`) steht unter [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.de).

---

<p align="center">
  Haki Kafetzi · Bachelorarbeit · Frankfurt University of Applied Sciences · 2026
</p>