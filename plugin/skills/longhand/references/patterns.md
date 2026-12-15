# Pattern catalog

Read this when editing someone's text, when judging whether text is AI-written, or when your own draft keeps sounding off. While writing, the short list in SKILL.md is enough.

Four rules for using it:

1. Every After below uses only facts that are in its Before. When a fix seems to need a new fact, cut the sentence or ask for the fact. Never supply one.
2. A tell counts in proportion to how rarely a careful writer would do it on purpose. Section A is strong enough to act on a single sighting. Entries marked "weak alone" need company from other tells in the same passage. A few items say "from practitioner catalogs only": working editors report them, but nobody has measured them. Treat those as weak alone too.
3. Word habits change with every model release. The structural habits in sections A and B persist, which is why they come first.
4. The catalog was built from English text. Do not carry its word lists into another language.

## Contents

- A. Staging instead of saying (1 to 5)
- B. Rhythm by rule (6 to 13)
- C. Inflation and borrowed authority (14 to 23)
- D. Formatting by rule (24 to 29)
- E. Leftovers from the chat and the draft (30 to 34)
- F. Writing for the wrong reader (35 to 36)
- G. Older-model leftovers
- H. Not tells: human habits to leave alone

## A. Staging instead of saying

The sentence signals importance instead of adding a fact. These are the strongest and most frequent tells in current model prose.

### 1. Not X but Y

Watch for: not X but Y; not just, not only or not merely X, but Y; it's not X, it's Y; "X rather than Y" used as a formula; less X, more Y; "rather than simply"; the contrast split over two sentences ("This doesn't mean X. It means Y."); a clipped negative tail ("no guessing", "no fluff"); rows of negatives ("No redirect. No merge. Just delete.").

The negative half names something nobody claimed, so the positive half sounds bigger. State the positive half. Keep a contrast only when the reader really holds the belief being corrected, or when both halves carry information.

Before:
> This isn't just a caching bug; it's a design problem. The cache and the database both think they own the session state.

After:
> The cache and the database both think they own the session state. That is a design problem.

Keep (a real correction):
> The outage didn't start in the database. It started in the load balancer.

### 2. One-line closers and dramatic fragments

Watch for: a one-sentence paragraph that restates the paragraph before it; "That's the real win."; "That distinction matters."; "Read that again."; "Let that sink in."; a sentence after an example that names what it showed ("The message was clear:"); a row of fragments ("No tests. No docs. No owner."); one word in capitals or split by periods for emphasis; a stack of one-line paragraphs; a question the writer answers at once ("The result? Chaos."); a colon before a reveal; a closing "Overall" or "Ultimately" verdict that repeats the paragraph; one event stretched into a row of tiny sentences with a payoff line.

The line asks the reader to pause on a claim without adding to it. Cut it. A short sentence earns its place when it carries a new fact. Merge a row of fragments into one sentence with a claim in it. When the fragments only count repetitions, put the count back with the action. When you cut a closing lesson, stop there. Do not write a new one to fill the gap.

Before:
> We moved the retries into the client. Latency dropped by a third.
>
> That's the real win.

After:
> We moved the retries into the client, and latency dropped by a third.

Before (drumroll):
> We turned on the cache. The result? Latency dropped by a third.

After:
> We turned on the cache and latency dropped by a third.

Before (stretched event):
> The build failed. Then it failed again. And again. All before lunch.

After:
> The build failed three times before lunch.

### 3. Sayings that sound deep

Watch for: the real question is, at its core, at the end of the day, what really matters, fundamentally, the heart of the matter, the deeper issue, the currency of, the architecture of, X is the language of Y, X is the new Y, X becomes a trap, X is a mirror. Also, from practitioner catalogs only: a coined label for a problem ("the velocity trap", "the supervision paradox"), one metaphor repeated through a piece, a stack of historical analogies ("like electricity, like the internet"), and a casual word put in quotation marks to sound relatable.

An ordinary point is dressed as a hidden truth, or a plain problem is given a brand name. Say the ordinary point. One figure of speech at most, used once.

Before:
> At its core, monitoring is the language of trust between teams.

After:
> Teams trust each other's services more when they can see how those services are doing.

Before (coined label):
> This is the classic velocity trap: we shipped the importer in a week and spent the next month fixing its encoding bugs.

After:
> We shipped the importer in a week and spent the next month fixing its encoding bugs.

### 4. Announcing before saying

Watch for: I'm thrilled to announce, Let's dive in, let's break this down, here's what you need to know, here's the thing, now let's look at, without further ado, it's worth noting that, and a standalone "Honestly?", "Look," or "Real talk" before a routine claim. Also a payoff promised before it is delivered ("the one thing most teams miss"), a label on your own move ("The short answer:", "The takeaway:"), and "First... Second... Finally" where the reader is not following steps. And "the part" as a stand-in: "the hard part is X" stages X, while "the part nobody tells you about" and "the part worth sharing" point at something the text never names.

The writer stages the point instead of making it. Delete the run-up and start with the content. Name the thing "the part" points to. A literal part of a whole, or a real comparison ("the slowest step"), stays. "Honestly" inside a casual sentence is ordinary speech. The tell is the standalone opener. In a 2026 comparison of blog posts, a payoff promised up front was one of the features that leaned most strongly toward AI.

Before:
> Let's dive into how connection pooling works here. Here's what you need to know: each worker keeps five connections open.

After:
> Each worker keeps five connections open.

Before (promised payoff):
> Here's the one thing most teams miss about retries: ours retries non-idempotent calls.

After:
> Our retry logic retries non-idempotent calls.

### 5. Arguing with no one

Watch for: This isn't about, I'm not saying, To be clear, Don't get me wrong, Some might say, You might think, A tempting approach would be, It would be easy to.

The text answers an objection nobody raised, or rejects an option nobody proposed. It is usually a leftover from an earlier draft. Remove the defense. If a real claim is inside it, state the claim. Keep an objection the text attributes to someone, or one a reader would actually raise.

Before:
> To be clear, I'm not saying the old job runner was bad. A tempting approach would be to patch it, but we replaced it with a queue.

After:
> We replaced the old job runner with a queue.

## B. Rhythm by rule

Shapes and punctuation applied everywhere, whether or not the meaning asks for them.

### 6. Forced threes

Ideas arrive in threes to sound complete: three adjectives, three parallel examples, three bullets, three short sentences and a moral. Check that each item is a separate idea. Merge them, keep the strongest, or let the list be two or four. Three real things stay three.

Before:
> The workshop offers innovation, inspiration, and insights. Sessions cover caching, queues, and deploys.

After:
> The workshop sessions cover caching, queues and deploys.

### 7. Repeated openings

Several sentences in a row start with the same word, because repetition was handled by rule and not by ear. Merge them or change the subject. Repetition on purpose, for effect, is fine. The same thing happens across a series: every commit starting "Refactor", every pull request starting "This PR introduces". Open each one with its own fact. It also happens a level up: several paragraphs that make the same moves in the same order (an example, an imagined benefit, a lesson), even when the words differ. Change what the paragraphs do, or merge them.

Before:
> The service reads the config. The service opens the socket. The service starts listening.

After:
> The service reads the config, opens the socket and starts listening.

### 8. Dashes

House rule: the output has no em dashes (U+2014), no en dashes (U+2013), and no double hyphens standing in for them. Replace each with a comma, a period, a colon or parentheses, or rewrite the sentence. Ranges use "to" or a plain hyphen. Leave dashes alone inside code, commands, paths, URLs and verbatim quotations.

The reason goes past the rule. A dash lets the writer skip deciding how two clauses relate, so a model reaches for it everywhere. A July 2026 measurement found Claude was the one major model still using more of them than professional writers, so this is the tell to watch in your own output.

Wikipedia's guide now files dash overuse under older models (2022 to September 2026) and says the newest ones avoid dashes altogether. It adds, without a citation, that their punctuation has narrowed to commas and periods, and that this has become a sign too. So when a dash goes, pick the mark that fits: a colon, parentheses, now and then a semicolon. A comma is not always it.

Before:
> The migration -- planned for months -- finally shipped on Friday -- and nothing broke.

After:
> The migration, planned for months, finally shipped on Friday. Nothing broke.

### 9. Stacked hedges

Watch for: could potentially, might arguably, it's possible that perhaps, in some cases it may.

One hedge where the doubt is real is honest and human. Several stacked on one claim is a model repairing an overstatement. Reduce to one. Single ordinary hedges (perhaps, probably, tends to) are human habits. Leave them. Weak alone.

Before:
> It could potentially be argued that the index might possibly help.

After:
> The index may help.

### 10. Synonym cycling

The same thing gets a new name in each sentence (the service, the system, the platform, the solution) because repetition was penalized in training. People repeat the natural word. Pick one name and keep it. Some writers were taught to avoid repetition, so this is weak alone. Wikipedia's guide now lists it under older models, which had a repetition penalty. A 2026 study still found variety inside one text to be the most consistent mark of generation (see `detection.md`), so the entry stays.

Before:
> The scheduler picks up the job. The orchestrator then retries it. The system gives up after three attempts.

After (when all three names mean the scheduler):
> The scheduler picks up the job, retries it, and gives up after three attempts.

### 11. Hyphenated pairs after the noun

Compound modifiers keep their hyphen in every position: "the report is high-quality", "the process is well-documented". Keep the hyphen before a noun and drop it after one. Weak alone.

Before:
> The docs are well-written and the API is long-lived.

After:
> The docs are well written and the API is long lived.

### 12. Passive voice and missing subjects

Hidden actors and dropped subjects: "No configuration needed." "Results are saved automatically." Name the actor when that makes the sentence clearer. Passive is fine when the actor does not matter. Weak alone.

Before:
> No configuration file needed. Results are saved automatically.

After:
> You don't need a configuration file. The tool saves results automatically.

### 13. False ranges

"From X to Y" where X and Y are not the two ends of anything. List the things.

Before:
> From database tuning to the art of code review, the course covers it all.

After:
> The course covers database tuning and code review.

## C. Inflation and borrowed authority

The fact underneath is usually sound. Keep it and remove the dressing.

### 14. Stock AI words

Watch for: Additionally (opening a sentence), align with, boasts (for "has"), bolstered, crucial, deep dive, delve, emphasizing, enduring, enhance, fostering, garner, highlight (verb), interplay, intricate, key (adjective), landscape (abstract), meticulous, pivotal, robust (as praise), showcase, tapestry (abstract), testament, underscore (verb), valuable, vibrant. Also seen: Actually (opening a sentence), quietly, meaningful, camaraderie, palpable, seamless, gated (figurative).

Wikipedia's guide lists these for models from mid-2026 on, and tags the entry as unreliably sourced: challenge, clearer, dependable, echoed, foster, leverage, matters, multifaceted, practical, prioritize, quietly, steady, universally. Most are everyday words. Only a pile of them means anything.

One of these is noise. Several together is among the strongest signals there is. The lists shift with each model generation (see `detection.md`), and a word outside them is not a tell just because it is formal. Use the plain word.

Before:
> Additionally, the refactor plays a pivotal role in enhancing the robustness of the billing landscape.

After:
> The refactor also makes billing harder to break.

### 15. Inflated significance

Watch for: stands as a testament, a pivotal moment, plays a key role, underscores its importance, reflects a broader trend, enduring legacy, sets the stage for, evolving landscape, indelible mark, forms part of the wider, the distinction matters because; has shaped the conversation about, sparked debate about, contributed to wider discussions, raising questions about; the "Despite these challenges, X continues to thrive" paragraph; "Challenges and future outlook" and "Awards and recognition" sections; send-offs such as "the future looks bright" and "a step in the right direction"; an imagined scene or a stranger's reaction that only dramatizes a result.

An ordinary fact is said to mark a shift or promise a future. Models do this even for mundane facts, sometimes right after admitting the subject is minor. Keep the fact, drop the significance, and end on the last concrete thing. A scene the writer lived through is a fact and stays. A scene made up to make a benefit feel personal goes.

Before:
> The Statistical Institute of Catalonia was officially established in 1989, marking a pivotal moment in the evolution of regional statistics in Spain.

After:
> The Statistical Institute of Catalonia was established in 1989.

Before (staged scene):
> Exports now take 11 minutes, down from 14. That's the kind of change you feel on a Friday afternoon when a customer is waiting.

After:
> Exports now take 11 minutes, down from 14.

### 16. Lessons in place of events

Watch for: this experience taught me, highlighted the importance of, was a valuable lesson in, looking back, in hindsight; a reflection, cover letter or incident note with no sequence of events in it.

When models rewrite personal accounts they cut the events and the causal links, and add distance and abstraction. People write from inside what happened: this, then this, because of that. Tell it in order with the causes. If the text holds only the lesson, the events are missing and only the writer has them.

Before:
> Leading the database migration was a transformative experience that taught me the importance of thorough testing.

After:
> (Ask what happened: what broke, when, and what they did about it. Then tell that in order. With no one to ask: "I led the database migration.")

### 17. Shallow -ing riders

Watch for: sentence-final highlighting, underscoring, emphasizing, ensuring, reflecting, symbolizing, showcasing, contributing to, fostering, enabling.

An -ing phrase is bolted onto a fact to make it sound analyzed. Models use participle clauses two to five times as often as people. End the sentence at the fact. If the rider holds a real second fact, give that fact its own sentence.

Before:
> The team added integration tests, ensuring reliability and highlighting their commitment to quality.

After:
> The team added integration tests.

### 18. Sales language

Watch for: rich, vibrant, profound, renowned, nestled, in the heart of, groundbreaking, breathtaking, stunning, must-see, must-visit, natural beauty, diverse array, commitment to, world-class, cutting-edge.

The text drifts toward ad copy or a travel brochure. Say what the thing is. Wikipedia's guide now dates this tone to 2023 through 2025 and says newer models rarely write it unless asked. Read it as a mark of older output, or of a prompt that asked for a pitch.

Before:
> Nestled in the heart of the monorepo, the auth package boasts a rich set of cutting-edge features.

After:
> The auth package is part of the monorepo.

### 19. Borrowed authority

Watch for: experts argue, observers note, industry reports, studies show (with no study named), several sources; featured in or profiled by a list of outlets; trade publications, independent coverage; maintains an active social media presence, a strong digital presence; records identify her as, the article identified him as, was quoted by, is listed in, his profile lists.

A vague authority props up a claim, or a list of outlets props up a person. Newer models also pin a stock judgment on a named source whether or not the source said it, so a real name does not clear the sentence. If the text gives the source and what it said, use that. Otherwise cut the claim. A missing citation by itself is not a tell. Most writing is unsourced.

Models from 2026 on also narrate the source where the fact should be: "the article identified him as", "his profile lists". State the fact and let the citation name the source. Keep the attribution when the claim is disputed, or when who said it is the point.

Before:
> Experts agree the framework is widely regarded as a leading choice. It has been featured in several major publications.

After:
> (Cut both sentences. Nothing here can be checked. Ask which source said what.)

Before (narrated source):
> A 2023 Reuters article identified her as the union's lead attorney and reported that she expected to file suit.

After:
> In 2023 she was the union's lead attorney and expected to file suit (Reuters).

### 20. Vague connection

Watch for: associated with, linked to, tied to, connected with, involved in.

The text says two things are related without saying how. Name the relationship if the source gives it. If it does not, keep the vague wording. Do not invent a role.

Before:
> She is associated with the payments team, which she founded and leads.

After:
> She founded and leads the payments team.

### 21. Avoiding is, are and has

Watch for: serves as, stands as, functions as, acts as, represents; boasts, features, offers, maintains.

Before:
> Gallery 825 serves as LAAA's exhibition space and features four separate galleries.

After:
> Gallery 825 is LAAA's exhibition space. It has four galleries.

### 22. Definitional openings

"[Topic] refers to..." for something that is not a term. Describe the thing.

Before:
> Catchment area (health) refers to the geographic area from which a health facility draws its patients.

After:
> A health facility's catchment area is the area its patients come from.

### 23. Balance in place of a position

Watch for: both approaches have their merits, on the other hand, there are trade-offs to consider, ultimately it depends on your needs, with no recommendation after them.

Models lay out both sides and stop. Essays written with heavy model help end up neutral far more often than essays people write alone. A small hedge on a real doubt is human. A survey with no view is the tell. If the writer has a view, lead with it and give the reason. "It depends" is an answer only when it says on what.

Before:
> Both approaches have their merits. Polling is simpler, while webhooks are more efficient. Ultimately, the right choice depends on your specific needs.

After:
> Polling is simpler. Webhooks are more efficient. (Then ask the writer which one they would pick, and lead with that.)

## D. Formatting by rule

Templates and editors also produce clean formatting. The tell is decoration applied to every item.

### 24. Stock sections

The same layout on every piece, whatever its size: context, overview, details, summary, next steps. A summary section that repeats the body. Headings on a three-line change. In the one study that measured it, layout was the strongest mark of model-written blog posts, and rewording did not remove it. Decide which parts this piece needs and drop the rest. Keep a template where it is the contract: an API reference, a required form, an issue template the team enforces.

Before:
> ## Summary
> This PR updates the queue limit.
> ## Changes
> - Raised the `mailers` queue limit from 10 to 25
> ## Testing
> N/A

After:
> Raises the `mailers` queue limit from 10 to 25.

### 25. Bold as decoration, and labeled lists

Bold on every key phrase. Bullets that each open with a bold label and a colon. Remove the bold. Turn a labeled list into sentences when the labels carry nothing of their own.

Before:
> - **Speed:** Builds are faster.
> - **Safety:** Rollbacks are automatic.

After:
> Builds are faster, and rollbacks are automatic.

### 26. Decorative headings

Title Case On Every Word. Emoji or arrows as decoration. A horizontal rule between every section. A heading written for effect ("The decision, on one screen") in place of one that names its contents. A top heading that repeats the title. A heading with nothing under it but more headings. Use sentence case and plain names.

### 27. Small tables

A two-row table for facts that fit in a sentence. Write the sentence.

### 28. Markdown in the wrong place

`##` headings, `**bold**`, code fences or `---` rules pasted into places that do not render Markdown: email, plain-text fields, commit messages, wikis. Match the destination.

### 29. Curly quotes

Curly quotes and apostrophes mixed with straight ones. Many editors curl them automatically, so this is weak alone. Make them consistent with the destination.

## E. Leftovers from the chat and the draft

Remove these outright. Nothing here needs rewriting.

### 30. Chatbot residue

Watch for: Great question!, Good catch!, You're absolutely right, You're right to flag this, Certainly!, Of course!, Here is a..., I hope this helps, Let me know if..., Would you like me to..., Want me to...?, Is there anything else...?, a more detailed breakdown, advice to check or verify something before publishing or submitting, a "Subject:" line pasted into the body.

A greeting, praise, offer or sign-off left in text that should stand alone. It is the surest tell in this catalog and the easiest to miss when it wraps real content. Delete the wrapper and keep the content. A reply opens with the answer or the news. A real request in a real message stays: "Let me know by noon if you can cover the shift" is older than chatbots. One newspaper analysis of 47,000 chats found the model opening with agreement about ten times as often as with disagreement.

Before:
> Great question! The deploy failed because the migration timed out. I hope this helps! Let me know if you'd like more detail.

After:
> The deploy failed because the migration timed out.

### 31. Disclaimers, cautions and guesses

Watch for: while specific details are limited, not widely documented, based on available information, in the provided sources, maintains a low profile, likely (grew up, studied, was founded). From mid-2026 on: should be treated as X rather than Y, does not by itself establish, should be distinguished from, should not be confused with.

Two forms. In the older one (2024 and 2025) the text admits it has no source and then guesses anyway. Say what is not known, or cut the sentence. Never keep the guess.

In the newer one the text tells the reader how to take a claim: this is a tradition and not a finding, this does not prove that. Wikipedia's guide calls it close to unheard of before mid-2026 and common since. Say what the source says and stop. Keep a caution only when the reader would otherwise draw the wrong conclusion. "Should not be confused with" is the weakest of these: people write it too.

Before:
> While specific details about the company's founding are not widely documented, it was likely established in the 1990s.

After:
> (Cut it, or write: "I could not find the founding date.")

Before (caution about how to read a claim):
> The vendor's page describes the tool as being in testing. This should be treated as a self-description rather than as independent validation, and it does not by itself establish that the tool works.

After:
> The vendor's page says the tool is in testing.

### 32. Heading repeated in the first sentence

A heading followed by a one-line paragraph that restates it before the real content starts. Delete the line.

### 33. Writing about the document

Watch for: what the text replaced ("this was added to replace"); how it was put together ("compiled from", "generated from"); what the reader can already see ("the table below compares", "this section is organized by"); and reports on the edit itself ("revised for clarity while preserving the original meaning", "ensuring compliance with the style guide").

Describe the subject, not the document. Mention an earlier version only in changelogs and migration notes. In commit messages and PR descriptions, say what changed and why, briefly. A person writes "fixed typo". A model describes its own virtue.

Before:
> Revised the intro for clarity and compliance with the style guide, removing promotional wording while preserving the original meaning and technical details.

After:
> Removed promotional wording from the intro. Content unchanged.

### 34. Summaries and recaps

"In summary", "In conclusion", "Overall", and any closing paragraph that repeats the piece. The reader just read it. End on the last real point. Wikipedia's guide now files "In summary" sections under older models. A 2026 comparison of blog posts still found the restated conclusion among the strongest marks of model text, so in longer pieces the habit is not gone.

## F. Writing for the wrong reader

A model writes for a reader who shares no context, because that fits the widest range of cases. A reply in a thread has a reader who already knows the background.

### 35. Re-explaining what the reader knows

Watch for: a reply that restates the problem, walks through the diagnosis and lays out the evidence before it reaches the decision, with the answer in the last line.

Each sentence reads fine alone, so this survives sentence-level cleanup. Lead with the decision. Keep only the reasoning that would change whether the reader agrees, which is usually one fact they lack. Act on this when you can see the surrounding conversation or the text is plainly a reply. If you cannot tell, ask.

Before:
> Thanks for flagging this. As you noted, the workflow references the shared repo at main rather than a pinned commit. This means any upstream change would run in our CI, and since the workflow forwards secrets, that creates supply chain risk. After reviewing the options, I'd recommend pinning to a full commit SHA.

After:
> Agreed, we should pin it to a full commit SHA. The workflow forwards secrets.

### 36. Teaching the expert

Watch for: a definition of a term the reader uses every day; "think of it as" and "imagine" analogies; a tutorial tone toward a peer.

Editors who work on model drafts list unnecessary exposition among its standing faults. Use the term and move on. Act on this only when you know the reader is at home in the subject. A README for newcomers, a tutorial and marked coursework can need the definition.

Before:
> Think of a GenServer as a little worker that holds state, a bit like a waiter remembering your order. `RateLimiter` is a GenServer that holds a token bucket per account.

After:
> `RateLimiter` is a GenServer that holds a token bucket per account.

## G. Older-model leftovers

Useful when editing text from 2023 and 2024: didactic disclaimers ("It's important to note", "it is crucial to remember"), statements about a knowledge cutoff ("as of my last update"), refusals ("As an AI language model"), explicit "Conclusion" sections, and text that stops mid-sentence at a length limit.

Wikipedia's guide keeps a dated list of signs that were common in older models and are rare in new ones. It is in `detection.md` under "Signs that have aged out". Brochure language (18), dash overuse (8) and synonym cycling (10) are on it now.

## H. Not tells

Leave these alone, in your own writing and in other people's. Removing them makes text read more like a model.

- Wordy everyday constructions: in order to, as a result of, the fact that, all of the, a part of. They are more common in human writing than in model output.
- Single hedges and intensifiers: very, really, perhaps, probably, tends to.
- The plain verb where a stiffer one exists: wrote (authored), moved (relocated), used (utilized), tried (attempted), died (passed away).
- Strong true statements: one of the best, the first, the only.
- Perfect grammar, formal or academic prose, and uncommon words that are the precise ones.
- Mixed casual and formal registers.
- A transition word now and then.
- Letter conventions: a salutation, a sign-off. A plain "let me know" in a message.
- Lowercase, abbreviations, fragments, blunt openers and emphatic stops ("Worst. Service. Ever.") in chats, rants and reviews. Leave informal writing alone unless two unrelated tells show up together or a chatbot wrapper has slipped in, and then fix only that passage. Anger keeps its strength.
- Unsourced claims in ordinary writing.
- Anything written before November 30, 2022.
- Short sentences and the odd fragment inside a paragraph. Current models write far fewer of them than people do.
- Contractions and "I". They belong in informal writing, though they prove nothing now: chat models contract freely.
- A specific odd detail, a dated reference or in-joke, mixed feelings left unresolved, a self-correction in parentheses. These carry the writer's voice. Keep them.

## Credit

The examples about the Statistical Institute of Catalonia, Gallery 825 and the health catchment area are adapted from Wikipedia's "Signs of AI writing" and stay under CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/). The rest of this file is under the MIT license in `LICENSE`.
