# Naukri Rozana - Pakistan Jobs Website

Live: https://naukri-rozana.netlify.app/

![Naukri Rozana](preview.png)

A daily updated Pakistan jobs website built by Muhammad Haris. Real openings
across Government, Bank, IT, Teaching, Healthcare, Remote and Internship
categories, each job on its own SEO page with a direct Apply Now button to
the original source. Applying is always free, fee-demanding listings are
excluded, and expired jobs are removed.

Built with plain Python (no dependencies): `jobs.json` holds the data and
`build.py` generates the full static site, including category pages, city
pages, sitemap and JobPosting structured data.

This is a private jobs website, not an official Government of Pakistan site.

---

Static jobs website. Har job ka apna page hai taake Google se log ayen,
category aur city pages bhi bante hain, aur homepage par search aur filters hain.

Note: "Rozgar Pakistan" naam pehle se ek mojood jobs website ka hai, aur
Rozgar.pk Rozee.pk ka brand hai, is liye site ka naam **Naukri Rozana** rakha hai.
Ye private jobs website hai, Government of Pakistan ki official website nahi hai.

## Files

- `jobs.json` - tamam jobs ka data. Nayi job yahin add hoti hai.
- `build.py` - site banane wala script, koi external dependency nahi.
- `index.html`, `jobs/`, `category/`, `city/`, `sitemap.xml`, `robots.txt`,
  `styles.css`, `app.js` - build se banti hain. Inhe haath se edit na karein.

## Roz nayi jobs add karna (daily routine)

1. Aaj ki asal Pakistan job openings research karein: Rozee, Mustakbil,
   company career pages, government job portals.
2. Har job ke liye check karein:
   - Deadline guzri hui na ho.
   - Apply karne ki fee mangne wali job bilkul na lagayein.
   - Salary, deadline ya koi fact source par na ho to khali chhor dein, invent na karein.
   - Summary apne alfaaz me likhein, source ki lambi description copy na karein.
   - `url` me asal apply/source link bilkul waisa hi likhein jaisa source par hai.
3. `jobs.json` me har nayi job ka ek object add karein:

```json
{
  "title": "Job title",
  "company": "Company name",
  "city": "Lahore",
  "category": "IT & Software",
  "type": "Full-time",
  "salary": "Rs 50,000 to 80,000 per month",
  "salary_min": 50000,
  "salary_max": 80000,
  "posted": "2026-12-23",
  "deadline": "2027-01-10",
  "summary": "2-3 lines me job ki tafseel apne alfaaz me.",
  "url": "https://asal-apply-link.example/job",
  "source": "Rozee.pk",
  "added_on": "2026-12-23"
}
```

`salary`, `salary_min`, `salary_max`, `posted` aur `deadline` optional hain.
`added_on` aaj ki date rakhein, homepage ki "Aaj ki nayi jobs" isi se banti hai.
Categories ye istemal karein taake pages saaf rahen: Government, Bank,
IT & Software, Sales & Marketing, Teaching, Healthcare, Remote, Internship,
Human Resources, Finance. Nayi category likhne se us ka page khud ban jayega.

4. Purani jobs jin ki deadline guzar gayi ho, unhe `jobs.json` se hata dein.
5. Site dobara banayein:

```bash
cd ~/workspace/goals/pakistan-jobs-website/site
SITE_URL=https://asal-live-domain.example python3 build.py
```

`SITE_URL` live domain rakhein, sitemap, canonical aur WhatsApp share links
isi se bante hain. Baghair `SITE_URL` ke example.com lag jata hai, wo live
par kabhi na bhejein.

6. Build ke baad homepage aur 2 job pages khol kar check karein, phir deploy karein.

## Local test

```bash
cd ~/workspace/goals/pakistan-jobs-website/site
python3 build.py
python3 -m http.server 8765
```

Phir browser me `http://localhost:8765/` kholein.
