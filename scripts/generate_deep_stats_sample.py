from __future__ import annotations

import csv
from datetime import date, timedelta
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SAMPLE_DIR = ROOT / "data" / "sample"

FIGHT_COLUMNS = [
    "event_name",
    "event_date",
    "location",
    "city",
    "state_region",
    "country",
    "weight_class",
    "is_title_fight",
    "red_fighter",
    "blue_fighter",
    "winner",
    "method",
    "finish_round",
    "finish_time",
    "scheduled_rounds",
    "red_sig_strikes_landed",
    "red_sig_strikes_attempted",
    "blue_sig_strikes_landed",
    "blue_sig_strikes_attempted",
    "red_takedowns_landed",
    "red_takedowns_attempted",
    "blue_takedowns_landed",
    "blue_takedowns_attempted",
    "red_control_seconds",
    "blue_control_seconds",
]

FIGHTER_COLUMNS = ["fighter_name", "nickname", "country", "stance", "height_cm", "reach_cm", "birth_date"]

LOCATIONS = [
    ("Las Vegas, Nevada, United States", "Las Vegas", "Nevada", "United States"),
    ("New York City, New York, United States", "New York City", "New York", "United States"),
    ("Abu Dhabi, United Arab Emirates", "Abu Dhabi", "", "United Arab Emirates"),
    ("London, England, United Kingdom", "London", "England", "United Kingdom"),
    ("Rio de Janeiro, Brazil", "Rio de Janeiro", "", "Brazil"),
    ("Toronto, Ontario, Canada", "Toronto", "Ontario", "Canada"),
]

DIVISIONS = {
    "Lightweight": {
        "fighters": [
            "Islam Makhachev",
            "Charles Oliveira",
            "Justin Gaethje",
            "Max Holloway",
            "Arman Tsarukyan",
            "Dustin Poirier",
            "Michael Chandler",
            "Conor McGregor",
            "Khabib Nurmagomedov",
            "Beneil Dariush",
        ],
        "methods": ["KO/TKO"] * 8 + ["Submission"] * 7 + ["Decision - Unanimous"] * 5,
    },
    "Welterweight": {
        "fighters": [
            "Kamaru Usman",
            "Leon Edwards",
            "Belal Muhammad",
            "Shavkat Rakhmonov",
            "Ian Machado Garry",
            "Jorge Masvidal",
            "Nate Diaz",
            "Gilbert Burns",
            "Colby Covington",
            "Stephen Thompson",
        ],
        "methods": ["KO/TKO"] * 8 + ["Submission"] * 5 + ["Decision - Unanimous"] * 7,
    },
    "Middleweight": {
        "fighters": [
            "Israel Adesanya",
            "Alex Pereira",
            "Dricus Du Plessis",
            "Robert Whittaker",
            "Sean Strickland",
            "Khamzat Chimaev",
            "Yoel Romero",
            "Michael Bisping",
            "Georges St-Pierre",
            "Paulo Costa",
        ],
        "methods": ["KO/TKO"] * 9 + ["Submission"] * 4 + ["Decision - Unanimous"] * 7,
    },
    "Heavyweight": {
        "fighters": [
            "Tom Aspinall",
            "Ciryl Gane",
            "Jon Jones",
            "Sergei Pavlovich",
            "Alexander Volkov",
            "Curtis Blaydes",
            "Jailton Almeida",
            "Derrick Lewis",
            "Stipe Miocic",
            "Tai Tuivasa",
        ],
        "methods": ["KO/TKO"] * 12 + ["Submission"] * 4 + ["Decision - Unanimous"] * 4,
    },
    "Women's Bantamweight": {
        "fighters": [
            "Kayla Harrison",
            "Julianna Pena",
            "Raquel Pennington",
            "Holly Holm",
            "Ketlen Vieira",
            "Mayra Bueno Silva",
            "Irene Aldana",
            "Miesha Tate",
            "Amanda Nunes",
            "Ronda Rousey",
        ],
        "methods": ["KO/TKO"] * 7 + ["Submission"] * 5 + ["Decision - Unanimous"] * 8,
    },
}

FIGHTER_META = {
    "Islam Makhachev": ("", "Russia", "Southpaw", 178, 179, "1991-10-27"),
    "Charles Oliveira": ("Do Bronx", "Brazil", "Orthodox", 178, 188, "1989-10-17"),
    "Justin Gaethje": ("The Highlight", "United States", "Orthodox", 180, 178, "1988-11-14"),
    "Max Holloway": ("Blessed", "United States", "Orthodox", 180, 175, "1991-12-04"),
    "Arman Tsarukyan": ("Ahalkalakets", "Armenia", "Orthodox", 170, 183, "1996-10-11"),
    "Dustin Poirier": ("The Diamond", "United States", "Southpaw", 175, 183, "1989-01-19"),
    "Michael Chandler": ("Iron", "United States", "Orthodox", 173, 180, "1986-04-24"),
    "Conor McGregor": ("The Notorious", "Ireland", "Southpaw", 175, 188, "1988-07-14"),
    "Khabib Nurmagomedov": ("The Eagle", "Russia", "Orthodox", 178, 178, "1988-09-20"),
    "Beneil Dariush": ("Benny", "United States", "Southpaw", 178, 183, "1989-05-06"),
    "Kamaru Usman": ("The Nigerian Nightmare", "Nigeria", "Switch", 183, 193, "1987-05-11"),
    "Leon Edwards": ("Rocky", "United Kingdom", "Southpaw", 183, 188, "1991-08-25"),
    "Belal Muhammad": ("Remember the Name", "United States", "Orthodox", 180, 183, "1988-07-09"),
    "Shavkat Rakhmonov": ("Nomad", "Kazakhstan", "Orthodox", 185, 196, "1994-10-23"),
    "Ian Machado Garry": ("The Future", "Ireland", "Orthodox", 191, 188, "1997-11-17"),
    "Jorge Masvidal": ("Gamebred", "United States", "Orthodox", 180, 188, "1984-11-12"),
    "Nate Diaz": ("", "United States", "Southpaw", 183, 193, "1985-04-16"),
    "Gilbert Burns": ("Durinho", "Brazil", "Orthodox", 178, 180, "1986-07-20"),
    "Colby Covington": ("Chaos", "United States", "Orthodox", 180, 183, "1988-02-22"),
    "Stephen Thompson": ("Wonderboy", "United States", "Switch", 183, 191, "1983-02-11"),
    "Israel Adesanya": ("The Last Stylebender", "New Zealand", "Switch", 193, 203, "1989-07-22"),
    "Alex Pereira": ("Poatan", "Brazil", "Orthodox", 193, 201, "1987-07-07"),
    "Dricus Du Plessis": ("Stillknocks", "South Africa", "Switch", 185, 193, "1994-01-14"),
    "Robert Whittaker": ("The Reaper", "Australia", "Orthodox", 183, 186, "1990-12-20"),
    "Sean Strickland": ("Tarzan", "United States", "Orthodox", 185, 193, "1991-02-27"),
    "Khamzat Chimaev": ("Borz", "United Arab Emirates", "Orthodox", 188, 191, "1994-05-01"),
    "Yoel Romero": ("Soldier of God", "Cuba", "Southpaw", 183, 185, "1977-04-30"),
    "Michael Bisping": ("The Count", "United Kingdom", "Orthodox", 185, 191, "1979-02-28"),
    "Georges St-Pierre": ("Rush", "Canada", "Orthodox", 178, 193, "1981-05-19"),
    "Paulo Costa": ("Borrachinha", "Brazil", "Orthodox", 185, 183, "1991-04-21"),
    "Tom Aspinall": ("", "United Kingdom", "Orthodox", 196, 198, "1993-04-11"),
    "Ciryl Gane": ("Bon Gamin", "France", "Switch", 196, 206, "1990-04-12"),
    "Jon Jones": ("Bones", "United States", "Orthodox", 193, 215, "1987-07-19"),
    "Sergei Pavlovich": ("", "Russia", "Orthodox", 191, 213, "1992-05-13"),
    "Alexander Volkov": ("Drago", "Russia", "Orthodox", 201, 203, "1988-10-24"),
    "Curtis Blaydes": ("Razor", "United States", "Orthodox", 193, 203, "1991-02-18"),
    "Jailton Almeida": ("Malhadinho", "Brazil", "Orthodox", 191, 201, "1991-06-28"),
    "Derrick Lewis": ("The Black Beast", "United States", "Orthodox", 191, 201, "1985-02-07"),
    "Stipe Miocic": ("", "United States", "Orthodox", 193, 203, "1982-08-19"),
    "Tai Tuivasa": ("Bam Bam", "Australia", "Southpaw", 188, 191, "1993-03-16"),
    "Kayla Harrison": ("", "United States", "Southpaw", 173, 168, "1990-07-02"),
    "Julianna Pena": ("The Venezuelan Vixen", "United States", "Orthodox", 168, 175, "1989-08-19"),
    "Raquel Pennington": ("Rocky", "United States", "Orthodox", 170, 170, "1988-09-05"),
    "Holly Holm": ("The Preacher's Daughter", "United States", "Southpaw", 173, 175, "1981-10-17"),
    "Ketlen Vieira": ("Fenomeno", "Brazil", "Orthodox", 173, 173, "1991-08-26"),
    "Mayra Bueno Silva": ("Sheetara", "Brazil", "Orthodox", 168, 168, "1991-08-22"),
    "Irene Aldana": ("", "Mexico", "Orthodox", 175, 174, "1988-03-26"),
    "Miesha Tate": ("Cupcake", "United States", "Orthodox", 168, 168, "1986-08-18"),
    "Amanda Nunes": ("The Lioness", "Brazil", "Orthodox", 173, 175, "1988-05-30"),
    "Ronda Rousey": ("Rowdy", "United States", "Orthodox", 170, 168, "1987-02-01"),
}


def method_round_time(method: str, index: int, scheduled_rounds: int) -> tuple[int, str]:
    if method.startswith("Decision"):
        return scheduled_rounds, "5:00"
    finish_round = (index % scheduled_rounds) + 1
    minutes = (index * 37) % 5
    seconds = 12 + ((index * 19) % 48)
    return finish_round, f"{minutes}:{seconds:02d}"


def build_fights() -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    event_date = date(2015, 1, 10)
    counter = 1

    for division, config in DIVISIONS.items():
        fighters = config["fighters"]
        methods = config["methods"]
        for index, method in enumerate(methods):
            red = fighters[index % len(fighters)]
            blue = fighters[(index * 3 + 1) % len(fighters)]
            if red == blue:
                blue = fighters[(index + 2) % len(fighters)]
            winner = red if index % 2 == 0 else blue
            is_title = index in {0, 9, 19}
            scheduled_rounds = 5 if is_title else 3
            finish_round, finish_time = method_round_time(method, index, scheduled_rounds)
            location, city, state_region, country = LOCATIONS[index % len(LOCATIONS)]
            red_sig = 18 + ((index * 11 + len(red)) % 95)
            blue_sig = 15 + ((index * 13 + len(blue)) % 90)
            if method.startswith("Decision"):
                red_sig += 35
                blue_sig += 31
            red_attempts = red_sig + 24 + ((index * 7) % 75)
            blue_attempts = blue_sig + 20 + ((index * 9) % 72)
            red_td = (index + len(red)) % 5
            blue_td = (index * 2 + len(blue)) % 5
            red_td_att = red_td + (index % 4)
            blue_td_att = blue_td + ((index + 1) % 4)

            rows.append(
                {
                    "event_name": f"UFC Deep Stats Demo {counter:03d}",
                    "event_date": (event_date + timedelta(days=counter * 21)).isoformat(),
                    "location": location,
                    "city": city,
                    "state_region": state_region,
                    "country": country,
                    "weight_class": division,
                    "is_title_fight": str(is_title).lower(),
                    "red_fighter": red,
                    "blue_fighter": blue,
                    "winner": winner,
                    "method": method,
                    "finish_round": finish_round,
                    "finish_time": finish_time,
                    "scheduled_rounds": scheduled_rounds,
                    "red_sig_strikes_landed": red_sig,
                    "red_sig_strikes_attempted": red_attempts,
                    "blue_sig_strikes_landed": blue_sig,
                    "blue_sig_strikes_attempted": blue_attempts,
                    "red_takedowns_landed": red_td,
                    "red_takedowns_attempted": red_td_att,
                    "blue_takedowns_landed": blue_td,
                    "blue_takedowns_attempted": blue_td_att,
                    "red_control_seconds": 20 + ((index * 47) % 420),
                    "blue_control_seconds": 15 + ((index * 31) % 390),
                }
            )
            counter += 1

    return rows


def build_fighters() -> list[dict[str, object]]:
    names = sorted({name for config in DIVISIONS.values() for name in config["fighters"]})
    rows = []
    for name in names:
        nickname, country, stance, height_cm, reach_cm, birth_date = FIGHTER_META[name]
        rows.append(
            {
                "fighter_name": name,
                "nickname": nickname,
                "country": country,
                "stance": stance,
                "height_cm": height_cm,
                "reach_cm": reach_cm,
                "birth_date": birth_date,
            }
        )
    return rows


def write_csv(path: Path, columns: list[str], rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    fights = build_fights()
    fighters = build_fighters()
    write_csv(SAMPLE_DIR / "sample_fights.csv", FIGHT_COLUMNS, fights)
    write_csv(SAMPLE_DIR / "sample_fighters.csv", FIGHTER_COLUMNS, fighters)
    print(f"Wrote {len(fights)} sample fights across {len(DIVISIONS)} divisions.")
    print(f"Wrote {len(fighters)} sample fighters.")


if __name__ == "__main__":
    main()
