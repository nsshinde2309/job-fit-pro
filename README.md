# job-fit-pro

Agent Skills (SKILL.md) that help job seekers in any field check job fit, review their resume and prepare applications. India first. Free and open source (MIT).

> Status: early draft, private while in development. All six skills are drafted but only job-fit-check and resume-check have been run on an assistant. Scores are guidance, not predictions of shortlisting. Rubrics are generated per user and are not expert reviewed.

## Skills

| Skill | Use it to | Status |
|---|---|---|
| `job-fit-check` | Check how well your resume fits a job description | Draft |
| `resume-check` | Review ATS safety, structure, bullets and keywords | Draft |
| `resume-rewrite` | Rewrite or tailor your resume | Draft |
| `profile-audit` | Improve LinkedIn and Naukri profiles | Draft |
| `company-research` | Research a company before applying | Draft |
| `interview-prep` | Prepare for interviews | Draft |

## Install

Each skill is a separate zip, so install only what you need. Get the zips from the Releases page (one per skill) or build them yourself (see Develop).

### Claude (claude.ai, Desktop, mobile)
1. Open Settings > Capabilities and make sure **Create and edit files** (code execution) is on. Skills need it.
2. Open **Customize > Skills** (web: claude.ai/customize).
3. Click **+**, then **Create skill**, then **Upload a skill**, and choose the zip. Do not unzip it.
4. Check that the skill appears in your list and is switched on.

On Team and Enterprise plans, an admin may need to enable Skills first.

### Claude Code
Copy the skill folder (not the zip) into `~/.claude/skills/` or your project's `.claude/skills/`, for example `~/.claude/skills/job-fit-check/`.

### ChatGPT, Gemini and other assistants
Install steps and support for custom skills differ by assistant and plan, and have not been tested yet. Until then, you can open a skill's `SKILL.md` and paste it into a chat as instructions, and attach the files in its `references/` folder. Results may be weaker.

## Use

Start a new chat and attach your resume.

- `job-fit-check`: attach your resume, paste the job description and ask "Do I fit this job? Should I apply?" It shows the field, level, rubric and requirement list first and waits for you to confirm. If your resume is thin, it asks about your projects and stack.
- `resume-check`: attach your resume and ask "Check my resume", optionally with a job description.
- `profile-audit`: upload your LinkedIn profile PDF (More, then Save to PDF) plus screenshots of headline, About, Featured and Skills. For Naukri, share screenshots of each section, as it has no profile download. Never share your login.

For consistent results, confirm the proposed list without changes and save the rubric block it offers.

## Privacy and safety

- Everything stays in your own assistant account under that provider's terms. This project stores nothing.
- Remove your phone number, email and address before uploading if you prefer.
- The skills never ask for passwords, never scrape LinkedIn or Naukri, and use only what you upload or paste.
- They don't use gender, religion, caste, age, marital status, photo or disability in any score.
- They never add facts you didn't give. Details you tell them are marked "told by user, not on resume".

## Known limits

- Scores for the same resume and job can vary by about 5 points between runs, and by more if the must-have list differs. Confirm the list each time.
- If the assistant can't run code, the score is calculated by hand and the report says so.
- Generated rubrics have not been reviewed by experts.

## Develop

    python3 -m unittest discover -s tests -v
    python3 build/build.py      # creates dist/<skill>.zip for each skill

Layout: `skills/<name>/SKILL.md` per skill, `rubrics/` shared files copied into each zip by the build script, `skills/job-fit-check/scripts/score.py` for scoring.

## Licence

MIT, see LICENSE.
