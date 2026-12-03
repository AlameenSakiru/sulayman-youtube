"""Round four, part 1: search pages for three directions chosen with the user
(physics and space explainers; everyday life in the past; Cold War and military machines).
25 keywords each, two pages per keyword: long videos uploaded this month in relevance order ('ranked'),
and the same with YouTube's upload-date sort requested ('newest'; a lower-view, less winner-tilted mix).
Search pages only. Resumable. Stops on a bot check. Writes r4_search_results.csv and r4_search_pages.csv."""
import importlib
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
S = importlib.import_module("08_deep_search")
KEYS = {
    "physics and space": [
        "physics explained", "quantum physics explained", "what happens when physics", "black hole explained", "speed of light explained",
        "theory of everything explained", "planck length", "what is time physics", "universe documentary", "space documentary",
        "cosmology explained", "particle physics explained", "relativity explained", "why physicists are rethinking", "neutron star explained",
        "dark matter explained", "string theory explained", "big bang explained", "solar system documentary", "james webb telescope discoveries",
        "astrophysics explained", "entropy explained", "what is inside a proton", "end of the universe explained", "quantum mechanics explained simply"],
    "everyday life in the past": [
        "life in 1926", "100 years ago america daily life", "what life was like in the 1950s", "how americans lived in the 1930s", "winter life 1900s",
        "christmas in the 1950s", "forgotten things 1960s", "1970s things that vanished", "old house features forgotten", "daily life victorian era",
        "what people ate great depression", "life before electricity", "1940s home life", "growing up in the 1960s", "things every 1970s home had",
        "1950s kitchen forgotten", "how people stayed warm 1800s", "everyday life 1920s", "what school was like 1950s", "1980s things we miss",
        "life in a 1900 farmhouse", "forgotten foods 1950s", "old stores that vanished", "life in the 1800s america", "how people lived 100 years ago"],
    "cold war and military machines": [
        "cold war documentary", "what soviet pilots thought of american jets", "soviet generals realized", "cold war aircraft history", "ww2 tanks documentary",
        "essex class carrier", "fletcher class destroyer", "what german soldiers thought of americans", "battleship documentary", "b-52 history",
        "sr-71 blackbird story", "soviet submarine cold war", "ww2 aircraft engineering", "korean war explained", "vietnam war explained",
        "entire history of war explained", "sherman tank history", "f-14 tomcat story", "us navy ww2 documentary", "what japanese pilots thought",
        "cold war spy plane", "soviet reaction american technology", "military history documentary", "ww2 engineering documentary", "aircraft carrier history"],
}


def jobs():
    for group, keys in KEYS.items():
        for q in keys:
            yield group, q, "ranked", S.MONTH_LONG
            yield group, q, "newest", S.MONTH_LONG_NEW


if __name__ == "__main__":
    S.OUT = os.path.join(S.DATA, "r4_search_results.csv")
    S.PAGES = os.path.join(S.DATA, "r4_search_pages.csv")
    S.jobs = jobs
    sys.exit(S.main())
