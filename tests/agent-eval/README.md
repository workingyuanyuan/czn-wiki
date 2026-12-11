# Agent test

Checks whether an agent with only a fetch tool answers questions about the game better from this site than from the official site and guide sites.

## Files

| File | Role |
| --- | --- |
| `questions.json` | The questions with the expected answer, the qualifier that is easy to miss, and the page that holds them. Written by the author of the site from the client data at the pinned commit and the official notices, and checked against the records |
| `fetch.mjs` | The fetch tool given to the agent. Modelled on the MCP reference Fetch server: main-article extraction, Markdown output, 5,000 characters per call, `start_index` to continue. Every call is logged to `runs/<run>.log` |
| `results/<date>/` | Answers and fetch logs of each recorded run |

## How to run

1. Build the site with a local address and serve it:

```
SITE_URL=http://127.0.0.1:4410/dna-wiki pnpm build
pnpm preview
```

2. Give a fresh agent the questions (without the expected answers), the fetch command below as its only source, a start URL, and a budget of 3 fetches per question.

```
node tests/agent-eval/fetch.mjs --run <run-name> --q <question-id> <url> [start_index]
```

Start URL for this site: `http://127.0.0.1:4410/dna-wiki/` (another port works when 4410 is taken: build and serve with the same one). Start URLs for the baseline: `https://duetnightabyss.dna-panstudio.com/en/index.html` and `https://store.steampowered.com/news/app/3950020/`.

3. Score each answer against `questions.json`: pass needs the answer and the qualifier; partial is one of the two or an unverified inference; fail is a wrong or missing answer.

4. Run `pnpm verify` afterwards so that `dist/` carries the public address again.

## Search test

Checks whether an agent that starts from a question, with no URL, finds this site. It runs on the live site once its pages are indexed. It is a record, not a gate for publishing.

1. Give a fresh agent the questions from `questions.json` (without the expected answers, and without this site's name or address), a web search tool, and the fetch command above as its only way to read a page. No start URL.
2. Record the search tool, the queries the agent made and its answers. The fetch log holds the URLs it read.
3. Score each question: pass needs a page of this site among the pages read, and the answer with its qualifier. Record "not found" when no page of this site was read.
4. For each miss, find the cause: the page is not indexed (sitemap, links, `robots.txt`); it is indexed but not chosen (the question's words are not in its title or headings, it has nothing the source lacks, nothing links to the site); or it was read and the qualifier was lost.

## Results

### 2026-12-10

| Run | Pass | Partial | Fail | Fetches (from the log) |
| --- | --- | --- | --- | --- |
| Original sources, start URLs the official site and the Steam news | 0 | 4 (q01, q02, q08, q10) | 7 | 15; q04 went over the budget |
| This site, first run | 9 | 2 (q10, q11) | 0 | 10 |
| This site, after the fix below | 10 | 1 (q11) | 0 | 8 |

Per question, after the fix: q01–q10 pass; q11 partial.

What the reader of the original sources ran into: the official site returned 58 characters of text (it renders with JavaScript); the Steam news page returned a stub, so the reader turned to the Steam RSS feed, about 200,000 characters with the newest notes first, and spent its budget on it without reaching the 1.1 and 1.2 notes; Fandom answered 403; Wikipedia gave the launch and the gacha model but no character list, and gave the Steam release only as planned for 2025-12-23 and delayed. Nothing it read gave Japanese or Korean names or voice actors.

Misses on this site and their causes:

- First run, q10 and q11: the reader never opened a Japanese or Korean page. It answered from the English pages and made up the Japanese name of the Secret Letter and Korean spellings of four names. The visible language picker is not in the extracted text, and the hidden note gave no link to the same page in the other languages. Fixed: the hidden note now lists the page's address in each other language.
- First run: the reader tried `/versions/`, which does not exist, because `llms.txt` described the site as covering "versions". Fixed: the summary in each language now says the version that added each character.
- After the fix, q11: the reader answered from the English list and the Korean names it found in `llms.txt`, and did not fetch the Korean list, which its budget allowed. It gave Tabethe without a Korean name and wrote the weapon types in its own Korean words. All four characters, Kezhou included, were right.

Limits of this result:

- One reader model (Claude Sonnet, as a subagent), one run of the original sources and two runs of the site, each by a fresh reader.
- The questions and the expected answers were written by the author of the site, from the official notices and the client data, and checked against `records/released.json`.
- The site was served locally, built with `SITE_URL=http://127.0.0.1:4410/dna-wiki`.
- The start URL was the English home page for every question, the Chinese, Japanese and Korean ones included.

Answers and fetch logs: `results/2026-12-10/`.
