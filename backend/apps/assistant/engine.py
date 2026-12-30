"""Shopping assistant. A rule-based simulation that only states facts read from the database.

To add Gemini: implement a class with the same `reply(request, message, context)` signature that
uses these functions as tools (so prices and stock still come from the database), keep the key in
the server's environment, and return it from `get_assistant`.
"""
import re

from apps.catalog import search
from apps.catalog.models import Category, Collection
from apps.catalog.serializers import cards, public_products
from apps.delivery.models import Zone
from apps.orders.models import Order
from apps.support.models import Knowledge

CHIPS = ["Kitchen essentials under KSh 5,000", "School shoes", "Delivery to Kisumu", "Return policy", "Track my order"]
AREAS = {
    "kitchen": "kitchen", "cooking": "kitchen", "bathroom": "bathroom", "bedroom": "bedroom",
    "living": "living-room", "sitting": "living-room", "lounge": "living-room", "laundry": "laundry-area",
    "nursery": "baby-kids-room", "baby": "baby-kids-room",
}
FILLER = re.compile(
    r"\b(i|we|im|am|need|want|looking|for|show|me|find|get|some|any|please|do|you|have|sell|the|a|an|is|are|there|"
    r"buy|shopping|recommend|suggest|essentials|items|things|stuff|new|house|home|budget|under|below|less|than|"
    r"about|around|ksh|kes|bob|my|with|of|to|can|what|which|price|cost|how|much|in|stock|available)\b")


def money(n):
    return f"KSh {n:,}"


def budget_in(text):
    m = (re.search(r"(?:ksh|kes|budget(?: is| of)?|under|below|less than|within|with)\.?\s*(?:ksh|kes)?\.?\s*([\d,]+)\s*(k\b)?", text)
         or re.search(r"([\d,]+)\s*(k\b)?\s*(?:bob|shillings|budget)", text))
    if not m or not m.group(1).replace(",", ""):
        return None
    return int(m.group(1).replace(",", "")) * (1000 if m.group(2) else 1)


def keywords(text):
    text = re.sub(r"(ksh|kes)?\s*[\d,]+\s*k?\b", " ", text)
    return " ".join(FILLER.sub(" ", re.sub(r"[^a-z0-9\- ]", " ", text)).split())


def answer(reply, products=(), links=(), chips=()):
    return {"reply": reply, "products": list(products), "links": [{"label": a, "to": b} for a, b in links],
            "chips": list(chips)}


def find(query, budget=None, limit=4):
    qs = public_products().filter(stock_total__gt=0)
    if budget:
        qs = qs.filter(price__lte=budget)
    qs, _, loose = search.apply(qs, query)
    return search.rank(list(qs[:80]), query)[:limit], loose


def basket(slug, budget):
    """Pick popular items, one per subcategory, without exceeding the budget at today's prices."""
    pool = cards(public_products().filter(collections__slug=slug, stock_total__gt=0).order_by("-sold_count"))
    cats = dict(public_products().filter(collections__slug=slug).values_list("id", "category_id"))
    chosen, used, total = [], set(), 0
    for card in pool:
        if cats[card["id"]] in used or total + card["price"] > budget or len(chosen) == 8:
            continue
        chosen.append(card)
        used.add(cats[card["id"]])
        total += card["price"]
    return chosen, total


def order_reply(request, reference):
    order = Order.objects.filter(reference=reference).first()
    mine = order and (reference in request.session.get("orders", [])
                      or (request.user.is_authenticated and order.user_id == request.user.id))
    if not mine:
        return answer("For your privacy I need the order number and the phone used at checkout. Use the tracking page.",
                      links=[("Track an order", f"/track?ref={reference}")])
    eta = f" Estimated delivery: {order.eta} from confirmation." if order.status not in ("delivered", "cancelled", "refunded") else ""
    return answer(f"Order {reference} is {order.get_status_display().lower()}.{eta}",
                  links=[("View the order", f"/orders/{reference}")])


def delivery_reply(text):
    zones = list(Zone.objects.filter(is_active=True))
    for zone in zones:
        for county in zone.counties:
            if re.search(rf"\b{re.escape(county.lower())}\b", text):
                free = f" Free over {money(zone.free_over)}." if zone.free_over else ""
                cod = "Cash on delivery is available." if zone.cod_allowed else "Payment is required before dispatch."
                return answer(f"Delivery to {county} costs {money(zone.fee)}, usually {zone.eta}.{free} {cod}",
                              links=[("Delivery information", "/help")])
    lines = "; ".join(f"{z.name}: {money(z.fee)}, {z.eta}" for z in zones)
    return answer(f"{lines}. Tell me your county for the exact charge.", links=[("Delivery information", "/help")])


class SimulatedAssistant:
    def reply(self, request, message, context):
        text = message.lower().strip()
        current = public_products().filter(slug=context.get("product", "")).first() if context.get("product") else None

        if m := re.search(r"phl-[a-z0-9]{8}", text):
            return order_reply(request, m.group(0).upper())
        if re.search(r"\b(track|where('?s| is) my|my order|order status)\b", text):
            refs = request.session.get("orders", [])
            if refs:
                return order_reply(request, refs[-1])
            return answer("Send me your order number (it starts with PHL-), or use the tracking page.",
                          links=[("Track an order", "/track")])
        if re.search(r"\b(deliver\w*|shipping|send to)\b", text):
            return delivery_reply(text)

        if current and re.search(r"\b(this|it|size|colou?r|stock|available|fit)\b", text):
            card = cards([current])[0]
            options = [v for v in current.variants.all() if v.is_active and v.available]
            sizes = ", ".join(dict.fromkeys(v.size for v in options if v.size))
            colours = ", ".join(dict.fromkeys(v.colour for v in options if v.colour))
            reply = f"{current.name} is {money(card['price'])}" + (" and in stock." if options else " and currently out of stock.")
            if sizes:
                reply += f" Sizes available: {sizes}."
            if colours:
                reply += f" Colours: {colours}."
            if current.size_chart:
                reply += " The size chart is on the product page."
            return answer(reply, [card], [("Open product", f"/product/{current.slug}")])

        for entry in Knowledge.objects.filter(is_active=True):
            if any(re.search(rf"\b{re.escape(k.strip().lower())}", text) for k in entry.keywords.split(",") if k.strip()):
                return answer(entry.answer, links=[("Help centre", "/help")])

        if re.match(r"^(hi|hello|hey|habari|jambo|niaje|good (morning|afternoon|evening))\b[\s!.,]*$", text):
            return answer("Hello! Tell me what you are shopping for, and your budget if you have one.", chips=CHIPS)
        if re.search(r"^(thanks|thank you|asante)", text):
            return answer("You are welcome. Anything else I can find for you?")

        if m := re.search(r"compare\s+(.+?)\s+(?:and|vs\.?|with|to)\s+(.+)", text):
            picks = [find(keywords(part), limit=1)[0] for part in m.groups()]
            if all(picks):
                two = cards([p[0] for p in picks])
                lines = [f"{c['name']}: {money(c['price'])}, rated {c['rating']:.1f} ({c['review_count']} reviews), "
                         f"{'out of stock' if c['status'] == 'out' else 'in stock'}" for c in two]
                return answer(". ".join(lines) + ".", two)

        budget = budget_in(text)
        area = next((slug for word, slug in AREAS.items() if re.search(rf"\b{word}\b", text)), None)
        if area and (budget or re.search(r"essentials|new (house|home)|set up|starter|moving", text)):
            items, total = basket(area, budget or 10000)
            room = Collection.objects.filter(slug=area).first()
            if items and room:
                intro = f"{len(items)} {room.name.lower()} picks totalling {money(total)}"
                intro += f", within your {money(budget)} budget" if budget else ""
                return answer(intro + ". Delivery is extra and depends on your county.", items,
                              [(f"Shop {room.name}", f"/rooms/{area}")])

        query = keywords(text)
        if query:
            found, loose = find(query, budget)
            if found and not loose:
                limit = f" under {money(budget)}" if budget else ""
                return answer(f"Here is what we have in stock for “{query}”{limit}.", cards(found),
                              [("See all results", f"/shop?q={query.replace(' ', '+')}")])
            category = Category.objects.filter(name__icontains=query).first()
            if category:
                return answer(f"Browse {category.name}.", links=[(category.name, f"/shop?category={category.slug}")])
            if found:
                return answer("I could not find an exact match. These are the closest items in stock.", cards(found))
        return answer("I did not catch that. I can find products, build a basket to a budget, explain delivery and "
                      "returns, or check an order.", chips=CHIPS)


def get_assistant():
    return SimulatedAssistant()
