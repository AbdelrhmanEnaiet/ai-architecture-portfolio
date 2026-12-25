"""Local fixture replay. All ages are measured at the same simulated instant.
Rules and templates stand in for the language model. Nothing here calls an external service."""
import sqlite3
import re

BOOKS = {
    "Red Rising": ("ريد رايزنج", {"politics", "rebellion"}, "A rebel enters the ruling elite.", "ثائر بيتسلل للطبقة الحاكمة."),
    "Dune": ("كثيب", {"politics", "desert"}, "Rival houses compete for control of a desert planet.", "عائلات بتتنافس على حكم كوكب صحراوي."),
    "The Hunger Games": ("مباريات الجوع", {"rebellion", "survival"}, "A girl forced into a televised fight becomes a symbol of revolt.", "بنت بتدخل مسابقة قتال على التليفزيون وبتبقى رمز للتمرد."),
    "The Hobbit": ("الهوبيت", {"adventure"}, "A reluctant traveler joins a quest for treasure.", "مسافر متردد بينضم لرحلة بحث عن كنز.")
}
THEMES = {"politics":"الصراع السياسي", "rebellion":"التمرد"}
STORES = {"Nasr City":"مدينة نصر", "Giza":"الجيزة", "Dokki":"الدقي", "Maadi":"المعادي"}
LIMITS = {1:5, 2:1440}

# Words the rules understand. Anything else in a question may be a title we do not carry.
KNOWN = set("""what about is it its there in at the an any do does you have can could get something anything some like
similar to recommend recommendation book books copy copies stock available availability pickup pick up where and or for
of my me we please under below less than cheaper most no more max maximum egp pounds pound make actually instead how much price
cost now today still want would find show near ok okay hi hello thanks thank tell but then also what's i'd i'm that's
this that them one ones are be if go visit store shop branch buy looking
طب طيب في فيه موجود موجودة متاح متوفر فين عايز عاوز عايزة عاوزة حاجة كتاب كتب زي شبه رشح رشحلي لي من أقل تحت جنيه خليها
خليه بكام كام سعر سعره نسخة نسخ لو سمحت ممكن عندكم عندك دلوقتي النهارده بس أكتر مش لحد بحد أقصى يا على ده دي هو هي
إيه ايه وفي فرع أهلا شكرا""".split())
STOCK_WORDS = ("stock","available","pickup","pick up","موجود","متاح","متوفر","where","فين","price","how much","بكام","سعر")
DISCOVER = r"similar|recommend|(?:something|anything|books?) like|زي |شبه|رشح"
LESS = r"(?:under|below|less than|cheaper than|أقل من|تحت)\s*(\d+)"
AT_MOST = r"(?:at most|up to|no more than|max(?:imum)?|بحد أقصى|لحد|مش أكتر من)\s*(\d+)"
AMOUNT = r"(?:make it|خليها|خليه)\s*(\d+)|(\d+)\s*(?:egp|pounds?|جنيه)"

def setup():
    db = sqlite3.connect(":memory:")
    db.executescript("""
    CREATE TABLE inventory(title, branch, tier, copies, age_minutes, price);
    INSERT INTO inventory VALUES
    ('Red Rising','Nasr City',1,2,4,350), ('Red Rising','Giza',1,3,7,340),
    ('Red Rising','Dokki',2,1,800,360), ('Red Rising','Maadi',3,NULL,NULL,NULL),
    ('Dune','Nasr City',1,0,1,450), ('Dune','Giza',2,2,1500,430),
    ('The Hunger Games','Nasr City',1,2,3,280), ('The Hunger Games','Giza',1,4,7,270);
    CREATE TABLE requests(reference, owner, status);
    INSERT INTO requests VALUES ('R17','demo','PENDING');
    CREATE TABLE context(session PRIMARY KEY, title, anchor, branch, op, amount);
    """)
    return db

def stock(tier, copies, age):
    if tier == 3:
        return "CALL"
    if tier not in (1,2) or age is None or age < 0 or copies is None or copies < 0:
        return "UNKNOWN"
    if age > LIMITS[tier]:
        return "STALE"
    if tier == 2:
        return "DAILY"
    return "REPORTED" if copies else "ZERO"

def within(price, op, amount):
    """An unknown price never satisfies a limit."""
    return price is not None and (price < amount if op == "under" else price <= amount)

def parse_limit(q, previous):
    for op, pattern in (("under",LESS),("at most",AT_MOST)):
        m = re.search(pattern, q)
        if m:
            return op, int(m[1])
    m = re.search(AMOUNT, q)
    return (previous or "at most", int(m[1] or m[2])) if m else None

def respond(db, query, session="demo", outage=False):
    q = query.casefold()
    arabic = bool(re.search('[ء-ي]', q))
    def say(en, ar):
        return ar if arabic else en
    def place(branch):
        return say(branch, STORES[branch])
    def ago(minutes):
        n = int(minutes)
        if n >= 120:
            return say(f"{n//60} hours", f"{n//60} ساعة")
        return say(f"{n} min", "دقيقة" if n==1 else f"{n} دقايق" if 3<=n<=10 else f"{n} دقيقة")
    panel = []
    def reply(state, intro, cards=(), intent="clarify"):
        text = "\n".join([intro]+[f"{c['title']} — {c['blurb']} {c['line']}" for c in cards]).strip()
        return {"state":state,"intro":intro,"cards":list(cards),"text":text,"intent":intent,"panel":panel}

    ref = re.search(r'\br\d+\b', q)
    if ref:
        code = ref[0].upper()
        row = db.execute("SELECT status FROM requests WHERE reference=? AND owner=?",(code,session)).fetchone()
        panel.append(["Access","Looked up by reference and signed-in reader together"])
        if not row:
            return reply("UNKNOWN",say(f"I can't find a request {code} on your account.",f"مش لاقي طلب {code} في حسابك."),intent="own request")
        messages = {
            "PENDING":say(f"{code} is still waiting for the store to confirm. Hold off on the trip until it does.",
                          f"طلب {code} لسه مستني تأكيد المكتبة. استنى قبل ما تنزل."),
            "CONFIRMED":say(f"The store confirmed {code}. Your copy is on hold.",f"المكتبة أكدت طلب {code}، والنسخة محجوزة ليك."),
            "REJECTED":say(f"The store couldn't hold a copy for {code}. Nothing is reserved.",f"المكتبة مقدرتش تحجز نسخة لطلب {code}. مفيش حجز.")}
        known = row[0] in messages
        return reply(row[0] if known else "UNKNOWN",messages[row[0]] if known else say("I can't read that request's status.","مش قادر أقرا حالة الطلب."),intent="own request")

    ctx = db.execute("SELECT title,anchor,branch,op,amount FROM context WHERE session=?",(session,)).fetchone() or (None,)*5
    titles = [k for k,v in BOOKS.items() if k.casefold() in q or v[0] in q]
    branches = [k for k,v in STORES.items() if k.casefold() in q or v in q]
    if any(w in q for w in ("reserve","احجز","book it")):
        name = titles[0] if len(titles)==1 else ctx[0]
        panel.append(["Writes","None. The assistant cannot create a hold"])
        return reply("HANDOFF",say(f"I can't book from this chat. Open {name or 'the book'} in the app and approve the request there. Nothing is reserved until the store confirms.",
            f"مقدرش أحجز من الشات. افتح {name or 'الكتاب'} في التطبيق ووافق على الطلب من هناك. مفيش حجز غير لما المكتبة تأكد."),intent="app handoff")

    limit = parse_limit(q, ctx[3])
    discover = bool(re.search(DISCOVER, q))
    wants_stock = any(w in q for w in STOCK_WORDS)
    rest = q
    for name in [t.casefold() for t in BOOKS]+[v[0] for v in BOOKS.values()]+[b.casefold() for b in STORES]+list(STORES.values()):
        rest = rest.replace(name," ")
    unknown = [w for w in re.findall(r"[^\W\d_]+(?:['’][a-z]+)?",rest) if len(w)>1 and w.replace("’","'") not in KNOWN]
    if not titles and unknown:
        words = " ".join(m for m in re.findall(r"[^\W\d_]+",query) if m.casefold() in unknown)
        panel.append(["Rule","An unrecognized title is never replaced with an earlier one"])
        return reply("NOTFOUND",say(f"I don't have “{words}” in this catalogue, so I can't check it. Do you have another title in mind?",
            f"مش لاقي «{words}» في الكتالوج، فمش هقدر أتأكد منه. في كتاب تاني في بالك؟"))
    follow_up = not titles and ctx[0] and (branches or limit or wants_stock or discover)
    if len(titles)!=1 and not follow_up:
        return reply("CLARIFY",say("Tell me a book you're after or one you enjoyed. I know Red Rising, Dune, The Hunger Games and The Hobbit.",
            "قولي على كتاب بتدور عليه أو كتاب عجبك. عندي ريد رايزنج وكثيب ومباريات الجوع والهوبيت."))
    if len(branches)>1:
        return reply("BRANCH",say("Which branch should I check first?","أبدأ بأنهي فرع؟"))
    if follow_up:
        # A new limit reruns the last search. A new branch asks about the current book.
        anchor = ctx[0] if discover else ctx[1] if limit else None
        title, branch, limit = ctx[0], branches[0] if branches else ctx[2], limit or (ctx[3:5] if ctx[3] else None)
    else:
        title, branch = titles[0], branches[0] if branches else None
        anchor = title if discover else None
    panel.append(["Reader asked for",f"Books similar to {anchor}" if anchor else title])
    if branch: panel.append(["Branch",branch])
    if limit: panel.append(["Price limit",f"{limit[0]} {limit[1]} EGP"])

    def offer(name):
        tier,n,age,price = db.execute("SELECT tier,copies,age_minutes,price FROM inventory WHERE title=? AND branch=?",
                                      (name,branch)).fetchone() or (None,)*4
        state = "OUTAGE" if outage else stock(tier,n,age)
        if state not in ("REPORTED","ZERO","DAILY"): price = None  # An expired row cannot support a price either.
        cost = say(f" at {price} EGP",f" بسعر {price} جنيه") if price is not None else ""
        copies = say(f"{n} {'copy' if n==1 else 'copies'}","نسخة واحدة" if n==1 else "نسختين" if n==2 else f"{n} نسخ")
        b = place(branch)
        line = {
            "REPORTED":lambda:say(f"{b} reported {copies}{cost}, {ago(age)} ago. That isn't a hold, so one could still sell.",
                                  f"فرع {b} بلّغ عن {copies}{cost} من {ago(age)}. ده مش حجز، فممكن تتباع."),
            "ZERO":lambda:say(f"{b} reported no copies left, {ago(age)} ago.",f"فرع {b} بلّغ إن النسخ خلصت من {ago(age)}."),
            "DAILY":lambda:say(f"{b}'s daily file listed {copies}{cost}, {ago(age)} ago. Call to check before you go.",
                               f"الملف اليومي لفرع {b} فيه {copies}{cost}، من {ago(age)}. اتصل وأكد قبل ما تنزل."),
            "STALE":lambda:say(f"{b}'s last update was {ago(age)} ago, which is too old to trust. I won't quote a count. Call before you go.",
                               f"آخر تحديث من فرع {b} كان من {ago(age)}، وده قديم. مش هقولك عدد مش متأكد منه. اتصل قبل ما تنزل."),
            "CALL":lambda:say(f"{b} only confirms stock by phone. Call before you go.",f"فرع {b} بيأكد بالتليفون بس. اتصل قبل ما تنزل."),
            "UNKNOWN":lambda:say(f"I have no stock record for it in {b}.",f"معنديش بيانات عنه في فرع {b}."),
            "OUTAGE":lambda:say("I can't reach the store data right now, so I won't guess about copies or price. Call before you go.",
                                "مش قادر أوصل لبيانات المكتبات دلوقتي، فمش هخمن العدد ولا السعر. اتصل قبل ما تنزل."),
        }[state]()
        limits = {1:"valid for 5 min",2:"valid for 24 h"}
        source = "store data unreachable" if outage else "phone only" if tier==3 else "no record" if age is None else f"report {ago(age) if not arabic else str(int(age))+' min'} old, {limits.get(tier,'')}"
        panel.append([name,f"{source} → {state}"])
        return {"title":name,"blurb":say(*BOOKS[name][2:]),"state":state,"price":price,"line":line}
    def remember(name):
        db.execute("INSERT OR REPLACE INTO context VALUES (?,?,?,?,?,?)",(session,name,anchor,branch,*(limit or (None,None))))

    if anchor:
        # Shared tags stand in for a retrieval index. Require overlap, break ties by title.
        ranked = sorted((-len(v[1]&BOOKS[anchor][1]),k) for k,v in BOOKS.items() if k!=anchor and v[1]&BOOKS[anchor][1])
        if not ranked:
            return reply("ABSTAIN",say(f"Nothing in this catalogue is close enough to {anchor}, so I won't force a match.",
                                       f"مفيش في الكتالوج حاجة قريبة كفاية من {anchor}، فمش هرشح حاجة وخلاص."),intent="discover")
        panel.append(["Matches",", ".join(f"{k} ({', '.join(sorted(BOOKS[k][1]&BOOKS[anchor][1]))})" for _,k in ranked)])
        def why(k):
            shared = sorted(BOOKS[k][1]&BOOKS[anchor][1])
            return say(f"Shares {' and '.join(shared)} with {anchor}.",f"بيشترك مع {anchor} في {' و'.join(THEMES.get(t,t) for t in shared)}.")
        if not branch:
            remember(ranked[0][1])
            cards = [{"title":k,"blurb":say(*BOOKS[k][2:])+" "+why(k),"state":"CATALOG","price":None,"line":""} for _,k in ranked]
            return reply("BRANCH",say(f"If you liked {anchor}, these come close. Which branch should I check?",f"لو عجبك {anchor}، دول قريبين منه. أشوف في أنهي فرع؟"),cards,"discover")
        offers = [offer(k) for _,k in ranked]
        for o in offers: o["blurb"] += " "+why(o["title"])
        kept = offers if outage or not limit else [o for o in offers if within(o["price"],*limit)]
        left = [o for o in offers if o not in kept]
        note = "".join(say(f" Left out: {o['title']}, "+(f"{o['price']} EGP." if o["price"] is not None else "no current price."),
                           f" استبعدت {o['title']}: "+(f"{o['price']} جنيه." if o["price"] is not None else "مفيش سعر حديث.")) for o in left)
        if left: panel.append(["Left out",", ".join(o["title"] for o in left)])
        if not kept:
            remember(ranked[0][1])
            return reply("OVERLIMIT",say(f"Nothing similar in {branch} fits {limit[0]} {limit[1]} EGP.",f"مفيش حاجة شبهه في {place(branch)} في حدود {limit[1]} جنيه.")+note,intent="discover")
        best = next((o for o in kept if o["state"] in ("REPORTED","DAILY")),kept[0])
        remember(best["title"])
        cap = say(f" {limit[0]} {limit[1]} EGP",f" في حدود {limit[1]} جنيه") if limit and not outage else ""
        intro = say(f"If you liked {anchor}, here's what I'd look at in {branch}{cap}.",f"لو عجبك {anchor}، ده اللي أرشحه في {place(branch)}{cap}.")
        return reply(kept[0]["state"],intro+note,kept,"discover")

    remember(title)
    if not branch:
        card = {"title":title,"blurb":say(*BOOKS[title][2:]),"state":"CATALOG","price":None,"line":""}
        if not wants_stock and not limit:
            return reply("CATALOG",say("Good pick. Want me to check a branch near you?","اختيار حلو. تحب أشوفهولك في فرع قريب؟"),[card],"book details")
        return reply("BRANCH",say("Which branch? I can check Nasr City, Giza, Dokki or Maadi.","أنهي فرع؟ أقدر أشوف مدينة نصر أو الجيزة أو الدقي أو المعادي."),[card],"stock lookup")
    o = offer(title)
    if limit and o["state"] in ("REPORTED","ZERO","DAILY") and not within(o["price"],*limit):
        return reply("OVERLIMIT",say(f"{title} in {branch} "+(f"costs {o['price']} EGP, so it doesn't fit {limit[0]} {limit[1]} EGP." if o["price"] is not None else "has no current price, so I can't say it fits your limit."),
            f"{title} في {place(branch)} "+(f"بـ {o['price']} جنيه، وده بره حدود {limit[1]} جنيه." if o["price"] is not None else "مفيش ليه سعر حديث، فمقدرش أقول إنه في حدود ميزانيتك.")),intent="stock lookup")
    intro = {"REPORTED":say("Good news, it was there at the last report.","خبر حلو، كان موجود في آخر تحديث."),
             "DAILY":say("It was listed in the last daily file.","كان موجود في آخر ملف يومي."),
             "ZERO":say("Not this time.","للأسف مش موجود.")}.get(o["state"],say("I can't confirm that one.","مقدرش أأكدلك ده."))
    return reply(o["state"],intro,[o],"stock lookup")

def answer(db, query, session="demo"):
    r = respond(db, query, session)
    return r["state"], r["text"]

if __name__ == "__main__":
    db=setup()
    print("Nerdawy • offline simulation, no AI model | Something like Red Rising in Nasr City under 500 EGP | make it 300 | طب الجيزة؟ | R17 | exit")
    while True:
        try:
            question=input("> ").strip()
        except EOFError:
            break
        if question in ("exit","quit"):
            break
        print(*answer(db,question),sep=" • ")
