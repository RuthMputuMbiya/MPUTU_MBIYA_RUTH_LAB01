/* =====================================================================
   LAB-01 - UPL Mining Data Platform
   Création de la base UPL_DWH et du login ETL upl_etl
   À exécuter dans SSMS, connecté à l'instance SQL Server Windows
   avec un compte administrateur (authentification Windows).
   Remplacer <MOT_DE_PASSE_FORT> avant exécution : ne jamais le publier.
   ===================================================================== */

-- 1. Base de données de l'entrepôt
IF DB_ID(N'UPL_DWH') IS NULL
    CREATE DATABASE UPL_DWH;
GO

-- 2. Login SQL utilisé par les traitements ETL (Python / Kedro)
IF NOT EXISTS (SELECT 1 FROM sys.server_principals WHERE name = N'upl_etl')
    CREATE LOGIN upl_etl
        WITH PASSWORD = N'<MOT_DE_PASSE_FORT>',
             DEFAULT_DATABASE = UPL_DWH,
             CHECK_POLICY = ON;
GO

-- 3. Utilisateur dans UPL_DWH et permissions prévues
USE UPL_DWH;
GO
IF NOT EXISTS (SELECT 1 FROM sys.database_principals WHERE name = N'upl_etl')
    CREATE USER upl_etl FOR LOGIN upl_etl;
GO
ALTER ROLE db_datareader ADD MEMBER upl_etl;  -- lecture des tables
ALTER ROLE db_datawriter ADD MEMBER upl_etl;  -- chargement des données
ALTER ROLE db_ddladmin  ADD MEMBER upl_etl;   -- création des tables Bronze/Silver/Gold
GO

-- 4. Vérifications (captures 11 et 12)
SELECT name, state_desc, create_date
FROM sys.databases
WHERE name = N'UPL_DWH';

SELECT name, type_desc, default_database_name, is_disabled
FROM sys.server_principals
WHERE name = N'upl_etl';

SELECT dp.name AS utilisateur, r.name AS role
FROM sys.database_role_members rm
JOIN sys.database_principals r  ON rm.role_principal_id   = r.principal_id
JOIN sys.database_principals dp ON rm.member_principal_id = dp.principal_id
WHERE dp.name = N'upl_etl';
GO
