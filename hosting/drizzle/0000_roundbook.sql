CREATE TABLE cloud_favorite (
  owner TEXT NOT NULL,
  fighter TEXT NOT NULL,
  PRIMARY KEY (owner, fighter)
);
--> statement-breakpoint
CREATE TABLE hidden_portrait (fighter TEXT PRIMARY KEY NOT NULL);
