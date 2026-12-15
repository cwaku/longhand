# Detection: is this text AI-written?

For requests like "does this look AI-written?" Two rules come before everything else.

1. Artifacts are proof. Style is probability. Only leftover machine markup, placeholder text or chatbot correspondence is near-certain. Everything else is a signal to weigh.
2. Report confidence honestly. People judging by feel do little better than chance: in one 2025 study of German theses, readers recognized 57 percent of the AI texts and 64 percent of the human ones. In a 2025 preprint, readers who use LLMs heavily caught about 90 percent of AI texts and wrongly flagged about 3 percent of human ones. Readers who rarely use them did only slightly better than chance. Human writing has been drifting toward LLM style since 2024, and some writers now avoid AI tropes on purpose. A false accusation has real costs.

Automated detectors do not settle it either. They flag human text that a model has only lightly polished, so "the detector says AI" can mean "a human wrote this and ran a grammar pass". They also lose accuracy on paraphrased text and on models they were not trained on.

## Hard evidence: markup artifacts by tool

Any of these in a text is effectively proof that the named tool was involved. It does not prove the tool wrote the surrounding prose. Some people use a chatbot only to find citations.

ChatGPT and other OpenAI tools:
- `:contentReference[oaicite:N]{index=N}`, `oai_citation`
- `citeturn0search0` and variants (`turn0news0`, `turn0image0`, `turn1file0`), sometimes wrapped in private-use Unicode, sometimes as reference names like `0search12`
- JSON fragments like `({"attribution":{"attributableIndex":"X-Y"}})`
- URL parameters `utm_source=chatgpt.com` and `utm_source=openai`

Microsoft Copilot: `utm_source=copilot.com`

Gemini: `[cite: 1]`, `[cite: 3, 12, 13]`, `[span_1](start_span)` and `[span_1](end_span)`, and `<mark>` tags wrapped around pasted text (left by its "Double-check response" highlighting). Bare markers like `[1, 2]` also come from Gemini, but people write those too.

Grok: `<grok-card data-id=...>`, `grok_render_citation_card_json={...}`, `referrer=grok.com`

DeepSeek: citations in lenticular brackets with a dagger, like `【85†L261-269】`

Perplexity: `[attached_file:1]`, `[web:1]`, URLs containing `ppl-ai-file-upload`

Various tools: `:::writing{variant="document" id="12345"}` blocks, and return arrows (↩, ↩2) after footnotes. The writing block also turns up with `variant="standard"` or `variant="chat_message"`, without the leading colons, with its keywords translated, and with a closing `:::` after the text.

Markdown where it does not render is the sign Wikipedia's editors meet most in new text: asterisks for bold, `#` headings, `[text](url)` links, `---` dividers, and a whole page wrapped in a code fence.

Placeholders from any model: `[Your Name]`, `[Describe the specific section...]`, `[link to the revised article]`, `INSERT_SOURCE_URL_30`, `INSERT_WEBSITE_URL_HERE`, `SOURCE_PUBLISHER`, `PASTE_YOUTUBE_VIDEO_URL_HERE`, dates like `2025-XX-XX`, `2022-11-XX` and `2026-xx-xx`, and links to made-up pages under `example.com`

Chatbot correspondence left in the content: "Would you like me to...", "I hope this helps!", "Is there anything else...", "Here's a template for...", "here's a professional encyclopedia-style draft", advice to check or verify something before publishing or submitting, notes addressed to a reviewer, "Delete this section before submission", refusals ("As an AI language model..."), a "Subject:" line pasted into a message body

`scripts/check.py` finds most of these in a file.

## Vocabulary by era

Overused words cluster by model generation. Density is what matters: one word is noise, several together is a strong signal. The clusters also help date a text. Someone whose 2023 writing looks like 2023 model output and whose 2025 writing looks like 2025 output has probably been using a model throughout.

- 2023 to mid-2024 (GPT-4): Additionally, boasts, bolstered, crucial, delve, emphasizing, enduring, garner, intricate, interplay, key, landscape, meticulous, pivotal, underscore, tapestry, testament, valuable, vibrant
- Mid-2024 to mid-2025 (GPT-4o): align with, bolstered, crucial, emphasizing, enhance, enduring, fostering, highlighting, pivotal, showcasing, underscore, vibrant
- Mid-2025 to mid-2026 (GPT-5): emphasizing, enhance, highlighting, showcasing, plus the canned-notability cluster ("independent coverage", "profiled in", "active social media presence", labeling sources by type)
- Mid-2026 onward (GPT-6): challenge, clearer, dependable, echoed, foster, leverage, matters, multifaceted, practical, prioritize, quietly, steady, universally, with shorter sentences (the guide says 8 to 20 words) and far more periods and commas. The guide tags this entry as unreliably sourced and has no examples for it yet. Most of these are everyday words, so weigh them lightly.

Phrases date a text as well as single words do. From 2026 on: sources narrated where the fact should be ("records identify him as", "the article identified her as", "his profile lists"), claims that a subject "has shaped discussions about" some wider topic, and from mid-2026 cautions about how to read a claim ("should be treated as X rather than Y", "does not by itself establish"). The guide calls that last one close to unheard of before July 2026, so a text from before then that carries such a caution is less likely to be AI.

As of October 2026 the guide names five signs as the most common in new AI text on Wikipedia: Markdown, AI-written edit summaries, the cautions above, vague connection ("associated with"), and narrated primary sources.

The guide's combined watch list also carries "deep dive", "highlight" as a verb, and "robust".

Notes:
- "Delve" peaked in 2023 and 2024 and fell sharply in 2025. Its presence suggests older output.
- The lists keep moving. In biomedical abstracts the excess words shifted from nouns in 2023 to verbs and adjectives in 2024. During 2025 ChatGPT's default model dropped "ensure", "crucial" and "significant", while "core" and "modern" rose.
- Overuse does not spread to synonyms. Take the lists literally.
- Context matters. "Underscore" as a typographic or musical term is fine.
- Grok has its own tics: mock-scientific words (causal, empirical, correlate), "underscore" still in heavy use in 2026, and the reversed contrast "X rather than Y, prioritizing A amid B".
- Nothing written before November 30, 2022 is chatbot output. Coincidental matches exist in older human writing.

## Signs that have aged out

The guide keeps these as historical: common in older models, rare in new ones, and still useful for dating a text. Its dates are approximate.

- Statements about a knowledge cutoff (2022 to 2023), and outright refusals
- Didactic notes such as "it's important to note" (2023 to 2024)
- Brochure and press-release tone (2023 to 2025). Newer models rarely write it unless asked.
- "In summary" and "Conclusion" sections. Older and cheaper models are still in use, so these appear after 2024, only far less.
- Em dash overuse (2022 to September 2026)
- Text cut off mid-sentence at a length limit
- Access dates much older than the document
- Elegant variation, from the repetition penalty in older models

Two of these are still open questions. A 2026 study found the restated conclusion among the strongest marks of model blog posts, and another found variety inside one text to be the most consistent mark of generation. Both are in the next section.

## What measurement shows (2025 and 2026)

Structure now tells more than words do, and it is the part that survives editing.

- Structure: a 2026 comparison of company blog posts with model-written versions of the same briefs found three features leaning most strongly toward AI: a conclusion that restates the thesis, a payoff promised up front, and a summary section. Human posts sat in rare structural layouts while model posts crowded into a few. Structure alone separated the two about as well after the models reworded their own posts as before. This is one preprint, from an author at a search-marketing company, and it covers single-pass generation by five models.
- Sentence length: 2025 instruction-tuned models write sentences 15 to 30 percent longer than New York Times writers, with 9 to 30 times fewer short sentences (15 tokens or under) and a fifth as many fragments. This flipped between generations: 2023 base models wrote shorter sentences than the journalists. It may be flipping again. The guide's entry for mid-2026 models describes short sentences of even length, though on thin sourcing.
- Vocabulary inside one text: model text is more varied than human text, and that is the most consistent mark of generation across models and genres. Across many texts the reverse holds, because models keep returning to the same favorites. Older studies that call AI text "less diverse" measured across texts or used 2023 models.
- Punctuation: text generated from scratch has fewer commas, semicolons and parentheses than journalism and overuses "and". Text that a model has rewritten gains punctuation. Both findings hold. They describe different tasks.
- Words: rarer and longer words, more scientific-sounding vocabulary, and more nouns built from verbs. This signal is fading as the labs train it out.
- Grammar: instruction-tuned models use participle clauses two to five times as often as people and nominalizations up to twice as often. Their prose is dense and noun-heavy.
- Small words: model text carries fewer pronouns and more adjectives than human text on the same topic.
- Stance: model-written essays stay neutral far more often than human ones.
- Narrative: when frontier models rewrite personal accounts, event detail and explicit causal links ("because", "so") fall, and distance and abstraction rise. Telling the model to preserve the voice shrinks the change by about a third and does not reverse it.
- Openings: one newspaper analysis of 47,000 chats found the model opening with agreement about ten times as often as with disagreement.
- Dashes: no longer a reliable tell, and the guide now lists em dash overuse as historical (2022 to September 2026). In a July 2026 measurement only Claude used more em dashes than professional writers. ChatGPT used fewer than people do, and its 5.1 release suppresses them. The guide adds, without a citation, that the newest models avoid dashes so completely that their punctuation has narrowed to commas and periods, which it counts as a sign in itself.

## Human writing is moving too

- Words that models favor (delve, meticulous, boast) rose in unscripted podcast speech after ChatGPT launched.
- By one 2026 estimate, most new biomedical papers show signs of model-assisted wording.
- Edited news prose held steady on grammatical and lexical diversity from 2023 to 2025.
- The drift runs one way. The guide notes that model output is not getting closer to human writing.

People who read and use these tools pick up their habits. Treat a single word as very weak evidence, and lean on structure and artifacts.

## Differences between models

Each model and version writes its own way, so a habit of one is not evidence about another. The guide's comparisons below come from models of 2024 and early 2025 (GPT-4o, Grok Beta, Gemini 1.5 Pro, Claude 3.5 Sonnet) and may not hold for current ones.

- ChatGPT and Grok lean on "broader context" framing more than Gemini and Claude do.
- Gemini and Claude tend to be more concise. Grok runs very long.
- Gemini and Claude usually produce straight quotes. ChatGPT and DeepSeek default to curly ones.
- ChatGPT has been the most common source of AI text on Wikipedia.

## Citation red flags

- Several dead links in a new document that are also missing from web archives, which suggests they never existed
- DOIs that resolve to unrelated papers, and ISBNs that fail their checksum
- Book citations with no page numbers, or page numbers that do not check out. A common case is a general book cited for a specific claim it does not make.
- Real sources cited for claims they do not support
- References declared and never used, or used and never defined
- Access dates that are oddly old next to the document's date. Newer chatbots seldom do this, and copied citations can look the same.
- Quoting the wording of a guideline ("significant, independent, secondary coverage") in place of what the sources say

## Structural and behavioral signals

- A rigid outline that ends in "Challenges" and "Future prospects" sections
- A sudden, unexplained change in a person's style, above all when their older writing predates late 2022. The reverse holds too: a steady style across both periods argues against AI.
- A mismatch between the writer's evident background and the variety of English used. Many models default to American English.
- Long, formal, first-person accounts of an edit ("Revised X to ensure neutrality while preserving Y") where a person would write "fixed typo"
- Whether the writer can explain their own choices. Someone who produces the correct link and explains the mix-up as a typo probably made a human error.

## Counter-signals: what points to a human

Experienced readers treat these as marks of human writing: real, specific names and products; odd or sensory adjectives a model would not pick; quotes that had to be worked into the sentence and do not make a neat point; small errors; filler words (just, very, really); an ending that stops abruptly; ordinary wordy constructions ("in order to", "the fact that"); plain is and has; the plain verb where a stiffer one exists (wrote, used, tried, moved, died).

Measurement adds three: short sentences and fragments inside paragraphs, events told in order with their causes, and a structure that is unusual for the genre.

Contractions and first person no longer count either way. Current chat models use both freely.

## Ineffective indicators

These feel like tells and are not. Citing them leads to false accusations.

- Perfect grammar. Many people write cleanly.
- Mixed casual and formal registers. Common among technical writers, younger writers, neurodivergent writers and in documents with several authors.
- "Bland" or "robotic" prose as an impression, with no specific pattern to point to. Default model prose is effusive, not flat.
- Formal, academic or unusual words in general. The overused words are specific ones, and formality by itself proves nothing.
- Transition words now and then. Only a few sentence openers matter, and only in density.
- Letter conventions such as a salutation and a sign-off.
- Unsourced content. Most of it predates LLMs, and modern models do cite.
- Strange markup errors. These usually come from broken browser extensions or editor bugs.
- Correct markup. Competent formatting is normal.

## How to report

When asked to assess a text, cover these in order:

1. Hard evidence found (artifacts, placeholders, correspondence). If there is any, say near-certain and name the tool.
2. Pattern density: which patterns, how many, and whether they occur together.
3. Era fit: which vocabulary generation it matches, if any.
4. Counter-signals: human marks present, pre-2022 provenance, a consistent author history.
5. A verdict with calibrated confidence, such as "near-certain (markup artifact)", "likely (six patterns in one passage)" or "inconclusive (two weak signals; a formal register is not evidence)". Never assert AI authorship from style alone.
