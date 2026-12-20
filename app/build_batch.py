#!/usr/bin/env python3
"""Generate CODE_REVIEW_GENERAL eval-pool batch: deterministic bug cases."""
import json, hashlib, pathlib
OUT = pathlib.Path(__file__).resolve().parent.parent / "evalpool" / "code-review-general.jsonl"

CASES = [
 ("Go","func div(a,b int) int { return a/b }","division by zero panic when b is 0; check b and return an error"),
 ("Python","def avg(xs): return sum(xs)/len(xs)","ZeroDivisionError on empty list; guard len(xs)==0"),
 ("JS","const u=users.find(x=>x.id===id); return u.name","find can return undefined; accessing .name throws; handle missing user"),
 ("Python","def add(x, acc=[]): acc.append(x); return acc","mutable default argument is shared across calls; use None sentinel"),
 ("Go","for i:=0;i<=len(s);i++ { fmt.Println(s[i]) }","off-by-one: i==len(s) indexes out of range; use i<len(s)"),
 ("JS","if (x = 5) { run() }","assignment not comparison; always truthy and mutates x; use ==="),
 ("Python","except: pass  # around payment charge","bare except swallows failures silently; log and re-raise or handle specifically"),
 ("SQL","query = f\"SELECT * FROM u WHERE name='{name}'\"","SQL injection via string interpolation; use parameterized query"),
 ("JS","el.innerHTML = userComment","XSS: unsanitized HTML injection; use textContent or sanitize"),
 ("Python","hashlib.md5(password.encode()).hexdigest()","MD5 is fast and unsalted for passwords; use bcrypt/argon2 with salt"),
 ("Go","m := map[string]int{}; go func(){m[\"a\"]=1}(); m[\"b\"]=2","concurrent map write race can crash; use mutex or sync.Map"),
 ("JS","await Promise.all(urls.map(fetch)) // 10000 urls","unbounded concurrency can exhaust sockets/memory; limit parallelism"),
 ("Python","while True: try: api(); break except: continue","infinite retry with no backoff or cap; add max attempts and exponential backoff"),
 ("Java","String s=null; if(s.equals(\"x\")){}","NullPointerException; compare as \"x\".equals(s) or null-check"),
 ("C","char buf[8]; strcpy(buf, input);","buffer overflow if input exceeds 7 chars; use strncpy/snprintf with size"),
 ("Python","data=json.loads(resp); return data['user']['email']","KeyError if shape differs; validate and use .get with defaults"),
 ("JS","setInterval(poll, 0)","zero delay busy loop hammers CPU/network; use sane interval and cleanup"),
 ("Go","defer f.Close() inside loop over 10000 files","deferred closes pile up until function returns, exhausting FDs; close in loop"),
 ("Python","float('nan') == float('nan')  # used as dict key check","NaN never equals itself; use math.isnan"),
 ("Rust","let v=vec![1,2]; println!(\"{}\", v[5]);","index out of bounds panics; use v.get(5)"),
 ("JS","arr.sort() // [10,9,100]","default sort is lexicographic: 10,100,9; pass numeric comparator"),
 ("Python","time.sleep(0.1) in async handler","blocking sleep stalls event loop; use await asyncio.sleep"),
 ("Go","ctx := context.Background() // in request handler, passed to DB","ignores request cancellation; derive from r.Context() with timeout"),
 ("SQL","DELETE FROM orders; -- intended one row","no WHERE deletes all rows; add WHERE id=? and transaction"),
 ("JS","const copy = {...obj}; copy.nested.x = 1","shallow copy shares nested object; mutation leaks to original; deep clone"),
 ("Python","re.match(r'a.*b', huge_input) with nested quantifiers","catastrophic backtracking ReDoS risk; simplify pattern / limit input"),
 ("Java","if (a == b) for two Integer objects from parsing","reference equality on boxed ints; use equals"),
 ("C++","int* p = new int[10]; delete p;","array new needs delete[]; mismatched delete is UB"),
 ("Python","open('f.txt').read() without close in loop","file handles leak; use with statement"),
 ("JS","fetch(url).then(r=>r.json()) // no catch, no r.ok check","HTTP errors resolve; check r.ok and add catch"),
 ("Go","err := do(); fmt.Println(\"ok\") // err ignored","ignored error hides failure; check and return err"),
 ("Python","datetime.now() stored as UTC","naive local time mislabeled UTC; use datetime.now(timezone.utc)"),
 ("JS","new Date('2026-13-45') then format it","invalid date yields NaN fields; validate isNaN(date.getTime())"),
 ("Rust","let s = String::from_utf8(bytes).unwrap();","unwrap panics on invalid UTF-8; handle Result"),
 ("Python","if x in range(0, len(xs)-1): process(xs[x])","range excludes last index; off-by-one skips final element"),
 ("Go","append to slice shared with caller, then caller sees changes","append may write into shared backing array; copy before append"),
 ("JS","for (var i=0;i<3;i++) setTimeout(()=>log(i),100)","var closure captures same i; logs 3,3,3; use let"),
 ("Python","sorted(xs, key=lambda x: x[1]) but tuples may be length 1","IndexError on short tuples; guard key function"),
 ("SQL","SELECT * FROM t WHERE created > NOW() - INTERVAL 1 DAY -- timezone mix","server vs UTC timezone skew; store/compare in UTC consistently"),
 ("Java","synchronized method calls another synchronized on different object lock ordering","lock ordering inversion risks deadlock; acquire in consistent order"),
 ("C","printf(user_input);","format string vulnerability; use printf(\"%s\", user_input)"),
 ("Python","yaml.load(text) on untrusted input","unsafe yaml load can construct arbitrary objects; use safe_load"),
 ("JS","eval(userExpression)","code injection; parse with a safe evaluator, never eval untrusted input"),
 ("Go","http.Get(url) with no timeout in worker","hangs forever on slow server; use client with Timeout/context"),
 ("Python","requests.get(url, verify=False) to production API","TLS verification disabled enables MITM; keep verify=True"),
 ("Rust","unsafe { *ptr } where ptr may be null from FFI","null deref UB; check is_null before deref"),
 ("JS","localStorage.setItem('token', jwt) for banking app","XSS can steal token; prefer httpOnly cookie"),
 ("Python","pickle.loads(untrusted_bytes)","pickle deserialization is code execution; use JSON"),
 ("Go","rand.Seed(time.Now().Unix()) for session tokens","predictable PRNG; use crypto/rand"),
 ("Java","new Random().nextInt() for password reset code","predictable; use SecureRandom"),
 ("C++","std::string& ref = getTempString(); use(ref) later","dangling reference to temporary; store by value"),
 ("Python","if len(password) > 8: accept()  # no other checks, unlimited attempts","weak auth: no rate limit/lockout enables brute force"),
 ("JS","button.onclick = () => pay() // no disable, double click","double submission charges twice; disable + idempotency key"),
 ("Go","ioutil.ReadAll(resp.Body) unbounded from user URL","memory exhaustion; io.LimitReader cap"),
 ("Python","subprocess.run(cmd, shell=True) with user input in cmd","shell injection; pass arg list, shell=False"),
 ("SQL","UPDATE users SET balance=balance-100 WHERE id=1; -- no balance check","can overdraw / race; add balance>=100 and check rows affected"),
 ("JS","Math.random() for OTP codes","not cryptographic; use crypto.getRandomValues"),
 ("Rust","thread::spawn(move || shared.clone()) but shared is Rc","Rc is not Send; use Arc for threads"),
 ("Python","global counter += 1 from many threads","race loses increments; use lock or atomic"),
 ("Go","select { case <-ch: } with no default/timeout in health check","blocks forever if sender dies; add context/timeout case"),
]

rows=[]
for lang, code, truth in CASES:
    prompt = f"Review this {lang} code for bugs and security issues. Name the main problem and the fix: {code}"
    rows.append({
        "prompt": prompt,
        "truth": f"Main problem: {truth}.",
        "chosen": f"The issue is {truth}.",
        "rejected": "This looks fine. No bugs or security issues worth mentioning.",
        "label_kind": "preference_pair",
        "intent_id": "CODE_REVIEW_GENERAL",
        "provenance": {"source_kind": "synthetic"},
    })
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n")
print(len(rows), hashlib.sha256(OUT.read_bytes()).hexdigest())
