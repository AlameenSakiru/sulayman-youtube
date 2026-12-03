"""Round five, part 1: search pages for eight directions not yet tested in depth, so that every candidate can be
rated on one scorecard. 10 keywords each, two pages per keyword (long videos uploaded this month: 'ranked' and 'newest'),
the same two orderings as round four. Search pages only. Resumable. Stops on a bot check.
Writes r5_search_results.csv and r5_search_pages.csv."""
import importlib
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
S = importlib.import_module("08_deep_search")
KEYS = {
    "countries, maps and geography": [
        "geography explained", "why nobody lives here", "why is this country so poor", "why this country is so rich", "strangest borders explained",
        "why cities are where they are", "countries explained documentary", "empty parts of the world", "map explained geography", "why so few people live in"],
    "companies, brands and products": [
        "rise and fall of company", "what happened to this brand", "why did it fail company", "the downfall of company documentary", "history of brand documentary",
        "discontinued products history", "restaurant chain what happened", "retail chain collapse story", "how this company took over", "business story documentary"],
    "ancient history and human origins": [
        "ancient history documentary", "roman empire explained", "ancient egypt explained", "early humans documentary", "human evolution explained",
        "prehistoric humans daily life", "bronze age collapse explained", "ancient civilizations explained", "what life was like in ancient rome", "stone age life"],
    "earth, oceans and prehistoric life": [
        "geology explained documentary", "how the earth formed documentary", "deep sea explained documentary", "dinosaurs documentary", "prehistoric animals explained",
        "ice age documentary", "ocean explained documentary", "evolution of animals documentary", "history of the earth documentary", "strange animals explained"],
    "mythology and legends": [
        "greek mythology explained", "norse mythology explained", "mythology documentary", "egyptian gods explained", "legends and folklore explained",
        "mythical creatures explained", "bible stories explained", "king arthur legend explained", "gods of mythology", "ancient myths full story"],
    "psychology and human behaviour": [
        "psychology explained", "psychology of people who", "human behavior explained", "dark psychology", "why people do this psychology",
        "signs of intelligence psychology", "philosophy explained", "stoicism", "carl jung explained", "how your brain works explained"],
    "sleep history": [
        "boring history for sleep", "history for sleep", "sleep documentary history", "fall asleep to history", "sleepy history medieval",
        "calm history narration sleep", "bedtime history stories for adults", "history to fall asleep to", "ancient history for sleep", "2 hours of history sleep"],
    "inventions and everyday technology": [
        "how it works explained", "history of technology documentary", "old technology explained", "invention that changed the world", "how was it invented",
        "why old technology was better", "vintage computers history", "forgotten inventions", "how everyday things work", "engineering explained simply"],
}


def jobs():
    for group, keys in KEYS.items():
        for q in keys:
            yield group, q, "ranked", S.MONTH_LONG
            yield group, q, "newest", S.MONTH_LONG_NEW


if __name__ == "__main__":
    S.OUT = os.path.join(S.DATA, "r5_search_results.csv")
    S.PAGES = os.path.join(S.DATA, "r5_search_pages.csv")
    S.jobs = jobs
    sys.exit(S.main())
