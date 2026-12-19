CREATE TABLE fan_pick (owner TEXT NOT NULL, day TEXT NOT NULL, fighter TEXT NOT NULL, PRIMARY KEY(owner,day));
--> statement-breakpoint
CREATE TABLE daily_metric (day TEXT NOT NULL, kind TEXT NOT NULL, total INTEGER NOT NULL, PRIMARY KEY(day,kind));
--> statement-breakpoint
CREATE TABLE daily_snapshot (day TEXT PRIMARY KEY, payload TEXT NOT NULL);
