// Manually checked against UFC.com on 19 December 2026. Venue-local dates.
export const schedule = [
  [
    "2027-01-16",
    "Rodriguez vs Garcia",
    "American Airlines Center",
    "Dallas, TX",
  ],
  ["2027-01-23", "Brady vs Bonfim", "Meta APEX", "Las Vegas, NV"],
  ["2027-01-30", "Van vs Kape", "Scotiabank Arena", "Toronto, Canada"],
  [
    "2027-02-06",
    "Salkilld vs Saint Denis",
    "Afterpay Arena",
    "Sydney Olympic Park, Australia",
  ],
  ["2027-02-13", "Pyfer vs Nickal", "Rocket Arena", "Cleveland, OH"],
];
export const stories = [
  [
    "Strickland and Imavov meet again in Orlando",
    "UFC announces a middleweight title rematch at Kia Center.",
    "ufc-returns-orlando-action-packed-card",
    "Announcement",
  ],
  [
    "How the judges scored UFC 335",
    "Review the official scorecards for the Las Vegas card.",
    "ufc-335-oliveira-vs-lopes-official-judges-scorecards",
    "Scorecards",
  ],
  [
    "Who earned a bonus in Las Vegas?",
    "The promotion names its standout performances from UFC 335.",
    "bonus-coverage-ufc-335-oliveira-vs-lopes",
    "Awards",
  ],
  [
    "Toronto gets a championship doubleheader",
    "Van and Kape headline UFC 336 at Scotiabank Arena.",
    "ufc-returns-to-toronto-with-world-championship-doubleheader-ufc-336",
    "Schedule",
  ],
];

export const matchups = [
  ["yair-rodriguez", "steve-garcia"],
  ["sean-brady", "gabriel-bonfim"],
  ["joshua-van", "manel-kape"],
  ["quillan-salkilld", "benoit-saint-denis"],
  ["joe-pyfer", "bo-nickal"],
];

export const fixtures = schedule.map(([day, title, venue, city], i) => ({
  day,
  title,
  venue,
  city,
  ids: matchups[i],
  start: Date.parse(day + "T20:00:00-05:00"),
  url:
    "https://www.ufc.com/event/" +
    [
      "ufc-fight-night-january-16-2027",
      "ufc-fight-night-january-23-2027",
      "ufc-336",
      "ufc-fight-night-february-06-2027",
      "ufc-fight-night-february-13-2027",
    ][i],
}));
