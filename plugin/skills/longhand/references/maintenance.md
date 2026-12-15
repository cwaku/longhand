# Keeping Longhand current

The patterns in this skill come from two living sources, and model habits shift with every release. This file records what the skill was last checked against and how to check again.

## Sync record

- Skill version: 4.2.0
- Last check of the two living sources: 2026-12-13
- Wikipedia "Signs of AI writing": read on 2026-12-13 at revision 1391119908 (saved 2026-12-12). This was the first direct read of the page since the skill was built on the August 2026 revision. The raw text was fetched with curl from Claude Code. Read in full: the lead, the caveats, the three new subsections on notability, vocabulary, disclaimers, differences between models, signs of human writing, ineffective indicators and historical indicators. In the other content and language sections, every prose line added since the 2026-10-03 revision was read and every watch list was compared with that revision. The sections about edit summaries and Wikipedia's own processes were checked through their headings and watch lists only.
- The page shrank from about 221 KB on 2026-10-03 to about 189 KB, because its Style and Markup sections moved to subpages. Both were checked: `/Style` at revision 1385890225 (2026-11-15) and `/Markup` at revision 1390674660 (2026-12-10).
- Wikipedia revision ID: 1391119908. The next check can diff from it (step 2 below).
- Upstream skill, blader/humanizer, which Longhand started from: ideas merged from version 5.0.0 on 2026-12-13. It was at 3.1.0 at the check before. Three upstream changes were not taken, because the house rules say otherwise: adding facts the draft does not contain (4.0.0), keeping en dashes in number ranges (4.1.0), and keeping dashes the writer used on purpose (5.0.0). One more was not taken as a choice: upstream now returns a rewrite with no note, and this skill still says what it cut or could not verify. The maintainer can reverse any of the four.
- Research: a first pass on 2026-10-04 went into 4.0.0. A study-by-study review of measured differences between human and model prose, finished on 2026-10-05, led to 4.1.0. No new research pass was made for 4.2.0. See Sources.

What each version changed is in `CHANGELOG.md`, in the Longhand repository.

Recheck around January 2027:

- Whether newer GPT, Claude and Gemini releases still produce the restated conclusion and the promised payoff.
- Whether the SlopShape and SlopBench preprints have been revised or published. SlopShape's headline figures already changed once between versions.
- Whether anyone has tested banned style-word lists in prompts directly. As of this version no such study exists.
- Whether "core" and "modern" fade the way "delve" did.
- Claude-specific measurements. Almost none exist yet.
- Whether Wikipedia's vocabulary entry for mid-2026 models gains sources and examples, and whether anyone measures its claim that the newest models write short, even sentences with little punctuation past commas and periods. If that holds, the short-sentence advice in SKILL.md needs a second look.

## When to check

- Whenever the user asks whether the skill is current, or asks to check the guide.
- Otherwise about every 60 days. The date in SKILL.md under "Keeping this skill current" is the trigger: when it is more than 60 days old and the user makes an explicit humanize or detection request, mention it once, in one line.

## How to check

1. Upstream skill. This works from a sandbox with GitHub access:

   ```bash
   curl -s https://raw.githubusercontent.com/blader/humanizer/main/SKILL.md | head -12
   ```

   Compare `metadata.version` with the version in the sync record. If it has moved, read the whole file and note new or changed patterns.

2. Wikipedia guide. The page is https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing

   Try to fetch it. From Claude Code, curl with a plain User-Agent worked on 2026-12-13:

   ```bash
   UA='skill-sync-check/1.0'
   PAGE='https://en.wikipedia.org/w/index.php?title=Wikipedia:Signs_of_AI_writing'
   curl -s -A "$UA" "$PAGE&action=raw" -o now.txt
   curl -s -A "$UA" "$PAGE&action=raw&oldid=REVISION_ID" -o last.txt
   diff last.txt now.txt | less
   curl -s -A "$UA" 'https://en.wikipedia.org/w/api.php?action=query&prop=revisions&titles=Wikipedia:Signs_of_AI_writing&rvlimit=1&rvprop=ids|timestamp&format=json'
   ```

   The last command prints the current revision ID. Since late 2026 the page keeps its formatting signs and its markup artifacts on two subpages, `Wikipedia:Signs_of_AI_writing/Style` and `Wikipedia:Signs_of_AI_writing/Markup`. Fetch and diff those the same way.

   If the fetch works, read what changed, and the whole page if the diff is large. If it is refused (claude.ai's fetch tool refused Wikipedia on 2026-10-04), ask the user for one of these, in order of preference:

   - The diff since the last check. With a recorded revision ID, this URL shows everything that changed: `https://en.wikipedia.org/w/index.php?title=Wikipedia:Signs_of_AI_writing&diff=cur&oldid=REVISION_ID`. Without one, the page's "View history" tab lets the user select the newest revision and the one closest to the last check date, then compare them. The user pastes the diff or saves it as a PDF and uploads it.
   - The raw page text, from `https://en.wikipedia.org/w/index.php?title=Wikipedia:Signs_of_AI_writing&action=raw`, pasted or uploaded as a file.
   - Failing both, search the web for excerpts of the sections that change most: the vocabulary lists by era, the dash section, signs of human writing, ineffective indicators, and markup artifacts. Say plainly that this is a spot check and not a full comparison.

   If you could not get the current revision ID yourself, ask the user for it. It is the number after `oldid=` in the page's "Permanent link". Record it in the sync record, with the two subpage IDs, so the next check can diff from them.

3. What to look for:

   - New sections or patterns
   - Changes to the word lists and the era table
   - Changed claims about dashes, quotes and differences between models
   - New markup artifacts or new tools
   - Additions to "Signs of human writing" and "Ineffective indicators"
   - Anything this skill states that the page has dropped or reversed

4. Apply the changes:

   - New or changed patterns go in `references/patterns.md`. Keep every After limited to facts in its Before.
   - Detection material goes in `references/detection.md`.
   - Update the short lists in SKILL.md only for patterns strong enough to matter while drafting.
   - House rules do not change because a source changed. Only the maintainer changes those.
   - Write in the skill's own voice, and confirm no dash crept in:

     ```bash
     python3 scripts/check.py --only dashes SKILL.md references/*.md
     ```

5. Record and ship:

   - Update the sync record above and the date line in SKILL.md.
   - Bump the version: patch for word-list changes, minor for new patterns, major for a change in how the skill works. `CONTRIBUTING.md` in the repository lists the places that hold it, and a test checks that they agree.
   - Add an entry to `CHANGELOG.md`.
   - Change the files in a clone of the repository, never in an installed copy. An update replaces the installed copy.
   - Tell the user in a few lines what changed and what did not.

## Voice samples

A few real samples of someone's own writing do more for style than any rule in this skill. In tests of style imitation, models that almost never matched an author from a description matched nearly always once they had a handful of that author's texts, and the gain levelled off at four or five samples.

The skill ships without samples, because they would be one person's voice. To use your own:

1. Collect four or five pieces for each kind of text you write often (commit messages, review comments, work email, docs, coursework), exactly as written, typos included. They must be your own work, written without model help. Anything a model polished defeats the purpose.
2. Keep them in a file outside the plugin, because a plugin update replaces the plugin's folder. Name that file in your CLAUDE.md as your writing samples.
3. Samples set the voice. They never override the house rules or the sourcing rule, and no fact or phrase is copied from a sample into new writing.

## Sources

Pattern sources:

- Wikipedia, "Signs of AI writing", maintained by WikiProject AI Cleanup. Text under CC BY-SA 4.0. https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing
- blader/humanizer, the upstream skill, MIT license. https://github.com/blader/humanizer. Its `CHANGELOG.md` lists what each version changed.

Research behind "What to aim for" and the detection notes:

- The Economist, "How to spot AI writing", 30 July 2026. Compared its own articles with rewrites by four models: thin punctuation, long uniform sentences, overuse of "and", rarer and longer words, nominalizations, and only Claude above the human rate for em dashes. https://www.economist.com/culture/2026/07/30/how-to-spot-ai-writing (summarized at https://www.fastcompany.com/91584243/how-to-identify-ai-generated-writing-viral-report-has-surprising-new-clues-economist)
- Reinhart and others, "Do LLMs write like humans? Variation in grammatical and rhetorical styles", PNAS, 2025. Participle clauses at two to five times the human rate, nominalizations at 1.5 to 2 times, and a dense noun-heavy style that does not adapt to genre. https://www.pnas.org/doi/10.1073/pnas.2422455122
- Abdulhai, White and others, "How LLMs Distort Our Written Language", arXiv 2603.18161, March 2026. Model edits of human essays shift them a long way in one shared direction even under "minimal edit" prompts, cut pronouns by 40 to 60 percent, add adjectives, and push essays toward a neutral stance. https://arxiv.org/pdf/2603.18161
- "People who frequently use ChatGPT for writing tasks are accurate and robust detectors of AI-generated text", arXiv 2501.15654. What expert readers notice: stock vocabulary, predictable sentence shapes, tidy optimistic conclusions, and on the human side real names, small errors, filler words and abrupt endings. https://arxiv.org/pdf/2501.15654
- Saha and Feizi, "Almost AI, Almost Human: The Challenge of Detecting AI-Polished Writing", Findings of ACL 2025. Detectors flag human text after even minimal model polishing. https://arxiv.org/pdf/2502.15666
- "Can AI-Generated Persuasion Be Detected? Persuaficial Benchmark and AI vs. Human Linguistic Differences", arXiv 2601.04925. Human persuasive text repeats words more and carries more function words. https://arxiv.org/pdf/2601.04925

Craft and prompting:

- Paul Graham, "Write Like You Talk". The test of saying it to a friend, and replacing a draft that cannot be fixed sentence by sentence with what you would say out loud. https://paulgraham.com/talk.html
- Anthropic, prompting best practices for Claude: say what to do instead of what not to do, and match the style of the prompt to the output you want. That is why this skill leads with what to aim for and is written in the voice it asks for. https://docs.claude.com/en/docs/build-with-claude/prompt-engineering/overview

Added in 4.1.0, from the October 2026 research review. Gude, SlopShape and van Nuenen were re-read on 2026-10-05. The rest are cited as the review reported them.

- Gude and others, "More Aligned, Less Diverse? Analyzing the Grammar and Lexicon of Two Generations of LLMs", ACL 2026 (arXiv 2605.06030). News text only. Source for sentence length, short sentences and fragments.
- Madler, "SlopShape: Identifying AI-Generated Commercial Web Content", arXiv 2609.15369, September 2026. One author, at a search-marketing company. Structure-only detection at 97.0 macro-F1, 96.1 after each model reworded its own posts (an earlier version of the paper reported 98.0 and 98.1). Scoped to single-pass generation by five models.
- van Nuenen, "Voice Under Revision: Large Language Models and the Normalization of Personal Narrative", arXiv 2604.22142, April 2026. Preprint. 300 narratives rewritten by GPT-5.4, Claude Sonnet 4.6 and Gemini 3.1 Pro. Source for the loss of events and causal links, and for voice-preserving prompts reducing the change without reversing it.
- Shan, Lee and Hao, "AI Writers Have a Consistent Stylometric Footprint, but AI Editors Do Not", arXiv 2608.27855, August 2026. Preprint. Source for within-text lexical diversity as the consistent mark of generation, and for light editing leaving a smaller mark.
- Shaib and others, "Detection and Measurement of Syntactic Templates in Generated Text", EMNLP 2024. Models reuse sentence templates from their training data.
- Jiang and others, "Artificial Hivemind: The Open-Ended Homogeneity of Language Models (and Beyond)", NeurIPS 2025. Different models give similar answers to open questions.
- Chakrabarty, Laban and Wu, "Can AI writing be salvaged?", CHI 2025, and "AI-Slop to AI-Polish?", arXiv 2504.07532. What professional writers fix in model drafts, including unnecessary exposition, and the limits of editing pipelines.
- Kobak and others, "Delving into LLM-assisted writing in biomedical publications through excess vocabulary", Science Advances, 2025, and Holzwarth and others, arXiv 2608.10715. How the overused words shift year to year.
- Yakura and others, "Empirical evidence of Large Language Model's influence on human spoken communication", arXiv 2409.01754. Model-favored words rising in human speech.
- The Washington Post, analyses of ChatGPT conversations, November 2025. Journalism with a stated method. The Post has a content partnership with OpenAI.
- Jemama and Kumar, arXiv 2509.24930, and Wang and others, "Catch Me If You Can? Not Yet", EMNLP Findings 2025 (arXiv 2509.14543). Writing samples beat style descriptions, and the gain levels off at four or five.
- Castricato and others, arXiv 2402.07896, and Mann and others, arXiv 2511.12381. "Do not mention X" can backfire. Tested on topics and single tokens, not style words.
- Van Koevering and Field, "It's How You Ask", arXiv 2608.13328. The register of a prompt leaks into the output, weakly.
- tropes.fyi. A practitioner catalog with no data behind it. Source for the items marked "from practitioner catalogs only".

Added in 4.2.0. None of these was read for the check. Each is cited as the source that points to it describes it.

- El Attar, Dönmez and Maurer, "A Systematic Analysis of Linguistic Features in AI-Generated English Text Detection Across Domains and Models", arXiv 2606.04177, June 2026, and Rallapalli and others, "Interpretable Stylistic Variation in Human and LLM Writing Across Genres, Models, and Decoding Strategies", Findings of EMNLP 2026. The upstream skill cites both for how much the signals vary by model and genre. Titles checked on 2026-12-13.
- Fiedler and Döpke, "Do humans identify AI-generated text better than machines? Evidence based on excerpts from German theses", International Review of Economics Education, 2025. Wikipedia's guide cites it for the 57 and 64 percent recognition rates in `detection.md`.
