-- Freeze rankings on Train. Evaluate only against the Test sample.
CREATE TABLE Evaluation AS
SELECT a.Band,a.LiftRank,a.ResponseRank,a.Diff AS TrainDiff,b.Diff AS TestDiff,
 b.NT+b.NC AS SizeN,b.NT,b.NC,b.RateT,b.RateC
FROM Buckets a JOIN Buckets b ON a.Band=b.Band
WHERE a.Split='Train' AND b.Split='Test' ORDER BY a.LiftRank;
