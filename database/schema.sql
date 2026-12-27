CREATE DATABASE DriftLT;
GO

USE DriftLT;
GO

CREATE TABLE Seasons (
                         season_year SMALLINT PRIMARY KEY
);

CREATE TABLE Leagues (
                         league_code VARCHAR(10) PRIMARY KEY
);

CREATE TABLE Drivers (
                         driver_id INT PRIMARY KEY,
                         full_name NVARCHAR(150) NOT NULL
);

CREATE TABLE Teams (
                       team_id INT PRIMARY KEY,
                       team_name NVARCHAR(200) NOT NULL
);

CREATE TABLE Organizers (
                            organizer_id INT PRIMARY KEY,
                            organizer_name NVARCHAR(200) NOT NULL
);

CREATE TABLE Stages (
                        stage_id INT PRIMARY KEY,
                        season_year SMALLINT NOT NULL REFERENCES Seasons(season_year),
                        league_code VARCHAR(10) NOT NULL REFERENCES Leagues(league_code),
                        stage_number INT NOT NULL,
                        start_date DATE,
                        end_date DATE,
                        location NVARCHAR(150),
                        organizer_id INT REFERENCES Organizers(organizer_id),
                        source_url NVARCHAR(500),
                        UNIQUE (season_year, league_code, stage_number)
);

CREATE TABLE StageResults (
                              stage_id INT NOT NULL REFERENCES Stages(stage_id),
                              driver_id INT NOT NULL REFERENCES Drivers(driver_id),
                              team_id INT REFERENCES Teams(team_id),
                              start_number NVARCHAR(20),
                              bracket_seed INT,
                              qualification_run1 DECIMAL(10,2),
                              qualification_run2 DECIMAL(10,2),
                              published_best_score DECIMAL(10,2),
                              qualification_position INT,
                              qualification_points DECIMAL(10,2),
                              battle_position_from INT,
                              battle_position_to INT,
                              battle_points DECIMAL(10,2),
                              stage_position INT,
                              published_stage_points DECIMAL(10,2),
                              source_url NVARCHAR(500),
                              PRIMARY KEY (stage_id, driver_id)
);

CREATE TABLE Battles (
                         stage_id INT NOT NULL REFERENCES Stages(stage_id),
                         round_name VARCHAR(10) NOT NULL,
                         match_number INT NOT NULL,
                         first_driver_id INT NOT NULL,
                         second_driver_id INT,
                         winner_driver_id INT,
                         source_url NVARCHAR(500),
                         PRIMARY KEY (stage_id, round_name, match_number),
                         FOREIGN KEY (stage_id, first_driver_id) REFERENCES StageResults(stage_id, driver_id),
                         FOREIGN KEY (stage_id, second_driver_id) REFERENCES StageResults(stage_id, driver_id),
                         FOREIGN KEY (stage_id, winner_driver_id) REFERENCES StageResults(stage_id, driver_id),
                         CHECK (first_driver_id <> second_driver_id),
                         CHECK (winner_driver_id IS NULL OR winner_driver_id = first_driver_id OR
                                (second_driver_id IS NOT NULL AND winner_driver_id = second_driver_id))
);

CREATE TABLE SeasonResults (
                               season_year SMALLINT NOT NULL REFERENCES Seasons(season_year),
                               league_code VARCHAR(10) NOT NULL REFERENCES Leagues(league_code),
                               driver_id INT NOT NULL REFERENCES Drivers(driver_id),
                               team_id INT REFERENCES Teams(team_id),
                               season_position INT,
                               published_points DECIMAL(10,2) NOT NULL,
                               source_url NVARCHAR(500),
                               PRIMARY KEY (season_year, league_code, driver_id)
);

INSERT INTO Seasons VALUES (2020), (2021), (2022), (2023), (2024), (2025), (2026);
INSERT INTO Leagues VALUES ('STREET'), ('SEMI-PRO'), ('PRO');
GO