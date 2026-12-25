"""Local fixture replay. All ages are measured at the same simulated instant."""
import sqlite3
import re

BOOKS = {
    "Red Rising": ("ريد رايزنج", {"politics", "rebellion"}, "A rebel enters the ruling elite.", "ثائر بيتسلل للطبقة الحاكمة."),
    "Dune": ("كثيب", {"politics", "desert"}, "Rival houses compete for control of a desert planet.", "عائلات بتتنافس على حكم كوكب صحراوي."),
    "The Hobbit": ("الهوبيت", {"adventure"}, "A reluctant traveler joins a quest for treasure.", "مسافر متردد بينضم لرحلة بحث عن كنز.")
}
STORES = {"Nasr City":"مدينة نصر", "Giza":"الجيزة", "Dokki":"الدقي", "Maadi":"المعادي"}

def setup():
    db = sqlite3.connect(":memory:")
    db.executescript("""
    CREATE TABLE inventory(title, branch, tier, copies, age_minutes);
    INSERT INTO inventory VALUES
    ('Red Rising','Nasr City',1,2,4), ('Red Rising','Giza',1,3,7),
    ('Red Rising','Dokki',2,1,800), ('Red Rising','Maadi',3,NULL,NULL),
    ('Dune','Nasr City',1,0,1), ('Dune','Giza',2,2,1500);
    CREATE TABLE requests(reference, owner, status);
    INSERT INTO requests VALUES ('R17','demo','PENDING');
    CREATE TABLE context(session PRIMARY KEY, title);
    """)
    return db

def stock(tier, copies, age):
    if tier == 3:
        return "CALL"
    if tier not in (1,2) or age is None or age < 0 or copies is None or copies < 0:
        return "UNKNOWN"
    if age > {1:5, 2:1440}[tier]:
        return "STALE"
    if tier == 2:
        return "DAILY"
    return "REPORTED" if copies else "ZERO"

def answer(db, query, session="demo"):
    q = query.casefold()
    arabic = bool(re.search('[ء-ي]', q))
    def say(en, ar):
        return ar if arabic else en
    def has(*words):
        return any(w in q for w in words)
    ref = re.search(r'\br\d+\b', q)
    if ref:
        row = db.execute("SELECT status FROM requests WHERE reference=? AND owner=?",
                         (ref[0].upper(),session)).fetchone()
        if not row:
            return "UNKNOWN",say("No matching request.","مفيش طلب مطابق.")
        return row[0],say("Awaiting store confirmation. Please wait before traveling.",
                          "لسه مستنيين تأكيد المكتبة. استنى قبل ما تروح.")
    if has("reserve","احجز","book it"):
        return "HANDOFF",say("Use the app to request a hold. Nothing was booked.",
                             "اطلب الحجز من التطبيق. لسه مفيش حجز.")
    titles = [k for k,v in BOOKS.items() if has(k.casefold(),v[0])]
    if not titles and has(" it ", "there", "what about", "طب ", "فيه", "موجود؟"):
        titles = [r[0] for r in db.execute("SELECT title FROM context WHERE session=?", (session,))]
    if len(titles)!=1:
        return "CLARIFY",say("Which title? Try Red Rising, Dune or The Hobbit.",
                             "تقصد أنهي كتاب؟ جرب ريد رايزنج أو كثيب أو الهوبيت.")
    title = titles[0]
    if has("similar","recommend","زي ","شبه","رشح"):
        # Stand-in for a retrieval index. Require positive overlap.
        scores = [(len(v[1] & BOOKS[title][1]), k) for k,v in BOOKS.items() if k!=title]
        score, candidate = max(scores)
        if not score:
            return "ABSTAIN",say("No supported match.","ملقتش كتاب مشابه في البيانات.")
        title = candidate
    db.execute("INSERT OR REPLACE INTO context VALUES (?,?)",(session,title))
    book = BOOKS[title]
    summary = title+" — "+say(book[2],book[3])
    branches = [k for k,v in STORES.items() if has(k.casefold(),v)]
    if not branches and not has("stock","available","pickup","موجود","متاح","متوفر","where","فين"):
        return "CATALOG",summary
    if len(branches)!=1:
        return "BRANCH",summary+say(" Which branch?"," أنهي فرع؟")
    branch = branches[0]
    row = db.execute("SELECT tier,copies,age_minutes FROM inventory WHERE title=? AND branch=?",
                     (title,branch)).fetchone()
    tier,n,age = row or (None,None,None)
    state = stock(tier,n,age)
    msg = {
        "REPORTED":say(f"Store reported {n} copies. No hold yet.",f"المكتبة أبلغت عن {n} نسخ. لسه مفيش حجز."),
        "ZERO":say("Store reported zero copies.","المكتبة أبلغت إن النسخ خلصت."),
        "DAILY":say(f"Daily file listed {n}. Call to verify.",f"الملف اليومي سجل {n}. اتصل للتأكيد."),
        "STALE":say("Update expired. Call before traveling.","البيانات قديمة. اتصل قبل ما تروح."),
        "UNKNOWN":say("Stock unknown.","المخزون غير معروف."),
        "CALL":say("Phone confirmation only.","التأكيد بالتليفون بس.")
    }[state]
    stamp = "" if age is None or age<0 else say(f"Updated {age} min ago. ",f"آخر تحديث من {age} د. ")
    return state,summary+"\n"+say(branch,STORES[branch])+" | "+stamp+msg

if __name__ == "__main__":
    db=setup()
    print("Nerdawy • simulation | Red Rising in Nasr City? | طب الجيزة؟ | R17 | exit")
    while True:
        try:
            question=input("> ").strip()
        except EOFError:
            break
        if question in ("exit","quit"):
            break
        print(*answer(db,question),sep=" • ")
