# job-fit-pro

Agent Skills that check job fit for any field and level, India first. Private while in development.

Status: `job-fit-check` (with candidate profile intake) and `resume-check` drafted. Planned: profile-audit, company-research, interview-prep, resume-rewrite.

## Develop
    python3 -m unittest discover -s tests -v
    python3 build/build.py      # creates dist/job-fit-check.zip

Rubrics are generated per user (`rubrics/_builder.md`) and are not expert reviewed.
Licence: MIT (see LICENSE).
