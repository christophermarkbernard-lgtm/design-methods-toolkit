# Buzz Report — Scheduling for small clinics — 2026-12-22 (Cycle 1)

**Driving question:** What should we build first, over the next 12 to 18 months, to keep small clinics' schedules full? (The company in this example is fictional. The sources are real.)
**Scan frame:** Clinic scheduling, patient access, messaging rules + OUTSIDE: airlines, OUTSIDE: restaurant reservations

## Signals

### Only about a quarter of cancelled visits are rebooked within 30 days

- **What:** MGMA's 2025 benchmark data puts the cancellation rate at 19.95% of appointments, and only 27.40% of cancelled visits were rescheduled within 30 days. The figures cover single-specialty groups in 2024, and MGMA warns against treating the cancellation rate as a universal target.
- **Source:** About 1 in 3 medical groups see higher no-shows in 2026, MGMA, 2026-08-11 — https://www.mgma.com/mgma-stat/about-1-in-3-medical-groups-see-higher-no-shows-in-2026-as-patients-face-higher-costs
- **Domain:** core-adjacent
- **Verdict:** High relevance. The bigger leak is after the cancellation, and our product stops at that point today.

### No-shows are creeping up even where practices already send reminders

- **What:** In an August 2026 poll with 190 responses, 32% of medical groups reported higher no-show rates than in 2025, up from 27% a year earlier. Another 58% saw no change. MGMA notes that more reminders are unlikely to help when forgetting isn't the main reason patients miss.
- **Source:** About 1 in 3 medical groups see higher no-shows in 2026, MGMA, 2026-08-11 — https://www.mgma.com/mgma-stat/about-1-in-3-medical-groups-see-higher-no-shows-in-2026-as-patients-face-higher-costs
- **Domain:** core-adjacent
- **Verdict:** High relevance. Our reminder feature is now the minimum, so another round of reminder work won't move the number clinics care about.

### Patients say they want to reschedule online and join an automatic waitlist

- **What:** In Tebra's 2026 survey of 3,196 US adults, 69% said they'd be more likely to show up if they could reschedule online without calling, and 68% said they'd join a waitlist that offers the next open slot.
- **Source:** How to reduce no-shows at your medical practice in 90 days, Tebra, 2026 — https://www.tebra.com/theintake/practice-growth/how-to-reduce-no-shows-at-your-medical-practice-in-90-days *(weakly sourced)*
- **Domain:** core-adjacent
- **Verdict:** High relevance. Tebra sells scheduling software and stated intent isn't behavior, but both answers point at the moment a visit falls through.

### Automated waitlists fill open slots at large health systems

- **What:** A July 2026 study of US health systems found that high performers filled 38.8% of the appointments their automated waitlists offered. Visits booked this way were missed 3.1% of the time, against 6.6% for all appointments.
- **Source:** Automated Waitlists for Ambulatory Appointment Scheduling, Journal of Medical Internet Research, 2026-07-23 — https://www.jmir.org/2026/1/e90091
- **Domain:** core-adjacent
- **Verdict:** High relevance. The mechanic works, but the evidence comes from large systems with deep waitlists, so a small clinic still has to be tested.

### Tebra sells an AI voice assistant to independent practices

- **What:** Tebra's assistant answers forwarded calls and can schedule, reschedule, or cancel eligible appointments. It offers overflow, after-hours, or primary coverage and is built for independent practices.
- **Source:** AI Voice Assistant, Tebra, accessed 2026-12-22 — https://www.tebra.com/ai-voice-assistant
- **Domain:** core-adjacent
- **Verdict:** High relevance. A practice-software company already serves our exact customer on the phone, so building our own voice agent would be a late copy.

### Zocdoc charges for its AI phone assistant only when it manages an appointment

- **What:** Zocdoc launched Zo in May 2025 with no license or time-based fees. The company says early adopters see it resolve up to 70% of scheduling calls without staff.
- **Source:** Zocdoc Launches Zo by Zocdoc, Zocdoc, 2025-05-01 — https://www.zocdoc.com/about/news/zocdoc-launches-zo-by-zocdoc-an-ai-phone-assistant-that-vanquishes-hold-times-and-maximizes-appointment-scheduling/ *(weakly sourced)*
- **Domain:** core-adjacent
- **Verdict:** Medium relevance. The 70% figure is the vendor's own, but paying per outcome sets the pricing clinics will expect from us.

### New federal rules let callers narrow what an opt-out covers

- **What:** An FCC rule effective November 25, 2026 lets callers treat an opt-out as applying only to that category of informational robocall or robotext. Callers may also name one exclusive way to opt out, and must honor requests within ten business days.
- **Source:** Enhancing the Ability of Consumers To Control the Robocalls, Federal Register, 2026-10-26 — https://www.federalregister.gov/documents/2026/10/26/2026-21821/enhancing-the-ability-of-consumers-to-control-the-robocalls
- **Domain:** core-adjacent
- **Verdict:** Medium relevance. Slot offers should be their own message category, so a patient who stops them still gets appointment reminders.

### Patients will accept AI for admin tasks if a person is within reach

- **What:** In Salesforce's 2026 survey, 89% of patients called a clear "escalate to human" option essential for trusting AI administrative support. In the same survey, 58% said they delay or skip necessary care because scheduling is too difficult.
- **Source:** Patients trust doctors' agents over public AI, Salesforce, 2026-06-24 — https://www.salesforce.com/news/stories/patients-trust-doctors-agents-over-public-ai/ *(weakly sourced)*
- **Domain:** core-adjacent
- **Verdict:** Medium relevance. Every automated offer we send needs a visible way to reach the clinic.

### United lets travelers stand by for three earlier flights and keep their seat

- **What:** In September 2026 United began letting customers rebooked after a disruption stand by for up to three earlier flights while keeping their confirmed one. The app watches for openings and alerts them.
- **Source:** United Airlines launches automated earlier-flight standby feature, Future Travel Experience, 2026-09-19 — https://www.futuretravelexperience.com/2026/09/united-airlines-launches-automated-earlier-flight-standby-feature-for-disrupted-customers/
- **Domain:** OUTSIDE: airlines
- **Verdict:** High relevance. Keeping the confirmed seat removes the risk of saying yes, and that promise transfers directly to an earlier appointment.

### OpenTable's voice AI partners have seated 3 million diners

- **What:** OpenTable says its 20-plus voice AI partners have together seated 3 million diners, up 270% in 2026 compared with the same period in 2025.
- **Source:** OpenTable launches AI tools to help restaurants fill seats, IT Brief, 2026-09-11 — https://itbrief.com.au/story/opentable-launches-ai-tools-to-help-restaurants-fill-seats *(weakly sourced)*
- **Domain:** OUTSIDE: restaurant reservations
- **Verdict:** High relevance. OpenTable kept control of the booking record and let partners compete on voice, which is the position we should copy.

### OpenTable reports 60% fewer no-shows where restaurants take deposits

- **What:** OpenTable says restaurants using deposits through its system saw a 60% reduction in no-shows. In the same UK report, 44% of diners said a small deposit or card hold would encourage them to honor or cancel a booking.
- **Source:** No-show rates fall year-on-year, Restaurant Online, 2026-10-06 — https://www.restaurantonline.co.uk/Article/2026/10/06/no-show-rates-fall-year-on-year-report-finds/ *(weakly sourced)*
- **Domain:** OUTSIDE: restaurant reservations
- **Verdict:** Medium relevance. Deposits work for dinner, but charging a patient before care raises access and trust problems we shouldn't take on first.

### OpenTable adds a 2% fee to deposits and no-show charges

- **What:** OpenTable began adding a 2% service charge to payments made through its site, including deposits and no-show penalties. Restaurants can absorb it or pass it on.
- **Source:** OpenTable begins adding a 2% service fee, The Philadelphia Inquirer, 2026-01-14 — https://www.inquirer.com/food/restaurants/opentable-service-fee-no-show-restaurant-reservation-20260114.html
- **Domain:** OUTSIDE: restaurant reservations
- **Verdict:** Low relevance. It shows a business model for protecting bookings, but it depends on deposits we don't plan to take.

## Synthesis

**Patterns:** Airlines and large health systems have reached the same answer from different directions: watch for openings automatically, and let people try for an earlier one without giving up what they have. Our read is that small clinics face the same gap with fewer tools for it. Restaurants add a second lesson, because OpenTable owns the booking record and leaves voice to partners.

**Signals in tension:** Deposits show the largest reported effect on no-shows, but they work by making people pay, and clinics are seeing patients skip care as costs rise. We weight the clinic evidence more. The waitlist results are strong, but they come from large systems. Whether a clinic with three providers has enough people waiting is unresolved.

**Assumption ledger:**
- Patients miss visits mainly because they forget → falsified — 81% of providers in Tebra's survey believe this, but patients more often cite work conflicts, weather, and emergencies.
- Clinic staff rebook most cancelled visits → falsified — only 27.40% are rescheduled within 30 days in MGMA's data.
- AI phone answering is still open territory for small clinics → falsified — Tebra and Zocdoc both sell it today.
- Patients will move their appointment from an automated offer → supported — high-performing health systems fill 38.8% of offered appointments.
- Small clinics have enough waiting patients to fill an opening → open — we found no study of clinics this size.

**Roadmap implications:**
- Act now:
  - Offer every patient who cancels a new time before the conversation ends.
  - Offer the open slot to patients already booked later, and let them keep their place until they accept.
  - Connect to the voice agents clinics choose instead of building one.
- Watch:
  - Whether waitlists are deep enough in clinics with fewer than ten providers
  - Whether patients accept card holds for medical visits
  - The FCC's follow-up proposal on opt-out timing

## For next cycle

- Watch list: Voice agents adding outbound waitlist calls, results from clinics with fewer than ten providers, FCC opt-out proposals.
- Domains to keep / drop: Keep airlines, which gave us the "keep your seat" idea. Keep restaurants for platform strategy, and stop tracking their deposit fees.

## Sources

1. About 1 in 3 medical groups see higher no-shows in 2026 — MGMA, 2026-08-11 — https://www.mgma.com/mgma-stat/about-1-in-3-medical-groups-see-higher-no-shows-in-2026-as-patients-face-higher-costs
2. How to reduce no-shows at your medical practice in 90 days — Tebra, 2026 — https://www.tebra.com/theintake/practice-growth/how-to-reduce-no-shows-at-your-medical-practice-in-90-days
3. Automated Waitlists for Ambulatory Appointment Scheduling — Journal of Medical Internet Research, 2026-07-23 — https://www.jmir.org/2026/1/e90091
4. AI Voice Assistant — Tebra, accessed 2026-12-22 — https://www.tebra.com/ai-voice-assistant
5. Zocdoc Launches Zo by Zocdoc — Zocdoc, 2025-05-01 — https://www.zocdoc.com/about/news/zocdoc-launches-zo-by-zocdoc-an-ai-phone-assistant-that-vanquishes-hold-times-and-maximizes-appointment-scheduling/
6. Enhancing the Ability of Consumers To Control the Robocalls — Federal Register, 2026-10-26 — https://www.federalregister.gov/documents/2026/10/26/2026-21821/enhancing-the-ability-of-consumers-to-control-the-robocalls
7. Patients trust doctors' agents over public AI — Salesforce, 2026-06-24 — https://www.salesforce.com/news/stories/patients-trust-doctors-agents-over-public-ai/
8. United Airlines launches automated earlier-flight standby feature — Future Travel Experience, 2026-09-19 — https://www.futuretravelexperience.com/2026/09/united-airlines-launches-automated-earlier-flight-standby-feature-for-disrupted-customers/
9. OpenTable launches AI tools to help restaurants fill seats — IT Brief, 2026-09-11 — https://itbrief.com.au/story/opentable-launches-ai-tools-to-help-restaurants-fill-seats
10. No-show rates fall year-on-year — Restaurant Online, 2026-10-06 — https://www.restaurantonline.co.uk/Article/2026/10/06/no-show-rates-fall-year-on-year-report-finds/
11. OpenTable begins adding a 2% service fee — The Philadelphia Inquirer, 2026-01-14 — https://www.inquirer.com/food/restaurants/opentable-service-fee-no-show-restaurant-reservation-20260114.html
