"""Joins spellings of one team; made from the names alone."""
import json, pathlib
a = {"en": {}, "es": {"Atlético Madrid": "Club Atlético de Madrid", "CD Alavés": "Deportivo Alavés", "Espanyol Barcelona": "RCD Espanyol de Barcelona", "RC Celta": "RC Celta de Vigo",
     "Rayo Vallecano": "Rayo Vallecano de Madrid", "Real Betis": "Real Betis Balompié", "Real Madrid": "Real Madrid CF", "Real Sociedad": "Real Sociedad de Fútbol", "Real Valladolid": "Real Valladolid CF"},
     "de": {"1899 Hoffenheim": "TSG 1899 Hoffenheim", "Bayer Leverkusen": "Bayer 04 Leverkusen", "Bayern München": "FC Bayern München", "Bor. Mönchengladbach": "Borussia Mönchengladbach", "Werder Bremen": "SV Werder Bremen"},
     "it": {"Atalanta": "Atalanta BC", "Bologna FC": "Bologna FC 1909", "Hellas Verona": "Hellas Verona FC", "Inter": "FC Internazionale Milano", "Juventus": "Juventus FC", "Lazio Roma": "SS Lazio", "Sampdoria": "UC Sampdoria",
            "Sassuolo Calcio": "US Sassuolo Calcio", "Parma FC": "Parma Calcio 1913"}, "fr": {"AS Monaco": "AS Monaco FC", "Olympique Marseille": "Olympique de Marseille", "Paris Saint-Germain": "Paris Saint-Germain FC", "RC Lens": "Racing Club de Lens",
     "RC Strasbourg": "RC Strasbourg Alsace", "Stade Rennais": "Stade Rennais FC 1901", "ESTAC Troyes": "ES Troyes AC"}}
for t in ("Aston Villa", "Brighton & Hove Albion", "Crystal Palace", "Leicester City", "Manchester City", "Manchester United", "Newcastle United", "Norwich City", "Sheffield United", "Tottenham Hotspur",
          "West Bromwich Albion", "West Ham United", "Wolverhampton Wanderers"):
    a["en"][t] = t + " FC"
pathlib.Path("aliases.json").write_text(json.dumps(a, ensure_ascii=False, indent=1), encoding="utf-8")
