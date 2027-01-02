# Built-in templates

A template is a workflow that is ready to run. Mehteran has 78 of them in 10 categories. This page lists them and explains how you change, share and import a workflow.

**In the architecture:** Orchestration; a template is a file, and the engine runs it like your own workflows ([the parts](architecture.md#the-parts)). **Code:** `mehteran/templates/` (the files), `mehteran/templates.py`, `mehteran/sharing.py`, `mehteran/urlfetch.py`. **How to use it:** [Run a workflow](../use/run-a-workflow.md).

The page of a workflow in the app shows what it does, its inputs and its steps.

## The groups

The field `tier` of the file puts a template into a group. The tables below name the group.

| Group | `tier` | Meaning |
|---|---|---|
| **Start here** | `core` | 20 templates that are a good first choice |
| **Experimental** | `experimental` | 4 templates that depend on something outside Mehteran. The card shows a badge, and the page a notice |
| None | Not set | All the others |

Why the four are experimental:

- `topic-video-series` needs paid API keys of OpenAI and ElevenLabs.
- `listing-search` and `stay-search` use a [browser agent](browser-agent.md) on websites that change.
- `research-to-x-post` shares on X.

## The list

The exam templates (SAT, AP, LGS, YKS) have a category of their own. **Education** holds general study and teaching.

### Documents (`documents`)

| Id | Name | Group |
|---|---|---|
| `ask-your-documents` | Ask your documents | Start here |
| `document-comparison` | Document comparison | Start here |
| `document-consistency-check` | Document consistency check |  |
| `document-explainer` | Explain a document in plain language | Start here |
| `document-summary` | Document summary | Start here |
| `meeting-minutes-actions` | Meeting minutes and action items | Start here |
| `pdf-to-slide-outline` | Slide outline from a long document | Start here |
| `recording-to-notes` | Notes from a meeting or lecture recording | Start here |
| `requirements-review` | Requirements document review |  |

### Writing (`writing`)

| Id | Name | Group |
|---|---|---|
| `cv-and-cover-letter` | Tailored CV and cover letter | Start here |
| `cv-job-fit` | CV and job posting fit |  |
| `document-translation-glossary` | Document translation with glossary and consistency check |  |
| `email-reply-draft` | Email reply draft | Start here |
| `official-letter-writer` | Petition and formal letter writer | Start here |
| `plain-language-rewrite` | Plain-language writing | Start here |
| `product-description-seo` | Product descriptions and SEO text |  |
| `social-media-posts` | Social media posts from an article or report | Start here |
| `style-guide-review` | Editorial review against a style guide |  |
| `tone-audience-adaptation` | Tone and audience adaptation |  |
| `translation-quality-review` | Translation quality review |  |
| `writing-polish` | Writing polish | Start here |

### Business (`business`)

| Id | Name | Group |
|---|---|---|
| `business-plan-critique` | Business plan and pitch critique |  |
| `customer-feedback-insights` | Insights from customer reviews | Start here |
| `expense-anomaly-review` | Invoice and expense anomaly notes |  |
| `financial-period-comparison` | Two-period financial comparison |  |
| `financial-report-analysis` | Financial report analysis |  |
| `job-posting-writer` | Job posting writer |  |
| `proposal-from-brief` | Proposal from a client brief | Start here |
| `receipts-to-expense-table` | Expense table from receipts and invoices | Start here |
| `request-triage` | Request and complaint triage |  |
| `review-reply-drafts` | Replies to customer reviews |  |
| `rfp-compliance-matrix` | RFP compliance matrix |  |
| `weekly-report-from-notes` | Weekly report from notes |  |

### Education (`education`)

| Id | Name | Group |
|---|---|---|
| `answer-key-verification` | Answer key verification |  |
| `differentiated-worksheet` | Differentiated worksheet |  |
| `essay-rubric-grader` | Essay grading with your rubric |  |
| `exam-from-lecture-notes` | A/B exam from lecture notes |  |
| `flashcards` | Flashcards (Anki) | Start here |
| `lesson-plan` | Lesson plan |  |
| `mistake-explainer` | Missed-question explainer |  |
| `parent-letter` | Letter to parents |  |
| `question-variants-from-references` | New question variants from reference questions |  |
| `report-card-comments` | Report card comments |  |
| `scenario-generator` | Scenario, case and word-problem generator |  |
| `study-guide-questions` | Study notes and exam questions |  |
| `topic-video-series` | Social video series | Experimental |
| `weekly-study-plan` | Weekly study plan |  |

### Exams (`exams`)

| Id | Name | Group |
|---|---|---|
| `ap-frq-grader` | AP FRQ grading (double scoring) |  |
| `ap-question-generator` | AP question generator (multiple choice and free response) |  |
| `exam-practice-set` | Exam practice set (SAT, LGS, YKS) |  |
| `sat-math-solver` | SAT Math: worked solution with a double check |  |
| `sat-practice-scoring` | SAT practice test: scoring and study plan |  |

### Research (`research`)

| Id | Name | Group |
|---|---|---|
| `academic-paper-review` | Academic paper review |  |
| `grant-proposal-review` | Grant proposal review |  |
| `literature-synthesis` | Literature synthesis |  |
| `research-question-critique` | Research question and hypothesis critique |  |
| `reviewer-response-letter` | Response letter to reviewers |  |
| `thesis-chapter-feedback` | Thesis chapter feedback |  |

### Web research (`web`)

| Id | Name | Group |
|---|---|---|
| `ai-news-bulletin` | AI news bulletin |  |
| `economy-news-bulletin` | Economy news bulletin |  |
| `listing-search` | Find home or car listings | Experimental |
| `research-to-x-post` | Research and prepare an X post | Experimental |
| `stay-search` | Find a place to stay (hotel) | Experimental |

### Data (`data`)

| Id | Name | Group |
|---|---|---|
| `data-analysis-plan` | Data analysis plan and interpretation |  |
| `dataset-documentation-review` | Dataset documentation review |  |
| `spreadsheet-analysis` | Spreadsheet (CSV / Excel) analysis | Start here |
| `sql-query-writer` | SQL query from a question |  |
| `survey-response-themes` | Survey free-text themes |  |

### Legal (`legal`)

| Id | Name | Group |
|---|---|---|
| `contract-risk-review` | Contract risk review | Start here |
| `nda-review` | NDA review |  |
| `regulatory-compliance-checklist` | Regulatory compliance checklist |  |

### Software (`developers`)

| Id | Name | Group |
|---|---|---|
| `bug-report-triage` | Bug report triage |  |
| `changelog-from-commits` | Changelog from commits |  |
| `code-review` | Code review | Start here |
| `log-or-stacktrace-explainer` | Log and stack trace explainer |  |
| `pr-description` | Pull request description |  |
| `readme-from-code` | README from code |  |
| `test-cases-from-code` | Test cases from code |  |

## Old ids

Some older templates were merged into others. Their ids still work in runs, in favorites and with `mehter run`.

| Old id | Template now |
|---|---|
| `ap-mcq-from-notes`, `ap-frq-generator` | `ap-question-generator` |
| `multi-document-comparison` | `document-comparison` |
| `chapter-summaries`, `multi-length-summary` | `document-summary` |
| `client-follow-up-email` | `email-reply-draft` |
| `sat-math-practice-set`, `sat-reading-writing-practice`, `lgs-yks-practice` | `exam-practice-set` |
| `terms-plain-language` | `plain-language-rewrite` |
| `policy-gap-analysis` | `regulatory-compliance-checklist` |
| `proofreading-change-list`, `abstract-title-improvement` | `writing-polish` |

## Change a template

Nobody can change a built-in template. **Customize** makes your own copy in `templates/<id>.yaml` of the data folder. An update of Mehteran brings new versions of the built-in templates and never touches your copy.

The field `based_on: builtin:<id>@<version>` of the copy says where it comes from. To change the steps, see [Building a workflow in the app](building-workflows.md).

## Share a workflow

**⋯** → **Share** on the page of a workflow downloads `<id>.mehteran.yaml`. You can add your name as the `author`, in at most 80 characters. The file of a built-in template also gets `based_on`.

A workflow file holds no password and no key. Mehteran sends the file nowhere; you give it to others yourself.

## Import a workflow

Open **Import** on the **Workflows** tab. There are three ways:

- Choose a file, or drop a `.yaml` file on the library.
- Paste the YAML text.
- Paste a link under **From a web address** and select **Fetch**.

### The preview

Every import first shows a preview. Nothing is added and nothing runs before you select **Add to my workflows**. The preview shows:

- the steps, their prompts and the inputs
- the models, the local tools, the connections and the skills that it needs, and your own models that are missing
- whether it reads web pages
- the problems that the check found

If the id is taken, Mehteran offers another one. An import also forgets an earlier permission for [connections](step-connections.md) under this id, so the first start asks again.

### From a web address

Mehteran downloads the file directly from the address that you give.

| Rule | Value |
|---|---|
| Address | Only `https://`, also after a redirect |
| Refused addresses | This computer and the local network, as for the [address inputs](workflow-file.md) of a workflow |
| Size | At most 256 KB |
| Media types | `text/plain`, `text/yaml`, `application/yaml`, `application/x-yaml`, `application/octet-stream` |
| Refused content | HTML pages, binary files and text that is not UTF-8 |

Mehteran turns two kinds of share links into the address of the file itself:

| Link | Address that it reads |
|---|---|
| `github.com/<owner>/<repo>/blob/<ref>/<path>` | `raw.githubusercontent.com/<owner>/<repo>/<ref>/<path>` |
| `gist.github.com/<user>/<id>` | `gist.githubusercontent.com/<user>/<id>/raw` |

It refuses a Gist link with `#file-…`, which points to one of several files. Use the Raw link of that file.

## The routes

| Route | What it does |
|---|---|
| `GET /api/templates/<source>/<id>/share?author=<name>` | Gives the file to share |
| `POST /api/templates/fetch {url}` | Downloads a file and gives `{yaml}`; adds nothing |
| `POST /api/templates/preview {yaml}` | Makes the preview |
| `POST /api/templates/import {yaml, id}` | Adds the workflow |

## See also

- [Building a workflow in the app](building-workflows.md)
- [Workflow file reference](workflow-file.md)
- [Connections and skills in AI steps](step-connections.md)
