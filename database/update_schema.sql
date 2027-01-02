USE DriftLT;
GO

IF COL_LENGTH('dbo.Stages', 'metadata_source_url') IS NULL
    ALTER TABLE dbo.Stages ADD metadata_source_url NVARCHAR(500);
GO

IF COL_LENGTH('dbo.StageResults', 'season_stage_points') IS NULL
    ALTER TABLE dbo.StageResults ADD season_stage_points DECIMAL(10,2);
GO

IF COL_LENGTH('dbo.StageResults', 'season_stage_position') IS NULL
    ALTER TABLE dbo.StageResults ADD season_stage_position INT;
GO

IF COL_LENGTH('dbo.StageResults', 'annual_source_url') IS NULL
    ALTER TABLE dbo.StageResults ADD annual_source_url NVARCHAR(500);
GO

IF COL_LENGTH('dbo.StageResults', 'calculated_qualification_position') IS NULL
    ALTER TABLE dbo.StageResults ADD calculated_qualification_position INT;
GO

IF OBJECT_ID('dbo.CK_Stages_Dates', 'C') IS NULL
    ALTER TABLE dbo.Stages WITH NOCHECK
    ADD CONSTRAINT CK_Stages_Dates
    CHECK (end_date IS NULL OR start_date IS NULL OR end_date >= start_date);
GO

IF OBJECT_ID('dbo.CK_Stages_Number', 'C') IS NULL
    ALTER TABLE dbo.Stages ADD CONSTRAINT CK_Stages_Number CHECK (stage_number > 0);
GO

IF OBJECT_ID('dbo.CK_StageResults_BattlePositions', 'C') IS NULL
    ALTER TABLE dbo.StageResults ADD CONSTRAINT CK_StageResults_BattlePositions
    CHECK (battle_position_from > 0 AND battle_position_to >= battle_position_from);
GO

IF OBJECT_ID('dbo.CK_Battles_Number', 'C') IS NULL
    ALTER TABLE dbo.Battles ADD CONSTRAINT CK_Battles_Number CHECK (match_number > 0);
GO
