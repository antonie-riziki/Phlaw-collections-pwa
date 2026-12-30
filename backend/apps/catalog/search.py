"""Catalogue search: Kenyan and alternative terms, typo correction, ranked matching."""
import difflib
import re

from django.core.cache import cache
from django.db.models import Q

# term -> alternatives that count as a match for it
SYNONYMS = {
    "sufuria": ["sufuria", "cooking pot"], "pot": ["pot", "sufuria"], "jiko": ["cooking pot", "frying pan"],
    "kikombe": ["cup", "mug"], "vikombe": ["cup", "mug"], "sahani": ["plate"], "bakuli": ["bowl"],
    "kijiko": ["spoon"], "kisu": ["knife"], "viatu": ["shoes", "footwear"], "kiatu": ["shoes", "footwear"],
    "nguo": ["clothing"], "blanketi": ["blanket"], "shuka": ["bedsheet", "shuka"], "mto": ["pillow"],
    "pazia": ["curtain"], "zulia": ["carpet", "rug"], "ndoo": ["bucket"], "karai": ["basin"], "beseni": ["basin"],
    "fagio": ["broom"], "kalamu": ["pen", "pencil"], "kitabu": ["book"], "vitabu": ["book"], "mfuko": ["bag"],
    "kofia": ["cap", "hat"], "mshipi": ["belt"], "taulo": ["towel"], "tupperware": ["storage container", "food container"],
    "thermos": ["flask"], "duvet": ["duvet", "blanket"], "sneaker": ["sneaker"], "trainers": ["sneaker", "sports shoe"],
    "slippers": ["slipper"], "sandals": ["sandal"], "pants": ["trouser"], "trousers": ["trouser"],
    "tshirt": ["t-shirt"], "sweater": ["jumper", "sweater"], "diaper": ["nappy"], "handbag": ["handbag", "tote"],
    "crockery": ["plate", "bowl", "cup"], "utensils": ["utensil", "spoon", "spatula"], "bin": ["dustbin", "bin"],
    "storage": ["storage", "organiser", "organizer", "container"],
}
STOP = {"for", "the", "a", "an", "and", "of", "with", "my", "in"}
POPULAR = ["sufuria", "school shoes", "storage containers", "bedsheets", "sneakers", "flask", "mop", "dresses"]


def vocabulary():
    words = cache.get("search_vocab")
    if words is None:
        from .models import Product
        words = set(SYNONYMS)
        for text in Product.objects.filter(is_published=True).values_list("search_text", flat=True).iterator():
            words.update(re.findall(r"[a-z]{3,}", text))
        cache.set("search_vocab", words, 120)
    return words


def singular(word):
    if word.endswith("ies") and len(word) > 4:
        return word[:-3] + "y"
    if word.endswith(("ches", "shes", "sses", "xes")):
        return word[:-2]
    if word.endswith("s") and not word.endswith("ss") and len(word) > 3:
        return word[:-1]
    return word


def parse(query):
    """Return (list of alternative groups, corrected query or None)."""
    vocab = vocabulary()
    groups, shown, corrected = [], [], False
    for raw in re.findall(r"[a-z0-9]+", query.lower().replace("t-shirt", "tshirt"))[:8]:
        if raw in STOP:
            continue
        word = raw
        if word not in vocab and singular(word) not in vocab and not any(word in v for v in vocab):
            close = difflib.get_close_matches(word, vocab, n=1, cutoff=0.72)
            if close:
                word, corrected = close[0], True
        shown.append(word)
        alternatives = SYNONYMS.get(word) or SYNONYMS.get(singular(word)) or [singular(word)]
        groups.append(alternatives)
    return groups, " ".join(shown) if corrected else None


def _term_q(term):
    if len(term) <= 3:  # whole words only, so "pen" does not match "open"
        return Q(search_text__iregex=rf"(^|[^a-z]){re.escape(term)}(s|es)?([^a-z]|$)")
    return Q(search_text__icontains=term)


def apply(queryset, query):
    """Filter a product queryset. Returns (queryset, corrected, loose)."""
    groups, corrected = parse(query)
    if not groups:
        return queryset.none() if query.strip() else queryset, corrected, False
    clauses = []
    for alternatives in groups:
        q = Q()
        for term in alternatives:
            q |= _term_q(term)
        clauses.append(q)
    strict = queryset
    for clause in clauses:
        strict = strict.filter(clause)
    if strict.exists():
        return strict, corrected, False
    loose = Q()
    for clause in clauses:
        loose |= clause
    return queryset.filter(loose), corrected, True


def rank(products, query):
    groups, _ = parse(query)

    def score(p):
        name = (p.name + " " + p.alt_names).lower()
        cat = p.category.name.lower()
        total = 0
        for alternatives in groups:
            total += 6 if any(t in p.name.lower() for t in alternatives) else 0
            total += 3 if any(t in name for t in alternatives) else 0
            total += 2 if any(t in cat for t in alternatives) else 0
        return (-total, -p.sold_count, p.id)

    return sorted(products, key=score)
