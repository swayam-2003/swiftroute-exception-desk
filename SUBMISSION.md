# Redsand — SwiftRoute challenge submission

**Full name:** [Your full name]

**Live demo URL:** http://localhost:8080 (run `docker compose up --build` in `swiftroute/`, or `http://localhost:5173` with local API + `npm run dev`)

**GitHub (optional):** https://github.com/swayam-2003/swiftroute-exception-desk

---

## Five short answers (≤400 words total)

**1. Why this problem?**  
SwiftRoute’s pain is attention, not miles. Fifteen people cannot watch five hundred rows while customers chase delays and unanswered emails—especially when connectivity drops. I focused on shrinking work to **exceptions** and helping ops reply accurately without building a full TMS.

**2. Most creative aspect?**  
An **exception-first queue** with explainable rules (delay, SLA risk, stuck hub, enquiry waiting), plus **grounded reply drafts** built only from fields on the record. The UI keeps a **cached snapshot** in the browser so yesterday’s truth is still searchable when the API is down.

**3. What failed first?**  
I initially filtered and sorted all deliveries in the browser. It was slow and noisy. I moved scoring and prioritisation to the server, paginated the queue, and tuned weights so customer-waiting cases float to the top.

**4. If workload doubled tomorrow?**  
First change: **background CSV ingest** and persisted state (SQLite/Postgres), with per-city workers. Second: cap optional LLM drafting and batch exception recompute so mornings stay sub-second for ops.

**5. With more time?**  
Ingest enquiries from email/WhatsApp into the same queue, add a small rules calibration view from resolved cases, and one-click “mark replied” to close the enquiry-waiting loop.

---

## Email draft (reply to Redsand)

Subject: SwiftRoute challenge — [Your full name]

Hello Redsand team,

Please find my SwiftRoute submission below.

**Name:** [Your full name]  
**Live demo:** http://localhost:8080 — run `docker compose up --build` from the project folder (no registration). Incognito-friendly.  
**GitHub:** [optional]

**Answers (five questions):**  
[Paste the five answers above — word count ≤400.]

Thank you for the opportunity.

Best regards,  
[Your full name]