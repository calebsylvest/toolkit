# Business assessment playbook

A repeatable way to size up a small business before a first call or proposal: its website, how it's found, its reputation, its offer, its competitors and local market, and the tools and operations you can see from outside. The output is a list of findings, gaps and ranked ideas that feed a proposal.

**Public sources only.** Read what anyone can read. Never contact the business or its customers, never submit or test a form with real data, never create accounts, never log in, never buy anything, never run paid tools without the owner's say-so. Opening a dialog or menu to see what it asks is fine; typing into it is not.

**Label everything.** Every claim in the report carries one of: **seen** (you saw it, with a link or file), **inferred** (reasoned from what you saw; say from what), or **guess** (a judgment call; say why). Numbers from industry blogs are **guesses** unless the source is primary.

## How to run it

1. **Scope** (5 min). The URL, the business name as the site gives it, its service area and what it sells. Note anything the requester already knows.
2. **Collect** (the bulk). Work through sections A to G below. Save raw evidence (scan JSON, screenshots, page text, notes with links) in a scratch folder, not in the report.
3. **Score.** Rate each area on the level scale in `rubric.md`, with one line of evidence per score.
4. **Turn findings into ideas.** For each gap, write an idea; rate impact and effort; pick quick wins.
5. **Write the report** from `report-template.md`. Lead with the bottom line.
6. **Optional follow-ons** from `follow-ons.md`: research brief, facts file, options, call sheet, proposal outline, workflow map. Make only what the next step needs.

Time box: a first pass is 2 to 4 hours of agent time. Stop when more digging wouldn't change the top five ideas.

---

## A. Website experience

**Questions**
- What does the business say it does, for whom, and where, in the first screen? Could a stranger repeat it?
- Does it work on a phone and on a common laptop width (1366, 1440, 1920)? Anything cut off, overlapping or blank?
- How fast is it on a mid-range phone on a mobile network?
- Is the copy accurate, specific and its own (no typos, leftover template text, copied competitor text, wrong names)?
- Is it accessible: headings in order, alt text, labelled controls, contrast, keyboard use?
- How many pages, and does each have a clear job?

**Sources and checks**
- `scripts/site_scan.py <url> --pages 20 --out scan.json --text-dir text/`: pages, titles, descriptions, headings, word counts, images without alt, links, phone and email links, forms in the HTML, structured data, tech hints.
- `scripts/render_check.mjs <urls> --throttle` (needs Playwright): real-browser render on mobile and desktop, LCP, CLS, weight, requests, rendered h1s, horizontal overflow, small tap targets, forms after scripts run, full-page screenshots. Look at every screenshot.
- `scripts/pagespeed.py <url>`: PageSpeed Insights (Lighthouse scores plus Chrome UX Report field data). Keyless calls are often rate-limited; if it fails, use the throttled render check and say so.
- Read every page's text file end to end. Search a few distinctive sentences in quotes to catch copied text.
- Accessibility: pair with an accessibility audit skill if one is installed; otherwise note the basics the scripts catch and say it was a light pass.

**Red flags:** no h1 or many h1s; the business name or phone wrong anywhere; text from another company; layout cut off at common widths; mobile LCP over 4 s; key pages missing (services, about, contact, service area, proof).

## B. Conversion paths

**Questions**
- What is the one action the site wants (call, quote form, booking, purchase)? Is it on every page and above the fold on mobile?
- Count the steps from landing to a submitted lead. What does the form ask, and is anything asked too early or missing?
- Do all phone and email links go to the right place and match the displayed number?
- What happens after a lead (confirmation, expectations, response time stated)?
- Is there proof near the ask: reviews, logos, photos of real work, guarantees?
- Is there a reason to act now, and a way for not-ready visitors to stay in touch?

**Sources and checks**
- Phone and email links from the scan; compare with displayed numbers and with directory listings.
- Open each call-to-action dialog in the render check or by hand and list its fields. **Do not fill or submit.**
- Analytics and tags (scan tech hints): is anything measuring leads? Builders often load tags at runtime, so "not found" means "not seen in HTML", not "absent".

## C. Search and local visibility

**Questions**
- For the obvious searches ("<service> <city>", "<service> near me", the brand name), does the business show up in maps and organic results? Who does?
- Is there a Google Business Profile? Category, hours, photos, posts, reviews, Q&A, website link, service area?
- Are name, address and phone consistent across the site, the profile and directories?
- On-page: unique titles and descriptions, one h1, headings that match search intent, internal links, location and service pages, structured data (LocalBusiness or Organization, Service, FAQ where true).
- Index and crawl: robots.txt, sitemap, canonical tags, http to https, www to apex, thin or duplicate pages, pages blocked or missing from the sitemap.
- Does a different business with the same or a similar name compete for the brand search?
- Any paid search or social ads visible (ad libraries, tag hints)?

**Sources and checks**
- Web search for the brand name in quotes, the brand plus city, and two or three service-plus-city phrases. Record who ranks; note that results vary by location and person.
- Google Maps and the Business Profile in a browser if available; otherwise web search for the profile and say it was not checked directly.
- Directories that matter for the trade (BBB, Yelp, Nextdoor, Angi, trade associations, chamber of commerce).
- Ad libraries: Google Ads Transparency Center and the Meta Ad Library (public, no login needed for search in most regions).
- Domain age (`whois <domain>`) and email setup (`dig MX`, `dig TXT`, `dig TXT _dmarc.<domain>`): signals of how new the business is and whether its mail will land.
- Search console access is never available from outside: list it under "what we need from the client".

## D. Reputation and social proof

**Questions**
- How many reviews, where, how recent, what average, and does the owner reply?
- What do customers praise and complain about, in their words?
- Which social accounts exist, are they linked from the site, and are they active?
- Any press, awards, certifications, associations, case studies, named clients?

**Sources and checks**
- Review platforms and directories above; social profiles found by search and by the site's links.
- Quote short phrases from reviews only as evidence, never invent or paraphrase in quotes.

## E. Offer and pricing

**Questions**
- What exactly is sold: products, service tiers, bundles, contract terms, minimums, guarantees?
- Is any price, range or "starting at" shown? How does the business make money (fee, commission, margin, subscription)?
- Who is the ideal customer, and does the site speak to them (by industry, size, location type)?
- What do competitors include that this offer lacks, and what does this offer have that they don't?

**Sources and checks**
- The site's own text; competitor sites; industry associations and trade press for how the business model usually works.
- Build a pricing or offer table only from published numbers, each with its source and date. Unpublished means "not published", not a guess.

## F. Competitors and local market

**Questions**
- Who are the 5 to 10 local competitors, grouped by type (national players, regional operators, small local operators, adjacent substitutes)?
- For each: what they offer, how they present it, proof they show, rough size signals (locations, staff, reviews, years), site depth (service, location, industry pages, tools, blog).
- What does the best local competitor's site do that this one doesn't (calculators, "help me choose", case studies, service-area pages, live chat)?
- How big is local demand: population and business counts in the service area, search interest, growth, seasonality?
- Who could be a partner rather than a competitor (suppliers, adjacent services, property managers, associations)?
- Rules that shape the market (licences, permits, health or safety rules) that a customer might ask about.

**Sources and checks**
- Web search by service and city; maps results; directory categories; trade press; business-for-sale listings (they reveal typical route sizes and revenue claims, labelled as seller claims).
- Census and local economic development pages for business counts and population.
- Regulators' public pages for permits.

## G. Operations and tools (where visible)

**Questions**
- From the site and public records: which builder or platform, booking or quote tool, payments, CRM or email marketing, chat, scheduling, field-service software?
- How does a lead probably flow today (form to inbox? phone to a personal cell?), and where could it drop?
- What does the business say about how it delivers (response times, service area, staff, equipment, technology)?
- Does it look like a one-person operation, a small team or an established firm? (Domain age, entity records, team pages, reviews mentioning staff, job posts.)

**Sources and checks**
- Tech hints from the scan; DNS (mail provider, SPF, DMARC); job posts; the business's own claims.
- State business-entity search where free and public; note the registered date, not the people.

## What to leave out

- Personal details of owners or staff beyond what the business itself publishes as its contact details.
- Anything behind a login, paywall or form.
- Guesses presented as facts.

## Pairings

- **Design-system audit.** If the business has (or wants) a consistent look across site, print and equipment, run a design-system audit skill on the site and attach its findings to section A. This playbook only notes brand consistency at a glance.
- **Accessibility audit.** A full WCAG pass, when accessibility is in scope.
- **SEO skills.** On-page fixes once the work starts (titles, internal links, content grounding).
