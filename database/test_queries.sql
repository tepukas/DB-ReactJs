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