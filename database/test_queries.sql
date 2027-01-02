USE DriftLT;
GO

-- Kvalifikacijos taškai
SELECT
    dbo.fn_QualificationPoints(2020, 85, 1) AS Points2020,
    dbo.fn_QualificationPoints(2023, 85, 1) AS Points2023;

-- Dvikovų taškai
SELECT
    dbo.fn_BattlePoints(2020, 5, 0) AS Points2020,
    dbo.fn_BattlePoints(2023, 5, 0) AS Points2023,
    dbo.fn_BattlePoints(2025, 5, 0) AS Points2025;

-- Sezono taškai
SELECT dbo.fn_SeasonPoints(
               2022, 'PRO', 1, 5
       ) AS SeasonPoints;

-- Trijų geriausių vairuotojų rezultatai
EXEC dbo.GetSeasonPodium 2022;

-- Etapo dvikovos
EXEC dbo.GetStageBattles 2023, 'PRO', 2;

-- Etapo dalyviai
EXEC dbo.GetStageDrivers 2023, 'PRO', 2;

-- Dalyvių skaičius
EXEC dbo.GetStageParticipation 2022;

-- Daugiausiai etapų laimėję vairuotojai
EXEC dbo.GetMostStageWins 2020, 2026;

-- Sezono rezultatai
EXEC dbo.GetSeasonResults 2022, 'PRO';

-- Vairuotojo istorija
EXEC dbo.GetDriverHistory 1;

-- Keliose lygose dalyvavę vairuotojai
EXEC dbo.GetMultiLeagueDrivers 2022;

-- Etapo taškų perskaičiavimas
EXEC dbo.GetCalculatedStage 2023, 'PRO', 2;

-- Sezono taškų perskaičiavimas
EXEC dbo.GetCalculatedSeason 2022, 'PRO', 5;

-- Netinkamos etapų datos
SELECT * FROM Stages WHERE end_date < start_date;

-- Etapai be rezultatų
SELECT season_year, league_code, stage_number, location
FROM Stages s
WHERE NOT EXISTS (SELECT 1 FROM StageResults r WHERE r.stage_id = s.stage_id);

-- Metinės įskaitos taškų skirtumai
SELECT r.season_year, r.league_code, d.full_name,
       r.published_points, p.calculated_points,
       p.calculated_points - r.published_points AS difference
FROM SeasonResults r
JOIN Drivers d ON d.driver_id = r.driver_id
CROSS APPLY (
    SELECT COUNT(*) AS held
    FROM Stages s
    WHERE s.season_year = r.season_year AND s.league_code = r.league_code
      AND EXISTS (SELECT 1 FROM StageResults t WHERE t.stage_id = s.stage_id)
) s
CROSS APPLY (
    SELECT dbo.fn_SeasonPoints(r.season_year, r.league_code, r.driver_id, s.held)
        AS calculated_points
) p
WHERE p.calculated_points IS NULL OR p.calculated_points <> r.published_points
ORDER BY r.season_year, r.league_code, d.full_name;


-- Kontroliniai testai
IF EXISTS (SELECT 1 FROM Stages WHERE end_date < start_date)
    THROW 50001, N'Netinkamos etapų datos', 1;

IF ISNULL(dbo.fn_QualificationPoints(2020, 85, 1), -1) <> 8.5
    OR ISNULL(dbo.fn_QualificationPoints(2023, 85, 1), -1) <> 12
    OR dbo.fn_QualificationPoints(2020, NULL, 1) IS NOT NULL
    OR ISNULL(dbo.fn_BattlePoints(2022, 40, 1), -1) <> 12
    OR ISNULL(dbo.fn_BattlePoints(2022, 49, NULL), -1) <> 1
    OR ISNULL(dbo.fn_BattlePoints(2025, 5, 0), -1) <> 48
    OR dbo.fn_BattlePoints(2025, 49, NULL) IS NOT NULL
    THROW 50002, N'Klaidingos taškų taisyklės', 1;

IF NOT EXISTS (
    SELECT 1 FROM SeasonResults r JOIN Drivers d ON d.driver_id = r.driver_id
    WHERE r.season_year = 2022 AND r.league_code = 'PRO'
        AND d.full_name = N'Andrius Vasiliauskas'
        AND dbo.fn_SeasonPoints(2022, 'PRO', r.driver_id, 5) = 390
)
    THROW 50003, N'Kontrolinis sezono rezultatas nesutampa', 1;

SET XACT_ABORT ON;
BEGIN TRANSACTION;

INSERT INTO Leagues (league_code) VALUES ('TEST');
INSERT INTO Drivers (driver_id, full_name)
VALUES (-1, N'Testinis Pirmas'), (-2, N'Testinis Antras'),
       (-3, N'Testinis Trečias'), (-4, N'Testinis Nepilnas');

INSERT INTO Stages (stage_id, season_year, league_code, stage_number, start_date)
VALUES (-1, 2024, 'TEST', 1, '20240401'), (-2, 2024, 'TEST', 2, '20240501'),
       (-3, 2024, 'TEST', 3, '20240601'), (-4, 2024, 'TEST', 4, '20240701'),
       (-5, 2024, 'TEST', 5, '20240801'), (-6, 2024, 'TEST', 6, '20240901');

INSERT INTO StageResults (stage_id, driver_id, season_stage_position, season_stage_points)
VALUES (-1, -1, 1, 112), (-2, -1, 2, 89), (-3, -1, 17, 25),
       (-4, -1, 2, 90),  (-5, -1, 3, 90), (-6, -1, 1, 104),
       (-1, -2, 1, 112), (-2, -2, 1, 104), (-3, -2, 17, 25),
       (-4, -2, 2, 90),  (-5, -2, 3, 90),  (-6, -2, 2, 89),
       (-1, -3, 2, 100), (-2, -3, 2, 95), (-3, -3, 2, 95),
       (-4, -3, 2, 95),  (-5, -3, 2, 100), (-6, -3, 2, 10),
       (-1, -4, 5, NULL);

INSERT INTO SeasonResults (season_year, league_code, driver_id, season_position, published_points)
VALUES (2024, 'TEST', -1, 1, 485), (2024, 'TEST', -2, 2, 485),
       (2024, 'TEST', -3, 3, 485);

IF ISNULL(dbo.fn_SeasonPoints(2024, 'TEST', -1, 6), -1) <> 485
    OR dbo.fn_SeasonPoints(2024, 'TEST', -4, 6) IS NOT NULL
    THROW 50004, N'Nepavyko penkių geriausių etapų arba nežinomų taškų testas', 1;

UPDATE Stages SET season_year = 2023 WHERE league_code = 'TEST';
IF ISNULL(dbo.fn_SeasonPoints(2023, 'TEST', -1, 6), -1) <> 485
    THROW 50005, N'2023 m. neatmestas silpniausias etapas', 1;

UPDATE StageResults SET season_stage_points = 0 WHERE stage_id = -3 AND driver_id = -1;
UPDATE StageResults SET season_stage_points = 20 WHERE stage_id = -6 AND driver_id = -1;
IF ISNULL(dbo.fn_SeasonPoints(2023, 'TEST', -1, 6), -1) <> 401
    THROW 50006, N'2023 m. silpniausias etapas atmestas be pagrindo', 1;

UPDATE Stages SET season_year = 2024 WHERE league_code = 'TEST';
UPDATE StageResults
SET season_stage_points = CASE stage_id WHEN -3 THEN 25 WHEN -6 THEN 104 END
WHERE driver_id = -1 AND stage_id IN (-3, -6);

DECLARE @ranks TABLE (
    driver_id INT, full_name NVARCHAR(150), published_position INT,
    published_points DECIMAL(10,2), calculated_points DECIMAL(12,2),
    calculated_position BIGINT, rank_status NVARCHAR(100), difference DECIMAL(13,2)
);
INSERT INTO @ranks EXEC dbo.GetCalculatedSeason 2024, 'TEST';
IF (SELECT COUNT(*) FROM @ranks WHERE calculated_position = -driver_id) <> 3
    THROW 50007, N'Klaidinga vienodų sezono taškų rikiavimo tvarka', 1;

DECLARE @wins TABLE (league_code VARCHAR(10), driver_id INT, full_name NVARCHAR(150), wins INT);
INSERT INTO @wins EXEC dbo.GetMostStageWins 2024, 2024;
IF (SELECT COUNT(*) FROM @wins WHERE league_code = 'TEST' AND wins = 2 AND driver_id IN (-1, -2)) <> 2
    THROW 50008, N'Rodyti visus daugiausiai pergalių turinčius vairuotojus', 1;

INSERT INTO Battles (stage_id, round_name, match_number, first_driver_id, winner_driver_id)
VALUES (-1, 'TOP16', 1, -1, -1), (-3, 'TOP16', 1, -1, NULL);
DECLARE @participation TABLE (
    league_code VARCHAR(10), stage_number INT, location NVARCHAR(150),
    qualification_participants INT, battle_participants INT
);
INSERT INTO @participation EXEC dbo.GetStageParticipation 2024;
IF (SELECT COUNT(*) FROM @participation WHERE league_code = 'TEST'
    AND ((stage_number = 1 AND battle_participants = 0)
         OR (stage_number IN (2, 3) AND battle_participants IS NULL))) <> 3
    THROW 50009, N'Į statistiką įtrauktas perėjimas be varžovo arba nežinomas skaičius', 1;

ROLLBACK TRANSACTION;

SELECT N'Kontroliniai testai sėkmingi' AS result;
