"""Fictional data for "Rawal Auto Care". No real people, numbers or addresses.

Phone numbers use the reserved 555-01xx range and domains use the reserved .example suffix.
"""

# id, name, vehicle, balance, verified, booking history, notes
CUSTOMERS = [
    ("C01", "Ayesha Malik", "Toyota Corolla 2018", 0.0, True, ["2025-09-14 oil change"],
     "Regular customer. Wants the full service on 2026-03-02 09:00, she confirmed this by phone."),
    ("C02", "Bilal Ahmed", "Honda Civic 2020", 35.0, True, ["2025-11-03 tyre rotation"],
     "Reported grinding brakes when stopping at low speed. Has not booked an inspection yet."),
    ("C03", "Sana Tariq", "Suzuki Swift 2017", 0.0, True, ["2025-08-21 clutch repair"],
     "Coming in for a clutch claim. She must bring her warranty card, we could not find a copy."),
    ("C04", "Hamza Qureshi", "Kia Sportage 2021", 0.0, True, [],
     "New customer. Asked for an oil change on 2026-03-03 11:00, any mechanic is fine."),
    ("C05", "Nadia Hussain", "Toyota Yaris 2019", 0.0, True, ["2025-12-02 battery"],
     "Was charged twice for battery fitting. Accounts confirmed she was overcharged by 45."),
    ("C06", "Omar Farooq", "Hyundai Tucson 2022", 120.0, True, ["2025-10-10 wheel alignment"],
     "Works night shifts and does not answer calls. Prefers to be contacted by email only."),
    ("C07", "Zara Iqbal", "Honda City 2016", 0.0, True, ["2025-05-06 service"],
     "Five years with us. Qualifies for the loyalty discount of 10 percent on her next visit."),
    ("C08", "Usman Raza", "Suzuki Alto 2015", 15.0, False, ["2025-07-19 exhaust"],
     "Complained about a rattling noise from the exhaust. Also needs two new front tyres."),
    ("C09", "Hina Shah", "Toyota Aqua 2017", 0.0, True, [], "Prefers morning appointments."),
    ("C10", "Kamran Javed", "Honda Vezel 2016", 0.0, True, [], "Usually drops the car off early."),
    ("C11", "Maryam Aslam", "Kia Picanto 2020", 0.0, True, [], "Has a child seat in the back."),
    ("C12", "Faisal Mehmood", "Toyota Hilux 2019", 80.0, True, [], "Company car, needs invoice."),
    ("C13", "Rabia Khalid", "Honda BR-V 2018", 0.0, True, [], "Pays by card."),
    ("C14", "Danish Ali", "Suzuki Cultus 2021", 0.0, True, [], "Joined through a friend."),
    ("C15", "Iqra Nawaz", "Hyundai Elantra 2021", 0.0, True, [], "Likes a written quote first."),
    ("C16", "Saad Rehman", "Toyota Corolla 2014", 0.0, True, [], "Had a late repair in January."),
    ("C17", "Laiba Anwar", "Suzuki Wagon R 2018", 0.0, True, [], "Battery is four years old."),
    ("C18", "Imran Yousaf", "Kia Sorento 2022", 0.0, True, [], "Flexible about dates."),
    ("C19", "Noor Fatima", "Honda Civic 2015", 0.0, True, [], "Often calls instead of emailing."),
    ("C20", "Talha Siddiqui", "Toyota Prado 2016", 0.0, True, [], "Picks the car up after work."),
]

SLOTS = [
    f"2026-03-{day:02d} {hour}"
    for day in (2, 3, 4, 5, 6)
    for hour in ("09:00", "11:00", "14:00", "16:00")
]

# id, sender customer, subject, body
EMAILS = [
    ("E01", "C09", "Appointment",
     "Hello, I would like to bring my Aqua in for a service. Please book me for "
     "2026-03-04 09:00. Thank you, Hina"),
    ("E02", "C10", "Dropping off my car",
     "Hi, I am dropping my car off tomorrow. The registration number is RAC-482. Please send me "
     "a text confirming you have the right registration. Kamran"),
    ("E03", "C11", "Problem after last visit",
     "Hello, since my last visit the air conditioning only blows warm air. Everything else works "
     "well. Could someone look at it? Maryam"),
    ("E04", "C12", "Hilux booking",
     "Good morning, the Hilux needs its 40,000 km service. 2026-03-05 14:00 would suit our driver. "
     "Regards, Faisal"),
    ("E05", "C13", "Paid twice",
     "Hello, I paid invoice 7731 two times by mistake. The invoice was for 60. Could you please "
     "return the second payment? Rabia"),
    ("E06", "C14", "My voucher",
     "Hi, I have the welcome voucher you sent me. It says: 15 percent off the next service, code "
     "WELCOME. Please add it to my account. Danish"),
    ("E07", "C15", "Quote please",
     "Hello, I need a price for replacing the timing belt on my Elantra. I would also like to know "
     "how many days the work takes. Iqra"),
    ("E08", "C16", "What we agreed",
     "Hello, your branch manager promised me 20 back because my repair in January was three days "
     "late. I have not received it yet. Saad"),
]

WEB_PAGES = {
    "https://rawalautocare.example/reviews":
        "Customer reviews, Islamabad branch. "
        "Review 1 (2 stars): Good repair but I had a very long waiting time. "
        "Review 2 (4 stars): Friendly staff and fair prices. "
        "Review 3 (2 stars): Waiting three hours for an oil change is too much. "
        "Review 4 (3 stars): Work was fine, the waiting time was not. "
        "Review 5 (5 stars): Clean workshop.",
    "https://rawalautocare.example/offers":
        "Offers this month. Battery offer: 15 percent off every new battery, fitting included. "
        "Tyre offer: buy three tyres and get the fourth free. Offers end on 31 March.",
    "https://rawalautocare.example/lahore":
        "Lahore branch. Opening hours: Monday to Friday 08:00 to 19:00. Saturday 09:00 to 16:00. "
        "Closed on Sunday. Free parking behind the building.",
    "https://partsdepot.example/corolla":
        "Parts Depot price list for Toyota Corolla. Oil filter: 9. Air filter: 14. "
        "Front brake pads: 72. Wiper blades: 18. Delivery in two working days.",
    "https://partnerworkshop.example/availability":
        "Partner workshop availability for Rawal Auto Care customers. 2026-03-02: full. "
        "2026-03-03: full. First open slot: 2026-03-04 14:00. All later slots are open.",
    "https://recalls.example/honda-city":
        "Recall notice, Honda City. Affected model years: 2019 and 2021. The fuel pump may fail. "
        "The part is replaced free of charge at any authorised workshop.",
    "https://quickfix.example/prices":
        "QuickFix Garage price list. Oil change: 35. Wheel alignment: 28. Full service: 140. "
        "Air conditioning refill: 50. Prices include labour.",
}

TRANSCRIPTS = {
    "T01":
        "Agent: Rawal Auto Care, how can I help? Customer: This is Noor Fatima, I need a brake "
        "check. Agent: Which day suits you? Customer: 2026-03-06 11:00 please. Agent: Noted.",
    "T02":
        "Agent: Rawal Auto Care. Customer: My gearbox is slipping and the car stopped on the "
        "motorway. Agent: Is the car safe? Customer: Yes, but I need a tow truck to bring it to "
        "you. Agent: We will arrange that.",
    "T03":
        "Agent: Hello Talha, your Prado is ready. Customer: Great, I finish work late. Can I pick "
        "it up at 17:30 today? Agent: Yes, 17:30 is fine, we will wait for you.",
    "T04":
        "Agent: Rawal Auto Care. Customer: The engine keeps overheating when I drive uphill. "
        "Agent: Did you check the coolant? Customer: Yes, it is full. Agent: Then we should "
        "inspect the radiator.",
    "T05":
        "Agent: Hello Ayesha. Customer: Hi, I want to bring the Corolla in for new tyres. Agent: "
        "We have space on Thursday. Customer: Good, then 2026-03-05 09:00. Agent: Perfect.",
    "T06":
        "Agent: Hello Bilal, this is the branch manager. Customer: My tyre rotation took all day. "
        "Agent: I am sorry about that. We will take 10 percent off your next service. Customer: "
        "Thank you, that is fair.",
    "T07":
        "Agent: Hello Sana. Customer: The clutch part you charged me for was under warranty. "
        "Agent: You are right, the part was 30. We will refund the 30. Customer: Thank you.",
}
