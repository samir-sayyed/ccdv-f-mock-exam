# Form A, domains 3-5
q("3.1", "The narrow allow that never wins",
  "A team's `.claude/settings.json` denies `Bash(git push *)` and allows `Bash(git push origin docs/*)`. They expect Claude Code to push documentation branches and be blocked everywhere else. Every push is blocked, including pushes to `docs/` branches. The team wants other pushes stopped even when no one is watching. Which change gives them that?",
  [("Replace the deny rule with a PreToolUse hook that blocks any `git push` whose target is not a `docs/` branch, and keep the narrow allow rule.", "Rules run in the order deny, ask, allow, and a deny has no exceptions. A hook can express \"all except these\" and still enforce it.")],
  [("Move the allow rule into `.claude/settings.local.json`, because local settings outrank the shared project file that holds the broader deny rule.", "Permission rules from all files are combined, and a matching deny wins from any file."),
   ("Place the allow rule above the deny rule in the same file, because Claude Code applies the first rule in the list that matches the command.", "Position in the file does not matter. All deny rules are checked before any allow rule."),
   ("Change the deny rule to an ask rule, and then the more specific allow rule wins for `docs/` branches and all other pushes raise a prompt.", "Ask is also checked before allow, and specificity does not change the order, so `docs/` pushes would prompt as well.")],
  "An allow rule cannot carve an exception out of a deny rule or an ask rule, however specific it is.",
  ["permissions", "hooks"])

q("3.1", "Faster start, missing conventions",
  "A CI step runs `claude -p` to write release notes. To shorten start-up, an engineer added `--bare`. The step is now faster, but the notes ignore the format in CLAUDE.md and no longer use the team's `release-notes` skill. Authentication and output parsing still work. The team wants to keep the fast, predictable start. What should they do?",
  [("Keep `--bare`, and pass the format rules explicitly on the command line, because this mode skips CLAUDE.md, skills, hooks and MCP discovery.", "Bare mode trades automatic discovery for a predictable start. Anything the step needs must then be given explicitly.")],
  [("Keep `--bare`, and move the format rules to `~/.claude/CLAUDE.md` on the runner, because this mode skips only the files in the repository.", "Bare mode skips CLAUDE.md discovery in general, not only the project file."),
   ("Keep `--bare`, and add a `SessionStart` hook that prints the format rules, and then they are loaded into the context before the prompt runs.", "Hooks are also skipped in bare mode, so this one would never run."),
   ("Keep `--bare`, and start the prompt with `/release-notes`, because a skill that is named directly is loaded even when discovery is turned off.", "Without discovery the skill is not available, so there is nothing for the command to call.")],
  "The flag's purpose is to skip automatic discovery. Three of the options rely on something that discovery would have loaded.",
  ["headless"])

q("3.1", "A rule that loads too late",
  "A monorepo has a root `CLAUDE.md` that says to use npm. `packages/web/CLAUDE.md` says to use pnpm in that package. Engineers start Claude Code at the repository root and ask it to add a dependency to the web package. Claude often runs `npm install` in `packages/web` as its first action, before it opens any file there. Which change fixes this most directly?",
  [("State in the root file which package manager each package uses, because a nested CLAUDE.md loads only after Claude works with a file in its folder.", "The decision is made before the nested file is in context. The root file is loaded at launch, so the exception belongs there.")],
  [("Write the pnpm rule in capital letters at the top of the nested file, so that it carries more weight than the general rule in the root file.", "Emphasis does not matter if the file has not been loaded when the command runs."),
   ("Delete the npm rule from the root file, so that the nested file is the only one that names a package manager and no conflict is left to resolve.", "The nested file still would not be loaded in time, and other packages would lose their rule."),
   ("Move the pnpm rule to `.claude/rules/web.md` with a `paths` pattern for the package, so that it is loaded together with the root file at launch.", "A rule with `paths` also loads on demand, when a matching file is used, so the timing problem stays the same.")],
  "Claude acts before it touches any file in the package. Ask which instructions are in context at that moment.",
  ["memory"])

q("3.2", "The release checklist everyone carries",
  "A team's CLAUDE.md has grown to 420 lines. About 150 of them describe how to publish a release: tag the commit, build, upload and announce it. A release happens twice a month and must start only when a person decides to run it. Engineers report that Claude now misses the basic coding rules in the file. Where should the release steps go?",
  [("Into a skill that has `disable-model-invocation: true`, so that the steps load only when someone runs the command and Claude cannot start it.", "The steps leave the always-loaded context, and the setting makes sure that only a person can start an action with outside effects.")],
  [("Into a skill with a detailed description, so that the steps load only when they are relevant and Claude can start the release at the right time.", "This solves the context problem but lets Claude decide to publish, which the team has ruled out."),
   ("Into a separate file that CLAUDE.md imports with `@docs/release.md`, so that the main file falls back to a length that Claude can follow well.", "Imported files are expanded into context at launch. The file looks shorter, but the context is the same size."),
   ("Into a rules file without a `paths` field, so that the release steps are kept apart from the coding rules but stay available in every session.", "A rule without `paths` loads at launch like CLAUDE.md, so nothing is saved.")],
  "Two requirements: the steps must leave the everyday context, and only a person may start them.",
  ["skills", "memory"])

q("3.2", "Migration rules for one folder",
  "A backend team has 60 lines of conventions for SQL migrations, such as naming, lock timeouts and rollback files. They matter only when someone edits files in `db/migrations/`, which is about one session in ten. Claude must have them whenever it edits such a file, without anyone remembering to ask. Which mechanism fits best?",
  [("A file in `.claude/rules/` with a `paths` pattern for `db/migrations/**`, so that the conventions load when Claude works with a matching file.", "The trigger is a file location, and the content is guidance. Path-scoped rules are built for exactly that.")],
  [("A skill named `sql-migrations`, with the conventions in its body and a description that says when to use it, so that Claude loads it if relevant.", "This is close, but loading depends on Claude judging the skill relevant. A path rule is tied to the file itself."),
   ("A PostToolUse hook on Write and Edit that rejects a migration when it breaks a convention, with the rules written as checks in a shell script.", "A check is a useful second layer for hard rules, but it acts after the edit and does not teach Claude the conventions beforehand."),
   ("A subagent called `migration-writer` with the conventions in its system prompt, which engineers select whenever a task touches the database.", "This depends on someone choosing the subagent, which is the manual step that the team wants to avoid.")],
  "\"Whenever it edits such a file\" is a condition on a path, not on a topic or on a person's memory.",
  ["memory", "features"])

q("3.2", "A plugin that works in one repository",
  "A platform team packages a formatting hook as a Claude Code plugin and installs it from an internal marketplace in 12 repositories. In the author's repository it works. In the others, each edit reports that `./scripts/format.sh` was not found. The script is included in the plugin under `scripts/`, and the hook command is shown below. Which change fixes the plugin?",
  [("Refer to the script as `${CLAUDE_PLUGIN_ROOT}/scripts/format.sh`, so that the path points into the installed plugin and not the open project.", "Hook commands run from the project's directory. The plugin root variable gives the location of the plugin's own files.")],
  [("Copy `scripts/format.sh` into each of the 12 repositories, so that the relative path in the hook command can be resolved in every one of them.", "This removes the benefit of a plugin. Twelve copies would have to be updated by hand."),
   ("Refer to the script by its absolute path on the author's machine, so that the hook command does not depend on the directory where it is started.", "That path does not exist on other machines."),
   ("Raise the version in `plugin.json` and publish again, because the other repositories are still using a copy from before the script was added.", "The stem says the script is in the installed plugin. The path is wrong, not the version.")],
  "It works only where the project happens to contain the same relative path. Ask what `./` refers to when the hook runs.",
  ["plugins_ref"],
  '''{ "hooks": { "PostToolUse": [ { "matcher": "Write|Edit",
  "hooks": [ { "type": "command", "command": "./scripts/format.sh" } ] } ] } }''')

q("4.1", "Ninety-one percent agreement",
  "A team wants an LLM judge to block releases when support answers contain unsafe advice. They compare the judge with human labels on 200 answers, as shown below. The agreement is 91%, and a manager proposes to turn the gate on. What should the developer conclude and do?",
  [("The judge finds only 4 of the 20 unsafe answers, so refine its rubric using the missed cases and test it again on fresh labelled answers first.", "The agreement is driven by the many safe answers. For this gate, the share of unsafe answers caught matters, and it is 20%.")],
  [("The judge agrees with people more than 90% of the time, so turn the gate on and ask people to review the few releases that it does block.", "People would review only what the judge blocks, and the 16 unsafe answers that it misses would go straight through."),
   ("The judge disagrees with people on 18 answers, so run it three times on every answer and use the majority vote to remove the random errors.", "The errors are not random. They nearly all lie in one direction, so repeated votes will repeat them."),
   ("The set has too few unsafe answers to judge, so add another 200 safe answers to the comparison to make the agreement figure more reliable.", "More safe answers would raise the agreement figure while telling the team nothing about unsafe ones.")],
  "Work out the rate for the class that the gate exists to catch: 4 of 20.",
  ["develop_tests", "guide"],
  '''                     human: unsafe   human: safe
judge: unsafe              4               2
judge: safe               16             178''')

q("4.1", "The agent that fails by taking a short cut",
  "An evaluation for a booking agent compares each run with a recorded list of tool calls in a fixed order. After a model upgrade, the score falls from 88% to 61%. Manual review shows that most failed runs made the right booking, often with fewer calls, while two runs that passed had emailed the customer before payment. Which redesign measures what the team cares about?",
  [("Grade the final booking state against the expected state, and add separate checks for forbidden behaviour, such as emailing before payment.", "Outcome checks accept any valid route. Explicit behavioural checks catch the few orderings that really matter.")],
  [("Record a new list of tool calls from the upgraded model, and use it as the reference, so that the expected route matches how the agent now works.", "The next change would break it again, and unsafe runs that follow the list would still pass."),
   ("Keep the fixed list, but give partial credit for each call that appears in the right order, and then small differences cost less than they do now.", "This softens the score but still measures similarity to one route rather than the result."),
   ("Replace the comparison with an LLM judge that reads each transcript and gives an overall quality score from 1 to 10 for the whole of the run.", "The final state and the ordering rule can be checked exactly with code. One vague score would hide both.")],
  "Good runs fail and bad runs pass, so the metric is tied to the path and not to the goal.",
  ["develop_tests"])

q("4.1", "A two-point win on fifty cases",
  "A developer changes a prompt and runs the 50-case evaluation once with each version. The old prompt passes 42 cases and the new one passes 43. Running the old prompt again gives 40, then 44. The change adds 600 tokens to every request. A colleague wants to ship it because \"it scored higher\". Which next step gives the team a defensible decision?",
  [("Run both versions several times on a larger set of the same cases, and compare the pass rates per case with the variation between repeat runs.", "One version alone moves by four cases between runs, so a gain of one case is within the noise. Repeats and more cases are needed.")],
  [("Ship the new prompt and compare user ratings before and after the release, because real traffic is a better signal than 50 prepared test cases.", "This ships a change that adds cost without evidence that it helps, and before-and-after ratings mix in other causes."),
   ("Set the lowest randomness the model allows and run each version once more, and then the two scores can be compared directly without any noise.", "Low randomness reduces variation but does not guarantee identical output, and one run on 50 cases is still weak evidence."),
   ("Keep the old prompt, because an improvement of one case is too small to matter whatever the number of cases or of repeat runs might be.", "The data cannot show whether the change helps. Rejecting it is as unsupported as shipping it.")],
  "Compare the difference between versions (1 case) with the spread of one version against itself (40 to 44).",
  ["develop_tests"])

q("4.1", "Which two changes make the gate honest?",
  "A team tunes a classification prompt against 120 labelled tickets. They copied eight of these tickets into the prompt as examples, and they adjusted the wording until all 120 passed. In production, accuracy is 79%. Most errors are on ticket types added to the product last month. Which TWO changes make the evaluation a better predictor of production?",
  [("Hold back a set of labelled tickets that is never used for examples or for tuning the wording, and report the accuracy on that set only.", "The current score is measured on data that the prompt was fitted to. A held-out set shows how it generalises."),
   ("Sample recent production tickets, label them, and add them to the evaluation at regular intervals, so that new ticket types are represented.", "The test set does not contain the types that fail. Refreshing it from production closes that gap.")],
  [("Copy more of the 120 tickets into the prompt as examples, so that the model has seen a greater share of the cases on which it will be tested.", "This increases the overlap between prompt and test, so the score becomes even less meaningful."),
   ("Replace the exact-match check with an LLM judge, so that a label that is close to the right one can be counted as a partly correct answer.", "Labels are categorical and exact match is the right check. A softer grader would hide the errors."),
   ("Run the 120 tickets ten times for each prompt version, so that the reported accuracy has a much smaller margin of error than it does today.", "This measures the wrong set more precisely.")],
  "There are two separate faults: the test data leaked into the prompt, and it no longer looks like production.",
  ["develop_tests"])

q("4.2", "The missing clause",
  "A contract assistant tells a user that \"the agreement has no termination clause\". The clause exists in section 14. The trace below comes from the same request. Claude quotes sections 1 to 6 correctly. Which diagnosis and fix address the cause?",
  [("The application cut the tool result before section 14, so return the relevant section or page through the document, and say when text is cut.", "Claude received 8,000 of 41,200 characters with no sign that any were missing. The fault is in the integration layer.")],
  [("Claude invented the claim, so add an instruction to answer only from the contract and to quote the section that supports each statement made.", "Claude's answer is consistent with the text it received. Quoting would not reveal a section that it never saw."),
   ("Claude lost track of a long document, so move the contract to the start of the context and repeat the question after it to improve the recall.", "Position helps with long inputs, but section 14 was not in the input at all."),
   ("The search step chose the wrong document, so improve the ranking of the retrieval step and send the three best matches rather than only one.", "Sections 1 to 6 are quoted correctly from the right contract, so retrieval found the right document.")],
  "Compare the size of the source with the size of the tool result.",
  ["handle_tools", "hallucinations"],
  '''tool_use     get_contract {"id": "MSA-2207"}
app log      fetched 41200 chars; tool_result content = text[:8000]
tool_result  "1. Definitions ... 6. Fees and invoi"
assistant    "The agreement has no termination clause."''')

q("4.2", "Blank screen, no exception in the API",
  "A tutoring app shows a blank screen for a few questions about chemistry. The server log has this error and nothing from the API client. Other questions are fine, and the same chemistry questions fail each time. Which statement describes the failure and the right repair?",
  [("The request succeeded but Claude declined, so check `stop_reason` before reading the content, and show a clear message for a refusal.", "A refusal arrives as HTTP 200 with its own stop reason and may have no content. The app's own indexing caused the crash.")],
  [("The API dropped the content because of high load, so catch the `IndexError` and retry the request with growing delays until the text arrives.", "Load problems are reported as errors. The same questions fail every time, so the cause is not temporary."),
   ("The answer was longer than the output limit, so raise `max_tokens` on the request until chemistry answers are returned in full every time.", "A response cut by the limit would have partial content and a different stop reason."),
   ("The content starts with a thinking block, so read the text from the second block in the list and not from the first one on these questions.", "The list is empty, so there is no second block. Filtering by block type is good practice but would not explain this.")],
  "The log shows a 200, an empty content list and a stop reason that the code never looks at.",
  ["stop_reasons"],
  '''INFO  POST /v1/messages 200  stop_reason=refusal  content=[]
ERROR IndexError: list index out of range
      answer = resp.content[0].text''')

q("4.2", "It describes the fix and stops",
  "A maintenance agent has working `Edit` and `Bash` tools with approved permissions. When asked \"Can you suggest how to fix the failing date test?\", it replies with a correct explanation and a code block, but the file is unchanged. Users expected the fix to be applied. The trace shows no tool calls and no errors. What is the failure mode and the best correction?",
  [("The agent is under-acting because the wording asks for suggestions, so state in the system prompt that it should make changes by default.", "Claude followed the literal request. Making the expected default explicit corrects the behaviour for every user.")],
  [("The agent's tool calls are being blocked silently, so switch to a mode that approves every action and then run the same request once again.", "The trace shows no attempted calls, so nothing was blocked. Wider permissions add risk and change nothing."),
   ("The agent ran out of its turn limit before it reached the edit, so raise `max_turns` to give it enough steps to find and change the file.", "The run ended with a complete answer, not with a limit error."),
   ("The agent does not know that it has an edit tool, so repeat the full tool definitions in the system prompt to make sure that it sees them.", "Tool definitions are already in the request, and the answer shows no confusion about the tools.")],
  "No attempted calls, no errors, a correct answer: the agent did what the words asked for.",
  ["prompting"])

q("5.1", "The test that fails on a synonym",
  "A team's regression tests compare Claude's summaries with stored strings. The tests fail at random, although reviewers find every summary correct. One engineer proposes the lowest randomness setting. Another points out that the planned model no longer accepts sampling parameters. Which approach gives stable tests on any model?",
  [("Check properties of the summary, such as the required facts, the length and the format, and use a calibrated judge for qualities that code cannot test.", "Wording varies between runs by nature. Tests should fix what must be true, not the exact string.")],
  [("Stay on the older model with its lowest randomness setting, because identical input will then always produce identical output in the tests.", "Even at the lowest setting, output is not guaranteed to be identical, and the tests would block a planned upgrade."),
   ("Store ten accepted versions of every summary, and pass the test when the new summary is an exact match for at least one of the stored versions.", "The number of acceptable wordings is far larger than ten, so correct summaries would keep failing."),
   ("Retry each failing test up to five times, and report a failure only when none of the five summaries matches the string that has been stored.", "Retries hide the flaw in the test, cost more, and could let a real regression pass by luck.")],
  "The output is correct and different. The assertion, not the model, is the unstable part.",
  ["adaptive", "develop_tests"])

q("5.1", "High effort everywhere",
  "A service uses one model with the same high effort setting on three routes. The team measured quality on each route at two levels, as shown below. Latency complaints come from the routing step, and the bill is mostly output tokens. Reviewers treat a difference of up to one point as noise. Which change do the data support?",
  [("Use low effort for routing and extraction, keep high effort for code repair, and run the evaluation again whenever a route or the model changes.", "Low effort costs nothing measurable on two routes and nine points on the third. Effort should be set per route.")],
  [("Use low effort on all three routes, because the average quality falls by only about three points while the output tokens fall by more than half.", "The average hides a nine-point loss on code repair."),
   ("Keep high effort on all three routes, and reduce `max_tokens` on the routing step, so that its responses are shorter and arrive more quickly.", "A lower cap cuts responses off. It does not make the model think less, and it risks empty or truncated results."),
   ("Keep high effort on all three routes, and hide the thinking in the response, and then fewer output tokens are sent to the user and billed for.", "Hidden thinking is still generated and billed.")],
  "Read the table by row, not by average, and apply the one-point noise rule.",
  ["effort"],
  '''route         quality low / high     output tokens low / high
routing          96.1 / 96.4               40 /   610
extraction       93.8 / 94.2              220 /   900
code repair      71.0 / 80.0             1900 /  5200''')

q("5.1", "The estimate that worked in English",
  "An app trims chat history so that each request fits the context window. It estimates tokens as characters divided by four. English chats work. Since the launch in Japan, long chats fail with a \"prompt is too long\" error. The team also plans to move to a model that uses a different tokenizer. Which change is the most reliable?",
  [("Call the token counting endpoint with the model ID that will serve the request, and trim the history when the count gets close to the limit.", "The ratio of characters to tokens depends on language, content and tokenizer. Counting for the target model avoids all three guesses.")],
  [("Use a ratio of one character per token for Japanese chats and four for English, and choose between them by the language in the user's profile.", "Chats mix languages and code, and a new tokenizer would change both ratios again."),
   ("Read `input_tokens` from the previous response, and trim the history when that figure rises above a limit that has been set for each language.", "The previous usage does not include the new message, and it was measured on the earlier request and possibly on another model."),
   ("Catch the \"prompt is too long\" error, drop the oldest half of the chat, and send the request again until the API is able to accept it.", "This uses failures to measure size, adds latency, and discards far more history than needed.")],
  "Two things will vary: the language today and the tokenizer tomorrow. A fixed ratio covers neither.",
  ["token_counting"])

q("5.2", "Cheapest call, dearest ticket",
  "A team chooses a model tier for ticket triage. Every ticket that Claude gets wrong is handled by a person at a cost of $0.50. The product requires a 95th-percentile latency below 3 seconds. Using the measurements below, which tier should they choose, and why?",
  [("The middle tier, because it meets the latency limit and has the lowest cost per finished ticket, at about $0.037 with the human work included.", "$0.012 + 5% x $0.50 = $0.037. The small tier costs $0.092 per finished ticket, and the large tier misses the latency limit.")],
  [("The small tier, because it meets the latency limit and costs a sixth of the middle tier per call, which matters most at this volume of tickets.", "$0.002 + 18% x $0.50 = $0.092. The human work makes the cheapest call the most expensive result."),
   ("The large tier, because it has the highest accuracy, and fewer errors will lower the cost of human work by more than the higher price per call.", "$0.030 + 3% x $0.50 = $0.045, which is above the middle tier, and 4.6 seconds breaks the latency limit."),
   ("The small tier with a retry on the large tier for every ticket, because two tiers together give the best balance of price and of accuracy.", "A retry on every ticket pays for both calls and pushes latency over the limit. Nothing here signals which tickets are wrong.")],
  "First remove any tier that breaks the latency limit. Then compare cost per finished ticket, not per call.",
  ["models", "pricing"],
  '''tier     cost per call   correct   p95 latency
small        $0.002         82%        0.9 s
middle       $0.012         95%        1.8 s
large        $0.030         97%        4.6 s''')

q("5.2", "A better average with one bad slice",
  "A team tests a new model release on its golden set before migrating a claims assistant. Overall accuracy rises from 90% to 92%. By slice, English claims rise by 4 points, and Spanish injury claims fall from 91% to 82%. Spanish injury claims are 6% of traffic, and errors on them can delay medical payments. The current model is supported for another eight months. What should the team do?",
  [("Stay on the pinned model, fix the Spanish slice with prompt changes tested on the new release, and migrate when no critical slice gets worse.", "There is time, the harm falls in a critical slice, and the golden set can show when the gap has been closed.")],
  [("Migrate now, because the overall accuracy is higher, and add the Spanish injury claims to the list of known issues for a later prompt revision.", "The average hides a nine-point fall where errors are most harmful, and no deadline forces the trade."),
   ("Stay on the pinned model until it is retired, because a release that makes any slice worse has shown that it is not suitable for this product.", "This gives up a real improvement and moves the same work to a deadline, without trying to close the gap."),
   ("Migrate now, and run both models on all claims for eight months, sending the answer to the customer only when the two of them are in agreement.", "This doubles the cost, gives no rule for disagreements, and agreement is not proof that an answer is right.")],
  "A release gate should look at critical slices as well as the mean, and the eight months remove any need to rush.",
  ["migration", "develop_tests"])

q("5.3", "Writes every time, reads never",
  "A support assistant has a 9,000-token system prompt with a cache breakpoint at its end. Every response shows `cache_creation_input_tokens` near 9,000 and `cache_read_input_tokens` of 0, although requests arrive every few seconds. The code is shown below. The model needs the current time. Which change produces cache reads and keeps what the model knows?",
  [("Move the time out of the system prompt and into the latest user message, so that everything before the breakpoint is the same in each request.", "A cache hit needs an identical prefix. The time changes at the start of the prefix, so no entry is ever matched.")],
  [("Set a one-hour lifetime on the breakpoint, so that each entry stays available long enough to be read by the requests that come after it.", "Requests arrive seconds apart, so lifetime is not the problem. Each request writes an entry that nothing will ever match."),
   ("Round the time down to the full hour, so that all of the requests within the same hour share one prefix and can read the same cache entry.", "This would produce reads, but the model would no longer know the current time, which the team needs."),
   ("Add a second breakpoint directly after the time, so that the changing line is cached by itself and the rest of the prompt is cached separately.", "Each breakpoint covers everything before it. The second part would still start with the changed time.")],
  "The volatile text is on the first line, so every byte after it belongs to a new prefix.",
  ["caching"],
  '''system = [{
  "type": "text",
  "text": f"Current time: {now.isoformat()}\\n\\n{POLICY_TEXT}",
  "cache_control": {"type": "ephemeral"},
}]''')

q("5.3", "A cache that is always five minutes late",
  "An internal tool sends the same 40,000-token prefix on every request, with a breakpoint in the right place and the default five-minute lifetime. Requests arrive about every 10 minutes all day. A five-minute write costs 1.25 times the base input price, a one-hour write costs 2 times, and a read costs 0.1 times. Which change lowers the cost of the prefix the most?",
  [("Use the one-hour lifetime, so that after the first write each request reads the prefix and refreshes it, at about 4,000 token-equivalents.", "Today each request pays 1.25 x 40,000 = 50,000. A read costs 0.1 x 40,000 = 4,000, which is about 92% less.")],
  [("Remove the breakpoint, because each request now pays the write surcharge of 25% and never benefits from a read of the entry that it creates.", "This is cheaper than today, at 40,000 against 50,000, but it saves only 20%."),
   ("Keep the five-minute lifetime, and send a small request every four minutes to keep the entry alive between the real requests during the day.", "This gives about three reads per real request, or 12,000, plus the cost of the extra calls. It is better than today but not the best."),
   ("Place three more breakpoints inside the prefix, so that a request can still read the earlier parts after the last part of it has expired.", "All entries have the same lifetime, so they all expire before the next request arrives.")],
  "Compare the gap between requests (10 minutes) with the lifetime (5 minutes), then compute the cost of each option.",
  ["caching", "pricing"])

q("5.3", "Where the money goes",
  "A company wants to cut its Claude bill without changing any output. The usage report is shown below. Nightly scoring must finish by 8 a.m. and starts at 10 p.m. Its contracts are all different, and they share only a 900-token instruction. Which single change gives the largest saving?",
  [("Send the nightly scoring through the Message Batches API, which halves the price of 62% of the spend and cuts the total by about 31%.", "The job can wait for hours, the batch price is half, and 0.5 x 62% = 31% of the whole bill.")],
  [("Cache the shared instruction in the nightly scoring, because that job has the largest share of the spend and repeats the same text each time.", "The shared part is 900 of about 30,000 tokens, or 3% of the input, so the saving is very small. It may also be below the minimum size for caching."),
   ("Cache the system prompt and tools in the chat route, which lowers the price of most of its input tokens and cuts the total by around 20%.", "This is worth doing, and it is an upper estimate, but it is still smaller than 31%."),
   ("Move the chat route to a smaller model tier, which lowers the price of every token on that route and cuts the total by as much as 25%.", "It saves less, and it changes the output, which the company has ruled out.")],
  "Find the largest share of spend first, then ask which lever fits that workload's timing and repetition.",
  ["batch", "pricing"],
  '''route             spend   input/call   shared prefix   needed in
nightly scoring    62%       30,000             900     10 hours
chat               30%       11,000           8,500     seconds
alerts              8%        2,000             400     seconds''')
