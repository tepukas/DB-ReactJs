USE DriftLT;
GO

IF OBJECT_ID('dbo.AppUsers', 'U') IS NULL
BEGIN
CREATE TABLE dbo.AppUsers (
                              user_id INT IDENTITY(1,1) PRIMARY KEY,
                              username VARCHAR(30) NOT NULL UNIQUE,
                              password_hash NVARCHAR(255) NOT NULL
);
END;
GO