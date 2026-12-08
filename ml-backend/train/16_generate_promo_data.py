"""
Generate varied synthetic promotional / automated-but-legitimate emails
(class 2). Receipts are left out on purpose: fake receipts are a common
phishing style, so text alone can't be trusted there.
"""
import random
import pandas as pd
from pathlib import Path

random.seed(42)
OUT = Path(__file__).resolve().parent.parent / "data" / "promo_synthetic.csv"

def pick(*options):
    return random.choice(options)

BRANDS = ["Zoomkart", "FreshBasket", "UrbanSole", "Brightly", "NovaPhones", "TripNest",
          "Cafe Lumen", "PixelPlay", "GreenLeaf Organics", "SwiftBooks", "Handloom House",
          "FitSphere", "Stayora", "DesiDeals"]
PRODUCTS = ["running shoes", "smartphones", "kitchen appliances", "winter jackets", "headphones",
            "organic groceries", "online courses", "laptop bags", "home decor", "fitness trackers"]
COMPANIES = ["TechNova Solutions", "Infraleaf Systems", "Datawave Analytics", "CloudNest",
             "Brightpath Consulting", "Orbit Softworks", "Meridian Labs", "PayStream"]
ROLES = ["software engineer", "data analyst", "support associate", "QA trainee",
         "business analyst", "web developer", "graduate engineer trainee"]
EVENTS = ["Cloud Computing Workshop", "Hack the Campus", "Career Fair 2026", "AI in Practice Webinar",
          "Resume Building Session", "Startup Pitch Night"]
CITIES = ["Kolkata", "Delhi", "Mumbai", "Bengaluru", "Chennai", "Hyderabad"]
NAMES = ["Abhi", "Riya", "Sam", "Priya", "Rahul", "Ananya", "Dev", "Meera"]
FEATURES = ["dark mode", "offline downloads", "shared playlists", "smart reminders", "group chats"]

def slots():
    return dict(
        brand=pick(*BRANDS), product=pick(*PRODUCTS), pct=pick(10, 15, 20, 25, 30, 40, 50, 60),
        code=pick("SAVE", "WEEKEND", "FESTIVE", "WELCOME", "FLASH") + str(pick(10, 15, 20, 25)),
        day=pick("Friday", "Sunday", "Monday", "this weekend", "tomorrow", "midnight tonight"),
        date=f"{pick(3, 8, 12, 14, 18, 22, 27)} {pick('December', 'January', 'February', 'March')}",
        company=pick(*COMPANIES), role=pick(*ROLES), event=pick(*EVENTS), city=pick(*CITIES),
        name=pick(*NAMES), other=pick(*NAMES), feature=pick(*FEATURES), n=pick(3, 5, 7, 10),
    )

CATEGORIES = {
    "retail": dict(
        subjects=["{pct}% off {product} at {brand}", "Flash sale: {product} from {brand}",
                  "Your {brand} offer ends {day}", "New arrivals: {product}", "Weekend deals on {product}"],
        details=["Get {pct}% off on {product}. Use code {code} at checkout.",
                 "Free delivery on orders above 999. Offer valid till {day}.",
                 "New arrivals just landed. Members save an extra {pct}%.",
                 "Our biggest sale of the season is live. Limited stock available.",
                 "Earn double reward points on every order this week."],
        ctas=["Click here to shop now.", "Shop now and save.", "Tap to view the offer.",
              "Visit our store to grab the deal.", "Click to browse the full collection."]),
    "newsletter": dict(
        subjects=["Your weekly digest from {brand}", "Top {n} stories this week", "{brand} newsletter",
                  "This week in tech and design", "Reading list: {n} articles you may like"],
        details=["Here are this week's top stories, picked by our editors.",
                 "We rounded up {n} articles on productivity, design and technology.",
                 "Our community shared new tips, tutorials and case studies this week.",
                 "Plus an interview with a founder and a short guide for beginners."],
        ctas=["Click here to read more.", "Read the full stories on our website.",
              "Click to view in your browser.", "Continue reading on the blog."]),
    "placement": dict(
        subjects=["Placement drive: {company} on {date}", "{company} is hiring: {role}",
                  "Internship opportunity at {company}", "Register now: {event}",
                  "Campus recruitment update from the Placement Cell"],
        details=["{company} will visit campus on {date} for {role} positions.",
                 "Eligible students can register before {day}. Carry your resume and ID card.",
                 "Shortlisted candidates will be informed by email. Venue details will follow.",
                 "Join the {event} on {date}. Seats are limited and registration is required.",
                 "Last date to apply is {day}. Eligibility details are in the attached notice."],
        ctas=["Click here to register.", "Register using the link below.", "Apply through the portal.",
              "Reply to this email with your resume.", "Click to view the full notice."]),
    "notification": dict(
        subjects=["{other} commented on your post", "New feature: {feature}", "Your {brand} weekly summary",
                  "{other} sent you a connection request", "What's new on {brand}"],
        details=["{other} replied to your comment and {n} others liked your update.",
                 "We just launched {feature}. Update the app to try it out.",
                 "You have {n} new notifications waiting for you.",
                 "Here is a summary of your activity from the last seven days."],
        ctas=["Click to view the conversation.", "Open the app to see more.",
              "Click here to review your settings.", "See what's new in the app."]),
    "travel_food": dict(
        subjects=["Flight deals from {city}", "{pct}% cashback on your next order",
                  "Weekend getaway offers by {brand}", "Hungry? {brand} has an offer for you"],
        details=["Fares from {city} start at an unbeatable price. Book before {day}.",
                 "Order from your favourite restaurants and get {pct}% cashback.",
                 "Hotels from 1999 per night in {city}. Free cancellation on selected stays.",
                 "Use code {code} on your next booking."],
        ctas=["Click here to book now.", "Order now.", "Tap to explore the deals.",
              "Click to see offers near you."]),
}

FOOTERS = ["To unsubscribe, click here.", "Manage your preferences or unsubscribe at any time.",
           "You are receiving this email because you subscribed to {brand}.",
           "View this email in your browser.", "", ""]
OPENERS = ["Hi {name},", "Hello {name},", "Dear customer,", "Dear student,", "Greetings!", ""]

rows = []
for cat, spec in CATEGORIES.items():
    for _ in range(300):
        s = slots()
        subject = random.choice(spec["subjects"]).format(**s)
        details = " ".join(random.sample(spec["details"], k=random.choice([1, 2, 3])))
        body = f"{random.choice(OPENERS)} {details} {random.choice(spec['ctas'])} {random.choice(FOOTERS)}"
        text = f"{subject} {body}".format(**s)
        rows.append({"text": " ".join(text.split()), "label": 2, "category": cat})

df = pd.DataFrame(rows).drop_duplicates(subset="text")
df.to_csv(OUT, index=False)

print("Rows:", len(df), "| unique ratio:", round(len(df) / len(rows), 2))
print(df["category"].value_counts())
print("Share containing 'click':", round(df["text"].str.lower().str.contains("click").mean(), 2))
for t in df.sample(5, random_state=3)["text"]:
    print("\n*", t[:300])
print("\nSaved data/promo_synthetic.csv")