<p align="center"><a href="https://shivansh-shukla.vercel.app"><picture><source media="(max-width: 600px)" srcset="assets/hero-narrow.svg"><img src="assets/hero.svg" width="100%" alt="Shivansh Shukla. I build the systems behind investing. 1,919 commits since February 2025, one bar per week."></picture></a></p>

I'm Shivansh, a software engineer at [Univest](https://univest.in), an Indian investing and broking platform. I joined as an intern in January 2025 and stayed. Most of what I write lives in private repos, so this page draws it instead: each tile below is a small working picture of one system.

<p><picture><source media="(max-width: 600px)" srcset="assets/stack-narrow.svg"><img src="assets/stack.svg" width="100%" alt="My stack as layers, from screens down to cloud: screens: TypeScript, React, Next.js, Flutter, Dart; services: Java 17, Spring Boot, Python, FastAPI, WebSockets / STOMP; ai: Claude API, MCP; data + streams: PostgreSQL, MongoDB, Redis, Kafka, Flyway; cloud: AWS, GCP, Docker."></picture></p>

### At work: the systems behind the screen

Backend and full stack at Univest: Java and Spring Boot underneath, React in the internal tools.

<p><picture><source media="(max-width: 600px)" srcset="assets/work-1-narrow.svg"><img src="assets/work-1.svg" width="100%" alt="Support and sales CRM: leads pass through a router into weighted agent queues. Mutual-fund investing: lumpsum, SIP, switch and redeem orders travel in a SOAP envelope to BSE StarMF and a status comes back."></picture></p>
<p><picture><source media="(max-width: 600px)" srcset="assets/work-2-narrow.svg"><img src="assets/work-2.svg" width="100%" alt="Reconciliation: rows from the registrar feed compared with our books, with a units mismatch and a NAV mismatch flagged. Ads rule engine: conditions joined by OR and AND decide whether an ad is shown."></picture></p>
<p><picture><source media="(max-width: 600px)" srcset="assets/work-3-narrow.svg"><img src="assets/work-3.svg" width="100%" alt="One-tap sign-in: one tap first, OTP if it fails, with a kill switch and cohorts. F&amp;O ban list: two feeds are cross-checked and the list is published at 08:00 IST, skipping holidays."></picture></p>
<p><picture><source media="(max-width: 600px)" srcset="assets/work-4-narrow.svg"><img src="assets/work-4.svg" width="100%" alt="Market data: one-minute candles roll up into larger candles; a live price goes stale after five seconds. Algo trading: basket, plan, orders and positions."></picture></p>

<details>
<summary>The same eight systems, in words</summary>
<br>

- **Support and sales CRM.** Weighted queues decide which agent gets which lead, when to follow up and when to stop calling. Millions of tickets run through it.
- **Mutual-fund investing.** Lumpsum, SIP, switch and redemption orders through BSE StarMF, on a SOAP client I wrote by hand.
- **Reconciliation.** Reads the KFintech and CAMS feeds and shows which folio, unit or NAV disagrees with our books.
- **Ads rule engine.** Who sees which ad, where and how often, written as JSON trees of AND / OR conditions and changed without an app release.
- **One-tap sign-in.** OTPless first, a normal OTP as the fallback, rolled out by cohort behind a kill switch.
- **F&O ban list.** Two independent feeds, cross-checked and published at 08:00 IST. It knows the market holidays.
- **Market data.** A candle pipeline from one minute up to monthly, and live-price trade cards over STOMP that refuse a price older than five seconds.
- **Algo trading.** Strategy baskets, plans, orders and positions, plus the CMS screens the team runs them from.

</details>

### After work: things I built end to end

Click a picture to open the project.

<p><a href="https://bespokedesign.in"><picture><source media="(max-width: 600px)" srcset="assets/bespoke-narrow.svg"><img src="assets/bespoke.svg" width="100%" alt="BeSpoke, an interior-design platform that runs from enquiry to design, quote, site work and invoice. Opens bespokedesign.in."></picture></a></p>
<p><a href="https://github.com/shivansh179/vaani-app"><picture><source media="(max-width: 600px)" srcset="assets/vaani-narrow.svg"><img src="assets/vaani.svg" width="100%" alt="Vaani: a phone recording a conversation, and the result with a sample Hindi and English transcript, a summary and a task. Opens the app&#x27;s code."></picture></a></p>
<p><picture><source media="(max-width: 600px)" srcset="assets/teacher-narrow.svg"><img src="assets/teacher.svg" width="100%" alt="AI Teacher: a blackboard with a chalk lesson on Pythagoras, a speaker icon, and a student&#x27;s doubt in a speech bubble."></picture></p>
<p><a href="https://www.ylootrips.com"><picture><source media="(max-width: 600px)" srcset="assets/yloo-narrow.svg"><img src="assets/yloo.svg" width="100%" alt="Yloo Trips: a trip ticket with a part-payment bar, paid now and the rest later. Opens ylootrips.com."></picture></a></p>
<p><a href="https://pre-new-frontend.vercel.app"><picture><source media="(max-width: 600px)" srcset="assets/prenew-narrow.svg"><img src="assets/prenew.svg" width="100%" alt="Prenew365: a car with numbered inspection points, an evaluation checklist and a dealer auction with rising bids. Opens the site."></picture></a></p>

- **BeSpoke.** Interior design, enquiry to invoice. Spring Boot, Next.js, two Flutter apps. [bespokedesign.in](https://bespokedesign.in) · [partner app code](https://github.com/shivansh179/BeSpoke-Partner)
- **Vaani.** Hindi and English conversations in; transcript, speakers, summary and tasks out. Flutter, FastAPI, Claude. Code: [app](https://github.com/shivansh179/vaani-app) · [backend](https://github.com/shivansh179/vaani-backend) · [website](https://github.com/shivansh179/vaani-web)
- **AI Teacher.** A blackboard that writes and speaks lessons, and takes doubts mid-lesson. Next.js, Spring Boot, LLMs.
- **Yloo Trips.** Travel booking with part payments. Spring Boot, Next.js, Cloud Run. [ylootrips.com](https://www.ylootrips.com)
- **Prenew365.** Used-car evaluation and dealer auctions; I built the front end. [Live site](https://pre-new-frontend.vercel.app)

### Small decisions I'd defend in a code review

- A live price older than five seconds is not a live price, so a trade card can't be posted on it.
- One-tap sign-in ships with a kill switch. If the provider has a bad day, everyone is back on OTP without a release.
- Vaani tries a cloud speech model first and falls back to models on its own server, so one provider's outage doesn't cost you the recording.

### Reach me

<p>
<a href="https://shivansh-shukla.vercel.app"><picture><source media="(max-width: 600px)" srcset="assets/go-portfolio-narrow.svg"><img src="assets/go-portfolio.svg" width="32%" alt="Portfolio: shivansh-shukla.vercel.app"></picture></a>
<a href="https://www.linkedin.com/in/shivansh-shukla-01a139234"><picture><source media="(max-width: 600px)" srcset="assets/go-linkedin-narrow.svg"><img src="assets/go-linkedin.svg" width="32%" alt="LinkedIn: shivansh-shukla"></picture></a>
<a href="mailto:shivansh.shukla.2508@gmail.com"><picture><source media="(max-width: 600px)" srcset="assets/go-email-narrow.svg"><img src="assets/go-email.svg" width="32%" alt="Email: shivansh.shukla.2508@gmail.com"></picture></a>
</p>

[shivansh-shukla.vercel.app](https://shivansh-shukla.vercel.app) · [LinkedIn](https://www.linkedin.com/in/shivansh-shukla-01a139234) · [shivansh.shukla.2508@gmail.com](mailto:shivansh.shukla.2508@gmail.com) · Gurugram, India

<sub>B.Tech in Computer Science, SRM University Delhi-NCR, 2021 to 2025. Before Univest I interned at VarsityPro. Every picture here is an SVG drawn by <a href="build">a Python script in this repo</a>; the bars at the top are my real weekly commit counts and nothing else is stored.</sub>
