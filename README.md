# LAB-01 — UPL Mining Data Platform : Infrastructure Setup

**Étudiante :** MPUTU MBIYA RUTH (matricule 2022022060) — Master 2 MSI, Université Protestante de Lubumbashi (UPL)  
**Cours :** Datawarehouse : Modélisation multidimensionnelle — **Prof.** Dahouda MWAMBA KASONGO

Ce dépôt contient les scripts, fichiers de configuration et preuves du LAB-01 : configuration
d'Ubuntu Server, de Python/Kedro, de MinIO, du réseau Ubuntu ↔ Windows et de SQL Server (base `UPL_DWH`).

## Architecture

| Machine | Rôle | Composants |
|---|---|---|
| Windows 11 (hôte) | Poste de travail + base de données | VS Code (SSH), SQL Server 2017 (`UPL_DWH`, login `upl_etl`), SSMS, navigateur |
| VM Ubuntu Server 24.04 (VirtualBox) | Serveur de traitement | Python 3.11 (`.venv_lab`), Kedro, Docker, MinIO, ODBC Driver 18 |

Réseau VirtualBox (équivalent de VMware VMnet8/VMnet1) :
- **Carte 1 – NAT** : accès Internet de la VM. Windows y est joignable à `10.0.2.2`.
  Redirections de ports vers la VM : `127.0.0.1:2222 → 22` (SSH), `9001` (console MinIO).
- **Carte 2 – Réseau privé hôte** `192.168.56.0/24` : Windows = `192.168.56.1`, Ubuntu = `192.168.56.10`.

## Contenu du dépôt

```
MPUTU_MBIYA_RUTH_LAB01/
├── Rapport_LAB01.pdf          # rapport technique
├── architecture_LAB01.drawio  # schéma de l'architecture (draw.io)
├── Screenshots/               # captures 01 à 14 (+ complements/, github/)
├── Scripts/
│   ├── test_minio.py          # disponibilité de MinIO et des 3 buckets
│   └── test_sqlserver.py      # connexion Python -> SQL Server (pyodbc)
├── SQL/
│   └── 01_create_upl_dwh_and_upl_etl.sql
├── docker-compose.yml         # service MinIO
├── requirements.txt
├── .env.example               # noms des variables, sans secret
├── .gitignore                 # exclut .env, .venv_lab, data/
├── .vscode/settings.json      # réglages VS Code (fichiers .sql en mode SQL)
└── README.md
```

## Prérequis

- Ubuntu Server 24.04 avec accès Internet
- Python 3.11 (`sudo add-apt-repository ppa:deadsnakes/ppa && sudo apt install python3.11 python3.11-venv`)
- Docker + Docker Compose (`sudo apt install docker.io docker-compose-v2`)
- Microsoft ODBC Driver 18 for SQL Server (`msodbcsql18`, `unixodbc-dev`)
- Sur Windows : SQL Server avec TCP/IP activé sur le port 1433, authentification mixte,
  règle de pare-feu entrante TCP 1433 pour le réseau de la VM

## Étapes d'exécution

### 1. Projet et environnement Python
```bash
mkdir -p ~/mining-data-platform && cd ~/mining-data-platform
python3.11 -m venv .venv_lab
source .venv_lab/bin/activate
pip install -r requirements.txt
python --version && kedro --version
```

### 2. Variables d'environnement
```bash
cp .env.example .env
nano .env        # renseigner les vraies valeurs (jamais publiées)
```

### 3. MinIO
```bash
docker compose up -d
docker ps        # upl-minio : Up
```
Création des buckets (client `mc`, image communautaire `pgsty/mc`) :
```bash
docker run -it --rm --network host --entrypoint /bin/sh pgsty/mc
mc alias set upl http://localhost:9000 <MINIO_ROOT_USER> <MINIO_ROOT_PASSWORD>
mc mb upl/upl-bronze && mc mb upl/upl-silver && mc mb upl/upl-gold
mc ls upl
```
Test :
```bash
python Scripts/test_minio.py
```

| Bucket | Couche | Rôle |
|---|---|---|
| `upl-bronze` | Raw / Landing | Données brutes telles que reçues des sources |
| `upl-silver` | Cleaned / Standardized | Données nettoyées, typées, dédoublonnées |
| `upl-gold` | Curated / Analytics-ready | Données agrégées prêtes pour l'analyse et les tableaux de bord |

### 4. SQL Server (Windows)
1. SQL Server Configuration Manager → Protocoles → **TCP/IP activé**, IPAll : port **1433** → redémarrer le service.
2. SSMS → Propriétés du serveur → Sécurité → **Authentification SQL Server et Windows**.
3. Pare-feu (PowerShell administrateur) :
   ```powershell
   New-NetFirewallRule -DisplayName "SQL Server 1433 - VM Ubuntu" -Direction Inbound -Protocol TCP -LocalPort 1433 -RemoteAddress 192.168.56.0/24 -Action Allow
   ```
4. Exécuter `SQL/01_create_upl_dwh_and_upl_etl.sql` dans SSMS (mot de passe remplacé localement).

### 5. Tests depuis Ubuntu
```bash
nc -zv 192.168.56.1 1433          # connectivité TCP vers SQL Server
python Scripts/test_sqlserver.py  # connexion Python -> UPL_DWH
```

## Sécurité
- Aucun mot de passe n'est présent dans ce dépôt : les secrets sont dans `.env` (exclu par `.gitignore`).
- `TrustServerCertificate=yes` est utilisé en laboratoire car l'instance utilise un certificat auto-signé ;
  en production, installer un certificat reconnu et repasser à `no`.

## Résultats obtenus

| Test | Commande | Résultat |
|---|---|---|
| MinIO et buckets | `python Scripts/test_minio.py` | `[SUCCESS]` - upl-bronze, upl-silver, upl-gold OK |
| Réseau VM → Windows | `ping -c 3 192.168.56.1` | 0 % de perte |
| Port SQL Server | `nc -zv 192.168.56.1 1433` | `succeeded!` |
| Python → SQL Server | `python Scripts/test_sqlserver.py` | `[SUCCESS]` - base UPL_DWH, login upl_etl, SQL Server 2017 |

## Dépannage

- **`No route to host` / `Destination Host Unreachable` vers 192.168.56.1** : dans VirtualBox,
  vérifier que la carte 2 de la VM est en **« Réseau privé hôte »** et reliée à la carte
  Windows qui porte 192.168.56.1 (ici *VirtualBox Host-Only Ethernet Adapter #2*), puis
  `sudo netplan apply`.
- **Port 1433 absent de `netstat`** : activer TCP/IP et fixer `TcpPort = 1433` dans IPAll
  (Configuration Manager ou registre), puis redémarrer le service MSSQLSERVER.
- **Échec de connexion du login SQL** : activer l'authentification « SQL Server et Windows »
  (LoginMode = 2) et redémarrer le service.

Le rapport détaillé (explications, captures légendées, difficultés) est dans `Rapport_LAB01.pdf`.
