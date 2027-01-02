USE DriftLT;
GO

-- Kvalifikacijos taškų skaičiavimas
CREATE OR ALTER FUNCTION dbo.fn_QualificationPoints(
    @year INT,
    @score DECIMAL(10,2),
    @position INT
    )
    RETURNS DECIMAL(10,2)
    AS
BEGIN
    IF @year IS NULL OR @year NOT BETWEEN 2020 AND 2026 OR @score < 0 OR @score > 100
        RETURN NULL;

    IF @score = 0
        RETURN 0;

    IF @year <= 2021
        RETURN @score / 10.0;

RETURN CASE
           WHEN @position IS NULL OR @position < 1 THEN NULL
           WHEN @position = 1 THEN 12
           WHEN @position = 2 THEN 10
           WHEN @position = 3 THEN 8
           WHEN @position = 4 THEN 6
           WHEN @position <= 6 THEN 4
           WHEN @position <= 8 THEN 3
           WHEN @position <= 12 THEN 2
           WHEN @position <= 16 THEN 1
           WHEN @position <= 24 THEN 0.50
           WHEN @position <= 32 THEN 0.25
           WHEN @position <= 48 THEN 0.10
           ELSE 0
    END;
END;
GO

-- Dvikovų taškų skaičiavimas
CREATE OR ALTER FUNCTION dbo.fn_BattlePoints(
    @year INT,
    @position INT,
    @top48 BIT
    )
    RETURNS DECIMAL(10,2)
    AS
BEGIN
    IF @position IS NULL OR @position < 1
        OR @year IS NULL OR @year NOT BETWEEN 2020 AND 2026
        RETURN NULL;

RETURN CASE
           WHEN @position = 1 THEN 100
           WHEN @position = 2 THEN 88
           WHEN @position = 3 THEN
               CASE WHEN @year >= 2025 THEN 76 ELSE 78 END
           WHEN @position = 4 THEN
               CASE WHEN @year >= 2025 THEN 64 ELSE 69 END
           WHEN @position <= 8 THEN
               CASE
                   WHEN @year <= 2021 THEN 60
                   WHEN @year <= 2024 THEN 61
                   ELSE 48
                   END
           WHEN @position <= 16 THEN
               CASE
                   WHEN @year <= 2021 THEN 50
                   WHEN @year <= 2024 THEN 54
                   ELSE 32
                   END
           WHEN @position <= 32 THEN
               CASE
                   WHEN @year <= 2021 THEN 25
                   WHEN @year <= 2024 THEN 24
                   ELSE 16
                   END
           WHEN @year <= 2021 THEN 1
           WHEN @year <= 2024 AND @position > 48 THEN 1
           WHEN @year >= 2025 AND @position <= 48 THEN 10
           WHEN @top48 IS NULL THEN NULL
           WHEN @top48 = 1 AND @position > 48 THEN 1
           WHEN @year >= 2025 THEN 10
           WHEN @top48 = 1 THEN 12
           ELSE 1
    END;
END;
GO

-- Sezono taškų skaičiavimas
CREATE OR ALTER FUNCTION dbo.fn_SeasonPoints(
    @year INT,
    @league VARCHAR(10),
    @driver_id INT,
    @stages_held INT
    )
    RETURNS DECIMAL(12,2)
    AS
BEGIN
    IF @year IS NULL OR @year NOT BETWEEN 2020 AND 2026
        OR @stages_held IS NULL OR @stages_held <= 0
        RETURN NULL;

    DECLARE @known INT;
    DECLARE @positive INT;
    DECLARE @limit INT;
    DECLARE @missing INT;

SELECT
    @known = COUNT(r.season_stage_points),
    @missing = COUNT(CASE WHEN r.season_stage_position IS NOT NULL
                           AND r.season_stage_points IS NULL THEN 1 END),
    @positive = COUNT(
            CASE WHEN r.season_stage_points > 0 THEN 1 END
                )
FROM StageResults r
         JOIN Stages s ON s.stage_id = r.stage_id
WHERE s.season_year = @year
  AND s.league_code = @league
  AND r.driver_id = @driver_id;

    IF @known = 0 OR @missing > 0
        RETURN NULL;

SET @limit = CASE
        WHEN @year >= 2024 THEN 5
        WHEN @stages_held > 5 AND @positive = @stages_held
            THEN @stages_held - 1
        ELSE @known
END;

RETURN (
    SELECT SUM(points)
    FROM (
             SELECT TOP (@limit)
                 r.season_stage_points AS points
             FROM StageResults r
                      JOIN Stages s ON s.stage_id = r.stage_id
             WHERE s.season_year = @year
               AND s.league_code = @league
               AND r.driver_id = @driver_id
               AND r.season_stage_points IS NOT NULL
             ORDER BY r.season_stage_points DESC
         ) AS results
);
END;
GO

-- Trijų geriausių kiekvienos lygos vairuotojų paieška
CREATE OR ALTER PROCEDURE dbo.GetSeasonPodium
    @year INT
    AS
BEGIN
    SET NOCOUNT ON;

SELECT r.league_code, r.season_position,
       d.driver_id, d.full_name, t.team_name,
       r.published_points
FROM SeasonResults r
         JOIN Drivers d ON d.driver_id = r.driver_id
         LEFT JOIN Teams t ON t.team_id = r.team_id
WHERE r.season_year = @year
  AND r.season_position BETWEEN 1 AND 3
ORDER BY r.league_code, r.season_position;
END;
GO

-- Pasirinkto etapo dvikovų ir nugalėtojų paieška
CREATE OR ALTER PROCEDURE dbo.GetStageBattles
    @year INT,
    @league VARCHAR(10),
    @stage INT
    AS
BEGIN
    SET NOCOUNT ON;

SELECT b.round_name, b.match_number,
       b.first_driver_id, b.second_driver_id, b.winner_driver_id,
       d1.full_name AS first_driver,
       d2.full_name AS second_driver,
       w.full_name AS winner
FROM Battles b
         JOIN Stages s ON s.stage_id = b.stage_id
         JOIN Drivers d1 ON d1.driver_id = b.first_driver_id
         LEFT JOIN Drivers d2 ON d2.driver_id = b.second_driver_id
         LEFT JOIN Drivers w ON w.driver_id = b.winner_driver_id
WHERE s.season_year = @year
  AND s.league_code = @league
  AND s.stage_number = @stage
ORDER BY CASE b.round_name
             WHEN 'TOP48' THEN 1
             WHEN 'TOP32' THEN 2
             WHEN 'TOP16' THEN 3
             WHEN 'TOP8' THEN 4
             WHEN 'TOP4' THEN 5
             WHEN 'THIRD' THEN 6
             WHEN 'FINAL' THEN 7
             ELSE 8
             END, b.match_number;
END;
GO

-- Pasirinkto etapo dalyvių ir kvalifikacijos rezultatų paieška
CREATE OR ALTER PROCEDURE dbo.GetStageDrivers
    @year INT,
    @league VARCHAR(10),
    @stage INT
    AS
BEGIN
    SET NOCOUNT ON;

SELECT d.driver_id, d.full_name, t.team_name,
       r.start_number,
       r.qualification_run1,
       r.qualification_run2,
       r.published_best_score,
       COALESCE(r.published_best_score, GREATEST(r.qualification_run1, r.qualification_run2)) AS best_score,
       NULLIF(r.qualification_position, 0) AS qualification_position, r.calculated_qualification_position,
       r.qualification_points,
       r.battle_position_from,
       r.battle_position_to,
       r.battle_points,
       r.stage_position,
       r.published_stage_points, r.season_stage_position, r.season_stage_points
FROM StageResults r
         JOIN Stages s ON s.stage_id = r.stage_id
         JOIN Drivers d ON d.driver_id = r.driver_id
         LEFT JOIN Teams t ON t.team_id = r.team_id
WHERE s.season_year = @year
  AND s.league_code = @league
  AND s.stage_number = @stage
ORDER BY
    CASE WHEN COALESCE(NULLIF(r.qualification_position, 0), r.calculated_qualification_position) IS NULL THEN 1 ELSE 0 END,
    COALESCE(NULLIF(r.qualification_position, 0), r.calculated_qualification_position), d.full_name;
END;
GO

-- Kvalifikacijos ir dvikovų dalyvių skaičiavimas
CREATE OR ALTER PROCEDURE dbo.GetStageParticipation
    @year INT
    AS
BEGIN
    SET NOCOUNT ON;

WITH Qualification AS (
    SELECT stage_id, COUNT(*) AS driver_count
    FROM StageResults
    WHERE qualification_position > 0
       OR qualification_run1 IS NOT NULL
       OR qualification_run2 IS NOT NULL
       OR published_best_score IS NOT NULL
       OR qualification_points > 0
    GROUP BY stage_id
),
     BattleDrivers AS (
         SELECT stage_id, first_driver_id AS driver_id
         FROM Battles
         WHERE second_driver_id IS NOT NULL

         UNION

         SELECT stage_id, second_driver_id
         FROM Battles
         WHERE second_driver_id IS NOT NULL
     ),
     BattleCounts AS (
         SELECT b.stage_id, COUNT(DISTINCT d.driver_id) AS driver_count
         FROM (
             SELECT DISTINCT stage_id
             FROM Battles
             WHERE second_driver_id IS NOT NULL OR winner_driver_id = first_driver_id
         ) b
         LEFT JOIN BattleDrivers d ON d.stage_id = b.stage_id
         GROUP BY b.stage_id
     )
SELECT s.league_code, s.stage_number, s.location,
       q.driver_count AS qualification_participants,
       b.driver_count AS battle_participants
FROM Stages s
         LEFT JOIN Qualification q ON q.stage_id = s.stage_id
         LEFT JOIN BattleCounts b ON b.stage_id = s.stage_id
WHERE s.season_year = @year
ORDER BY s.league_code, s.stage_number;
END;
GO

-- Daugiausiai etapų laimėjusių vairuotojų paieška
CREATE OR ALTER PROCEDURE dbo.GetMostStageWins
    @from_year INT,
    @to_year INT
    AS
BEGIN
    SET NOCOUNT ON;

WITH Wins AS (
    SELECT s.league_code, r.driver_id, COUNT(*) AS wins
    FROM StageResults r
             JOIN Stages s ON s.stage_id = r.stage_id
    WHERE COALESCE(r.season_stage_position, r.stage_position) = 1
      AND s.season_year BETWEEN @from_year AND @to_year
    GROUP BY s.league_code, r.driver_id
),
     Ranked AS (
         SELECT *,
                DENSE_RANK() OVER (
                PARTITION BY league_code ORDER BY wins DESC
            ) AS position
FROM Wins
    )
SELECT r.league_code, d.driver_id, d.full_name, r.wins
FROM Ranked r
         JOIN Drivers d ON d.driver_id = r.driver_id
WHERE r.position = 1
ORDER BY r.league_code, d.full_name;
END;
GO

-- Pasirinkto sezono ir lygos rezultatai
CREATE OR ALTER PROCEDURE dbo.GetSeasonResults
    @year INT,
    @league VARCHAR(10)
    AS
BEGIN
    SET NOCOUNT ON;

SELECT r.season_position, d.driver_id,
       d.full_name, t.team_name, r.published_points
FROM SeasonResults r
         JOIN Drivers d ON d.driver_id = r.driver_id
         LEFT JOIN Teams t ON t.team_id = r.team_id
WHERE r.season_year = @year
  AND r.league_code = @league
ORDER BY
    CASE WHEN r.season_position IS NULL THEN 1 ELSE 0 END,
    r.season_position, r.published_points DESC;
END;
GO

-- Vairuotojo dalyvavimo istorija
CREATE OR ALTER PROCEDURE dbo.GetDriverHistory
    @driver_id INT
    AS
BEGIN
    SET NOCOUNT ON;

SELECT d.full_name, s.season_year, s.league_code,
       s.stage_number, s.location, t.team_name,
       NULLIF(r.qualification_position, 0) AS qualification_position, r.stage_position,
       r.published_stage_points, r.season_stage_position, r.season_stage_points
FROM StageResults r
         JOIN Drivers d ON d.driver_id = r.driver_id
         JOIN Stages s ON s.stage_id = r.stage_id
         LEFT JOIN Teams t ON t.team_id = r.team_id
WHERE r.driver_id = @driver_id
ORDER BY s.season_year DESC, s.league_code, s.stage_number;
END;
GO

-- Keliose lygose dalyvavusių vairuotojų paieška
CREATE OR ALTER PROCEDURE dbo.GetMultiLeagueDrivers
    @year INT
    AS
BEGIN
    SET NOCOUNT ON;

SELECT d.driver_id, d.full_name,
       COUNT(DISTINCT s.league_code) AS league_count
FROM StageResults r
         JOIN Drivers d ON d.driver_id = r.driver_id
         JOIN Stages s ON s.stage_id = r.stage_id
WHERE s.season_year = @year
GROUP BY d.driver_id, d.full_name
HAVING COUNT(DISTINCT s.league_code) > 1
ORDER BY league_count DESC, d.full_name;
END;
GO

-- Apskaičiuotų ir paskelbtų etapo taškų palyginimas
CREATE OR ALTER PROCEDURE dbo.GetCalculatedStage
    @year INT,
    @league VARCHAR(10),
    @stage INT
    AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @stage_id INT;
    DECLARE @top48 BIT;

SELECT @stage_id = stage_id
FROM Stages
WHERE season_year = @year
  AND league_code = @league
  AND stage_number = @stage;

SET @top48 = CASE
        WHEN EXISTS (
            SELECT 1 FROM Battles
            WHERE stage_id = @stage_id AND round_name = 'TOP48'
        ) THEN 1
        WHEN EXISTS (
            SELECT 1 FROM Battles
            WHERE stage_id = @stage_id
              AND round_name = 'TOP32'
        ) AND (
            SELECT COUNT(*) FROM Battles
            WHERE stage_id = @stage_id AND round_name = 'TOP32'
        ) = 16 THEN 0
        ELSE NULL
END;

SELECT d.driver_id, d.full_name,
       NULLIF(r.qualification_position, 0) AS qualification_position, r.calculated_qualification_position,
       r.battle_position_from,
       p.qualification_points AS calculated_qualification_points,
       p.battle_points AS calculated_battle_points,
       p.qualification_points + p.battle_points AS calculated_stage_points,
       r.published_stage_points, r.season_stage_points,
       p.qualification_points + p.battle_points - r.published_stage_points AS difference
FROM StageResults r
         JOIN Drivers d ON d.driver_id = r.driver_id
    CROSS APPLY (
        SELECT COALESCE(
            r.published_best_score,
            GREATEST(r.qualification_run1, r.qualification_run2)
        ) AS best_score,
        COALESCE(NULLIF(r.qualification_position, 0), r.calculated_qualification_position) AS position
    ) q
    CROSS APPLY (
        SELECT dbo.fn_QualificationPoints(
            @year, q.best_score, q.position
        ) AS qualification_points,
        CASE
            WHEN q.best_score = 0 THEN 0
            WHEN r.battle_position_from IS NULL AND q.best_score > 0
                AND (q.position > 48 OR (@year <= 2021 AND q.position > 32))
                AND NOT EXISTS (
                    SELECT 1 FROM Battles b WHERE b.stage_id = r.stage_id
                        AND (b.first_driver_id = r.driver_id OR b.second_driver_id = r.driver_id)
                )
                THEN dbo.fn_BattlePoints(@year, q.position, @top48)
            ELSE dbo.fn_BattlePoints(
                @year, r.battle_position_from, @top48
            )
        END AS battle_points
    ) p
WHERE r.stage_id = @stage_id
ORDER BY p.qualification_points + p.battle_points DESC;
END;
GO

-- Sezono rezultatų perskaičiavimas ir rikiavimas
CREATE OR ALTER PROCEDURE dbo.GetCalculatedSeason
    @year INT,
    @league VARCHAR(10),
    @stages_held INT = NULL
    AS
BEGIN
    SET NOCOUNT ON;

    IF @stages_held IS NULL
SELECT @stages_held = COUNT(*)
FROM Stages s
WHERE season_year = @year
  AND league_code = @league
  AND EXISTS (SELECT 1 FROM StageResults r WHERE r.stage_id = s.stage_id);

WITH SeasonStages AS (
    SELECT stage_id, stage_number, start_date
    FROM Stages
    WHERE season_year = @year AND league_code = @league
),
     Results AS (
         SELECT r.stage_id, r.driver_id, CASE WHEN r.season_stage_points > 0 THEN
                    COALESCE(r.season_stage_position, r.stage_position,
                        CASE WHEN r.battle_position_from = r.battle_position_to
                             THEN r.battle_position_from END)
                END AS stage_position, r.season_stage_points, s.stage_number
         FROM StageResults r
                  JOIN SeasonStages s ON s.stage_id = r.stage_id
     ),
     Competitors AS (
         SELECT r.driver_id, d.full_name,
                r.season_position, r.published_points,
                dbo.fn_SeasonPoints(
                        @year, @league, r.driver_id, @stages_held
                ) AS calculated_points
         FROM SeasonResults r
                  JOIN Drivers d ON d.driver_id = r.driver_id
         WHERE r.season_year = @year AND r.league_code = @league
     ),
     Positions AS (
         SELECT DISTINCT stage_position
         FROM Results
         WHERE stage_position IS NOT NULL
     ),
     PositionCounts AS (
         SELECT c.driver_id, p.stage_position,
                COUNT(r.stage_id) AS total
         FROM Competitors c
                  CROSS JOIN Positions p
                  LEFT JOIN Results r
                            ON r.driver_id = c.driver_id
                                AND r.stage_position = p.stage_position
         GROUP BY c.driver_id, p.stage_position
     ),
     PositionKeys AS (
         SELECT driver_id,
                STRING_AGG(
                    RIGHT('000' + CAST(total AS VARCHAR(3)), 3), ''
                ) WITHIN GROUP (ORDER BY stage_position) AS position_key
FROM PositionCounts
GROUP BY driver_id
    ),
    LatestKeys AS (
SELECT c.driver_id,
    STRING_AGG(
    RIGHT('00000' + CAST(
    COALESCE(r.stage_position, 99999) AS VARCHAR(5)
    ), 5), ''
    ) WITHIN GROUP (ORDER BY s.start_date DESC, s.stage_number DESC) AS latest_key
FROM Competitors c
    CROSS JOIN SeasonStages s
    LEFT JOIN Results r
ON r.driver_id = c.driver_id AND r.stage_id = s.stage_id
GROUP BY c.driver_id
    )
    , MissingPlaces AS (
        SELECT driver_id, COUNT(*) AS missing
        FROM Results
        WHERE season_stage_points > 0 AND stage_position IS NULL
        GROUP BY driver_id
    ), TieGroups AS (
        SELECT c.calculated_points, COUNT(*) AS tied,
               SUM(COALESCE(m.missing, 0)) AS missing
        FROM Competitors c
        LEFT JOIN MissingPlaces m ON m.driver_id = c.driver_id
        WHERE c.season_position IS NOT NULL AND c.calculated_points IS NOT NULL
        GROUP BY c.calculated_points
    ), Ranked AS (
        SELECT c.driver_id,
               RANK() OVER (
                   ORDER BY c.calculated_points DESC,
                            p.position_key DESC, l.latest_key
               ) AS calculated_position,
               CASE WHEN g.tied > 1 AND g.missing > 0 THEN 1 ELSE 0 END AS incomplete_tie
        FROM Competitors c
        LEFT JOIN PositionKeys p ON p.driver_id = c.driver_id
        LEFT JOIN LatestKeys l ON l.driver_id = c.driver_id
        JOIN TieGroups g ON g.calculated_points = c.calculated_points
        WHERE c.season_position IS NOT NULL AND c.calculated_points IS NOT NULL
    )
SELECT c.driver_id, c.full_name,
       c.season_position AS published_position,
       c.published_points,
       c.calculated_points,
       CASE WHEN r.incomplete_tie = 0 THEN r.calculated_position END AS calculated_position,
       CASE
           WHEN c.calculated_points IS NULL THEN N'Nepakanka metinės suvestinės etapų taškų'
           WHEN r.incomplete_tie = 1 THEN N'Nepakanka etapų vietų lygybei išspręsti'
           WHEN c.season_position IS NULL THEN N'Oficiali sezono vieta nepaskelbta'
       END AS rank_status,
       c.calculated_points - c.published_points AS difference
FROM Competitors c
         LEFT JOIN Ranked r ON r.driver_id = c.driver_id
ORDER BY
    CASE WHEN r.calculated_position IS NULL THEN 1 ELSE 0 END,
    r.calculated_position, c.full_name;
END;
GO
