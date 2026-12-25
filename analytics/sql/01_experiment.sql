-- Input key = split x segment x assignment x exposure x visit x conversion.
-- Aggregate with frequency weights. Do not restrict causal comparisons to exposed users.
CREATE TABLE Arms AS
SELECT sample AS Split, CASE treated WHEN 1 THEN 'Treatment' ELSE 'Control' END AS Arm,
 SUM(users) AS PeopleN,SUM(users*visited) AS VisitN,SUM(users*converted) AS SaleN,
 SUM(users*exposed) AS SeenN,SUM(users*visited*converted) AS BothN
FROM cells GROUP BY sample,treated ORDER BY sample,treated;

CREATE VIEW pairs AS
SELECT sample AS Split,segment AS Band,
 SUM(users*treated) AS NT,SUM(users*(1-treated)) AS NC,
 SUM(users*treated*converted) AS CT,SUM(users*(1-treated)*converted) AS CC,
 SUM(users*treated*visited) AS VT,SUM(users*(1-treated)*visited) AS VC
FROM cells GROUP BY sample,segment;

CREATE TABLE Buckets AS
WITH rates AS (SELECT *,1.0*CT/NT AS RateT,1.0*CC/NC AS RateC FROM pairs),
scores AS (SELECT *,10000*(RateT-RateC) AS Diff FROM rates)
SELECT *,ROW_NUMBER() OVER(PARTITION BY Split ORDER BY Diff DESC,Band) AS LiftRank,
 ROW_NUMBER() OVER(PARTITION BY Split ORDER BY RateT DESC,Band) AS ResponseRank
FROM scores ORDER BY Split,Band;

CREATE TABLE Effects AS
WITH totals AS (
 SELECT 'All' AS Scope,SUM(NT) AS NT,SUM(NC) AS NC,SUM(CT) AS CT,SUM(CC) AS CC,SUM(VT) AS VT,SUM(VC) AS VC FROM pairs
 UNION ALL SELECT Split,SUM(NT),SUM(NC),SUM(CT),SUM(CC),SUM(VT),SUM(VC) FROM pairs GROUP BY Split)
SELECT Scope,'Conversion' AS Outcome,NT,NC,CT AS YT,CC AS YC FROM totals
UNION ALL SELECT Scope,'Visit',NT,NC,VT,VC FROM totals;
