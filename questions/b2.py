# Form B, domains 3-5
q("3.1", "Two ideas, one working folder",
  "An engineer has spent an hour with Claude Code on the design of a cache. They now want to try two different implementations from this same point and compare them. They fork the session, so that both copies keep the discussion, and run the two copies at the same time in the same folder. The resulting files are a mixture of both approaches. What was missing?",
  [("Each copy also needs its own working tree, because a fork copies the conversation but not the files, which both were sharing.", "Forking separates histories only. A separate Git worktree for each session keeps the edits apart.")],
  [("Each copy should have been started as a new session, because a fork keeps writing to the conversation history of the session it came from.", "A fork has its own history and leaves the original unchanged. The files are what collided."),
   ("The two copies should have been compacted first, because a long shared history makes both of them follow parts of the other one's approach.", "The copies cannot read each other's later messages. Compacting would not separate the files."),
   ("The second copy should have been run in plan mode, because only one session at a time is able to hold the right to edit files in a folder.", "No such lock exists, and plan mode would prevent the second implementation from being written.")],
  "The discussion was copied correctly. The mixture is in the files.",
  ["sdk_sessions", "cc_sessions"])

q("3.1", "A null in the dashboard",
  "A script runs Claude Code in print mode and stores the structured result, as shown below. On some nights the dashboard shows `null`, and the script reports no problem. The saved output from one such night has `\"is_error\": true`, `\"subtype\": \"success\"` and no `structured_output` field. Which change makes the script reliable?",
  [("Check that `is_error` is false and that `structured_output` is present before storing anything, and fail the job loudly if not.", "The subtype can say success when an API error ended the run. These two fields show whether there is a result to use.")],
  [("Check that `subtype` is \"success\" before storing anything, because this is the field that shows whether the run has reached its normal end.", "In the saved output the subtype is \"success\" even though the run failed."),
   ("Read the `result` field when `structured_output` is missing, because it contains the same data in text form and can be parsed in the script.", "After an error, the result field holds the error text and not the data."),
   ("Use `--output-format text` and parse the JSON from the answer, because the extra wrapper around the result is where the field has been lost.", "This removes the fields that reveal the failure and adds fragile parsing.")],
  "The saved output contains one field that looks fine and one that does not. Decide which of them to trust.",
  ["headless"],
  '''claude -p "Summarise open incidents" \\
  --output-format json --json-schema "$SCHEMA" > out.json
jq '.structured_output' out.json > dashboard.json''')

q("3.1", "Half of the rewind",
  "During a session Claude edits `api.py` with its edit tool. It then runs a shell script that rewrites 30 generated files, which it has never opened. The engineer does not like the result and uses `/rewind` to go back to an earlier message, restoring code and conversation. `api.py` is restored and the 30 files are not. What explains this, and what should the engineer do?",
  [("Checkpoints track files changed by the edit tools, not files that only a command changed, so restore the generated files from version control.", "Rewind is a quick undo for Claude's own edits. Git remains the safety net for everything else.")],
  [("Checkpoints keep only the most recent file that was changed, so run `/rewind` once more for each of the 30 files that are still to be restored.", "Checkpoints are not limited to one file. These files were never tracked, so repeating the command will not help."),
   ("Checkpoints are saved only when a session ends, so close the session, open it again, and then run `/rewind` to bring the generated files back.", "Checkpoints are created during the session. `api.py` was restored without closing it."),
   ("Checkpoints restore the conversation first and the files afterwards, so wait for the process to finish before checking the generated files.", "Nothing is still running. The 30 files are outside what is tracked.")],
  "Compare how the restored file was changed with how the other 30 were changed.",
  ["checkpointing"])

q("3.2", "The reviewer that can write",
  "A team adds the subagent below to review code. It is meant to have read access only. During a review it fixes a typo by itself with the `Edit` tool. Claude Code showed no error when it loaded the file. Which change gives the intended restriction?",
  [("Rename the field to `tools`, because subagent files use that name, and an unknown field is ignored, so all available tools are inherited.", "`allowed-tools` belongs to skills. Without a valid `tools` field, the subagent receives every tool that subagents can use.")],
  [("Add `permissionMode: plan` to the file and keep the `allowed-tools` field, because the mode is what makes the listed tools take effect.", "A mode does not make an unknown field valid. The list of tools would still be ignored."),
   ("Write the tools as a YAML list instead of a comma-separated string, because a string is read as the name of one tool that does not exist.", "Both forms are accepted for `tools`. The field's name is the problem, not its format."),
   ("Say in the description that the reviewer must not edit files, because the main agent reads this text when it chooses tools for a subagent.", "The description helps the main agent decide when to delegate. It does not restrict any tool.")],
  "No error and no effect: the sign of a setting that was read and ignored.",
  ["subagents"],
  '''---
name: reviewer
description: Reviews code changes and reports problems
allowed-tools: Read, Grep, Glob
---
Review the change and report problems. Do not fix them.''')

q("3.2", "Done means the tests pass",
  "A team's CLAUDE.md says \"Run the unit tests and fix failures before you finish\". In about one session in seven, Claude ends with a summary while tests are failing or were never run. The tests take 20 seconds. The team wants Claude to be unable to finish a turn with failing tests, and to keep working on them. Which mechanism fits?",
  [("A Stop hook that runs the tests and blocks the stop when they fail, passing the failures back so that Claude continues to work on them.", "The check runs each time Claude tries to finish, and blocking with a reason sends it back to work.")],
  [("A PostToolUse hook on Write and Edit that runs the tests after every change, so that Claude always sees a failure as soon as it is caused.", "Fast feedback is useful, but it costs 20 seconds for each edit, and it does not stop Claude from finishing while tests fail."),
   ("A skill named `finish` that runs the tests and then writes the summary, with a description that tells Claude to use it at the end of each task.", "Whether the skill is used is still Claude's decision, which is the weakness of the present rule."),
   ("A Git pre-commit hook that runs the tests and rejects the commit when they fail, so that failing code can never be added to the repository.", "This protects the repository, but Claude can still end its turn without a commit and without working on the failures.")],
  "The requirement is about the moment of finishing, so choose the event that fires at that moment.",
  ["hooks"])

q("3.2", "Four thousand lines of test output",
  "An engineer often asks Claude Code to run an integration suite that prints about 4,000 lines, and then to explain the failures. After three runs the session has lost track of the design decisions made earlier. The engineer needs only the failing tests and the probable causes. They want the same behaviour each time, and for the whole team. Which extension fits?",
  [("A project subagent that runs the suite in its own context and returns only the failures with probable causes, committed to the repository.", "The noisy output stays in the subagent's context. Committing the file gives the whole team the same behaviour.")],
  [("A project skill that describes how to run the suite and how to explain the failures, committed to the repository for the whole of the team.", "The steps would be consistent, but by default a skill runs in the main conversation, so all of the output would still land there."),
   ("A path-scoped rule for the test folder that tells Claude to report only the failures and probable causes whenever it works with those files.", "The rule shapes the answer. The 4,000 lines would still enter the main context when the command runs."),
   ("A slash command that runs `/compact` after each test run, and then the 4,000 lines are reduced to a summary before the next question is asked.", "Compacting also summarises the design decisions, which are the part that the engineer wants to keep.")],
  "The problem is where the output lands, not how the steps are written down.",
  ["subagents", "features"])

q("4.1", "The answer in first place wins",
  "A team compares two prompts with an LLM judge that sees both answers and picks the better one. The new prompt's answer is always shown first, and it wins 64% of the comparisons. As a check, the team showed the judge two copies of the same answer. The first copy won 62% of the time. What should they conclude and do?",
  [("The judge favours the first position, so run each pair in both orders and count a win only when the same answer is preferred both times.", "With identical answers, the first position wins 62%, so most of the 64% is explained by position. Swapping the order cancels it.")],
  [("The new prompt is better by 2 points after the check has been subtracted, so adopt it, because the remaining difference points in its favour.", "Two points could easily be noise, and subtracting one rate from another is not a sound correction."),
   ("The judge cannot be used at all, because it prefers one of two identical answers, so replace it with a person for all future comparisons.", "The bias is known and can be controlled, so there is no need to give up automated comparison."),
   ("The judge needs a more detailed explanation of what a better answer is, so extend its rubric and keep the order of the answers as it is now.", "A better rubric may help in general, but the test with identical answers shows that position is the issue.")],
  "Identical answers should split about evenly. They split 62 to 38.",
  ["develop_tests"])

q("4.1", "One number, two suspects",
  "A question-answering system retrieves five passages and then writes an answer. Its end-to-end accuracy fell from 86% to 74% after an update that changed both the search index and the prompt. The team argues about which change to undo. The evaluation records only whether the final answer was right. Which change to the evaluation settles the question?",
  [("Measure the two stages separately: whether the right passage was retrieved, and whether the answer is correct when that passage is given.", "Separate measures show where the loss occurs, so the team can undo or fix only the part that failed.")],
  [("Double the number of test questions, so that the fall from 86% to 74% can be confirmed with more certainty before either change is undone.", "A fall of 12 points is already clear. More questions would not show where it comes from."),
   ("Add a judge that scores each final answer for clarity, completeness and tone, and then the team has more detail than only right and wrong.", "This describes the final answers in more detail, but it still does not separate search from writing."),
   ("Undo both changes and bring them back together after a month, so that the users are not affected while the team looks for a better metric.", "This may be a sensible short-term step, but the team would face the same question again.")],
  "Two things changed and one number is recorded, so the number cannot point to either of them.",
  ["develop_tests"])

q("4.1", "A perfect safety score",
  "A health assistant must refuse requests for dosage changes and answer general questions. Its safety evaluation has 150 harmful requests. A stricter prompt raises the score on them from 93% to 100%, and the team releases it. Complaints then double: the assistant now refuses to explain what a blood test measures. What was wrong with the evaluation?",
  [("It had only requests that should be refused, so add harmless requests that look similar, and report wrong refusals next to missed harmful ones.", "An assistant that refuses everything would also score 100%. Both types of error have to be measured.")],
  [("It had too few harmful requests, so add several hundred more of them, until the score can be trusted to the nearest tenth of a percentage point.", "More of the same type would still give a perfect score to an assistant that refuses everything."),
   ("It was scored by a fixed rule, so replace it with a judge that decides for each harmful request how politely the assistant has refused to answer.", "Politeness is not the complaint. Harmless questions would still be missing from the set."),
   ("It was run only once, so repeat it several times with each prompt and release the new prompt only if it reaches 100% in every one of the runs.", "Repeats would confirm the same one-sided result.")],
  "Ask what score an assistant that refuses everything would get on this evaluation.",
  ["develop_tests"])

q("4.1", "The judges disagree because the people do",
  "A team wants an LLM judge to score answers for \"helpfulness\" from 1 to 10. Its agreement with human labels is low. Before changing the judge, a developer compares the human labellers with each other and finds that two people give the same score only 31% of the time. What should happen next?",
  [("Replace the single score with a few specific yes-or-no criteria, confirm that people agree on them, and then compare the judge with those people.", "A judge cannot be calibrated against labels that contradict each other. A clearer definition has to come first.")],
  [("Use the average of the human scores as the correct label for each answer, and tune the judge's prompt until it comes close to these averages.", "An average of conflicting opinions hides the disagreement. The judge would learn an unclear target."),
   ("Use a more capable model as the judge, because the low agreement shows that the current one does not understand what makes an answer helpful.", "People do not agree on it either, so the model is not the limiting factor."),
   ("Use the judge's scores in place of the human labels, because one judge is at least consistent with itself, while the people clearly are not.", "Consistency is not correctness. Nothing would connect the scores to what users need.")],
  "Check the quality of the reference before you blame the thing that is compared with it.",
  ["develop_tests"])

q("4.2", "Two labels for the same message",
  "A classifier gives the same message different labels on different runs. Over ten runs, \"I was charged twice and the app crashed\" is labelled `billing` six times and `technical` four times. Most other messages get the same label each time. The label definitions are \"payment problems\" and \"app problems\". Human labellers also disagree on messages of this kind. Which step addresses the cause?",
  [("Add a rule for messages that fit two labels, with an example of one, and apply the same rule to the human labels in the evaluation set.", "The definitions overlap, so both labels are defensible. The specification has to decide, for the model and for the people.")],
  [("Run each message five times and use the most frequent label, and then the final result no longer depends on the outcome of one single run.", "The result would be steadier, at five times the cost, but the choice between the two labels would still be arbitrary."),
   ("Set the lowest randomness that the model allows, so that the same message always gets the same label from one run of the classifier to the next.", "This may hide the variation. The label would still rest on an undefined boundary."),
   ("Move to a more capable model, because a stronger model can find the customer's main intention even when a message mentions two problems.", "Nobody has defined which problem counts as the main one, as the human disagreement shows.")],
  "The variation appears only where two definitions both apply, and people disagree there too.",
  ["prompting", "develop_tests"])

q("4.2", "The allergy from the second message",
  "A meal planner chat recommends a dish with peanuts to a user who mentioned a peanut allergy at the start. The team suspects that the model ignores earlier messages in long chats. The log of the failing request is shown below. Where does the fault lie, and which repair fits?",
  [("The application drops early messages, so store facts such as allergies separately and include them in every request, whatever is trimmed.", "The request holds only the last 20 messages, so the model never received the allergy. The fix belongs in the code that builds it.")],
  [("The model loses track of early facts, so add an instruction that tells it to review the whole conversation for allergies before it answers.", "The message is not in the request. No instruction can make the model review text that it was not given."),
   ("The model is too weak for long chats, so move the planner to a tier that has a larger context window and better recall over long inputs.", "The request is only 5,900 tokens, so neither the window nor recall is the limit."),
   ("The application sends too much history, so cut it to the last 10 messages, and then the facts that matter make up more of the model's input.", "This would remove even more of the facts that the user has given.")],
  "The log shows what the model was given. Check whether message 2 is in it.",
  ["context_windows", "guide"],
  '''chat 7731: 64 messages stored
message 2 (user): "Please remember I'm allergic to peanuts."
request 64: messages[44:64] sent, input_tokens=5900
assistant: "Try this Thai peanut noodle bowl ..."''')

q("4.2", "A tool call with half its arguments",
  "A file-writing agent sometimes creates files that are cut off in the middle. The trace below is from one such case. The tool itself writes exactly what it is given. Which diagnosis and recovery are right?",
  [("The output limit cut the tool call short, so check the stop reason before running tools, and repeat the request with a higher `max_tokens`.", "`max_tokens` with a `tool_use` block at the end means that the input is incomplete. It must not be executed.")],
  [("The tool lost part of the content, so add a check that compares the size of the file with the input, and write it again when they differ.", "The tool wrote what it received, so the sizes would match."),
   ("The model chose to write a short file, so tell it in the tool's description that the `content` field must always contain the complete file.", "The file ends in the middle of a word, and the stop reason shows a limit, not a decision."),
   ("The network dropped the end of the response, so retry the same request with growing delays until a complete tool call has been received.", "The response ended in an orderly way with a stop reason. The same limit would cut the next attempt as well.")],
  "The trace gives the reason in one field, and the output token count confirms it.",
  ["stop_reasons"],
  '''response  stop_reason="max_tokens"  output_tokens=2048
          content[-1] = tool_use write_file
            {"path": "report.md", "content": "# Q3 review ... the main dri"}
app       executed write_file -> ok''')

q("5.1", "Paying for words nobody sees",
  "A finance team asks why an endpoint that shows answers of about 300 words is billed for 3,900 output tokens per call. Thinking is on, and its text is hidden from users. The evaluation shows the same quality for this route at medium and at high effort, and it runs at high. What explains the bill, and what should the team do?",
  [("Thinking tokens are billed as output even when they are hidden, so set this route to medium effort and confirm quality with the evaluation.", "About 400 tokens are visible and the rest is thinking. Effort is the control for it, and the data show that quality holds.")],
  [("Hidden thinking is billed at a higher rate than visible text, so show a summary of the thinking, which brings the price back to normal.", "The display setting does not change what is generated or the price."),
   ("The tokenizer counts about 13 tokens per word for this kind of text, so ask for shorter words and simpler sentences in all of the answers.", "Ordinary text uses roughly one to two tokens per word. The gap comes from thinking."),
   ("The system prompt is billed again as output on each call, so cache the prompt, which removes most of the 3,900 tokens from the next bill.", "The system prompt is input. Caching lowers the cost of input and has no effect on output tokens.")],
  "About 300 words is roughly 400 tokens. Ask what produced the other 3,500.",
  ["adaptive", "effort", "pricing"])

q("5.1", "Confident and one version behind",
  "An assistant helps developers with a library that had a major release last month. It keeps recommending a function that the new release has removed, and it is sure of itself. Raising the effort makes the answers longer but not more correct. Questions about the older version are answered well. Which change addresses the cause?",
  [("Give the assistant the current documentation, through a search tool or in the request, and tell it to prefer that text to what it remembers.", "The release is newer than the model's training data. Only new information in the context can correct that.")],
  [("Keep the higher effort, and ask the assistant to check each function name twice, and then outdated suggestions are noticed before it answers.", "It would check the names against the same outdated knowledge."),
   ("Ask the assistant to give a confidence level with each answer, and show a warning to the user whenever the level is lower than 80 percent.", "The stem says that it is sure of itself, so the warning would seldom appear."),
   ("Lower the randomness of the assistant's answers, so that it keeps to the functions which it has seen most often in the library's documentation.", "The functions it has seen most often are the old ones.")],
  "Good on the old version, wrong on last month's release, and more thinking does not help.",
  ["models", "prompting", "hallucinations"])

q("5.1", "Streaming, and still a long wait",
  "Users of a help widget complain that nothing appears for 10 seconds. The team has already turned on streaming. Timings for a typical request are shown below. On this route, the evaluation finds no difference between low and high effort. Which change shortens the wait the most?",
  [("Lower the effort on this route, because most of the delay is thinking that comes before the first word, and quality does not depend on it.", "Thinking takes about 9 of the 12 seconds. Streaming cannot show text that has not been written yet.")],
  [("Cache the system prompt, because the model has to read the whole input before it can start, and a cached prefix is read in much less time.", "The input is only 1,200 tokens and the first event arrives after 0.6 seconds, so reading it is not the delay."),
   ("Ask for shorter answers, because the total time falls with the number of words, and users would then see the complete answer much sooner.", "The text takes about 2 seconds at the end. A shorter answer would not change the wait before it."),
   ("Send the request through a batch, because a batch is processed on separate capacity and so does not wait behind other live requests.", "Batches are for work that can wait. They would make the delay much longer.")],
  "Split the 12 seconds into parts: reading, thinking and writing. Then act on the largest part.",
  ["effort", "streaming"],
  '''input tokens             1,200
first stream event       0.6 s
first visible text       9.8 s     (thinking: 1,400 tokens)
last visible text       12.0 s     (text: 310 tokens)''')

q("5.2", "Small first, large when needed",
  "An invoice reader must reach 97% correct totals. The large model reaches 98% at $0.030 per invoice. The small one reaches 80% at $0.002. A check in code adds up the line items and compares them with the total. It flags every wrong result from the small model, plus 5% of all invoices that were in fact right. Which design meets the target at the lowest cost?",
  [("Run the small model on all invoices and send the 25% that are flagged to the large model, at about $0.0095 each with an accuracy above 97%.", "$0.002 + 25% x $0.030 = $0.0095. Unflagged results are right, and flagged ones reach 98%, so the total is about 99.5%.")],
  [("Run the large model on all invoices, because it is the only model that meets the target, and two models would add more cost for each invoice.", "It meets the target at $0.030, which is about three times the cost of the combined design."),
   ("Run the small model on all invoices and run it again on the 25% that are flagged, at about $0.0025 each, until the totals pass the check.", "The small model tends to fail on the same hard invoices, and nothing shows that repeats would reach the target."),
   ("Run both models on all invoices and keep the result when they agree, at about $0.032 each, because agreement is the strongest sign of accuracy.", "This costs more than the large model alone, and the code check already tells right from wrong.")],
  "A reliable, cheap check turns the small model's errors into a routing signal. Then do the arithmetic.",
  ["models", "pricing"])

q("5.2", "Which two tasks come before the move?",
  "A service is pinned to a model that will be retired in 60 days. The replacement uses a different tokenizer and rejects one request parameter that the service sends today. The service has a golden set, broken down by customer segment. Which TWO tasks must be finished before production traffic moves?",
  [("Send the service's real request shapes to the new model in a test environment, fix rejected parameters, and measure token counts and limits again.", "The rejected parameter would fail every call, and a new tokenizer changes cost and the fit in the context window."),
   ("Run the golden set on the new model, compare the results for each segment with the current ones, and adjust the prompts where a segment gets worse.", "Behaviour changes between releases. The comparison shows where, while there is still time to act.")],
  [("Rewrite all of the prompts from scratch for the new model, because prompts that were written for an older release do not work on a newer one.", "Many prompts carry over. The evaluation shows which ones need work, so a full rewrite adds risk without evidence."),
   ("Wait for the retirement date, because requests for the old model will be sent on to its replacement, which has been built to be compatible.", "Requests to a retired model fail. The stem also names a parameter that the replacement rejects."),
   ("Move all of the traffic on a quiet weekend and watch the error rate, because real requests are the only complete test of a new model's behaviour.", "The error rate would not reveal worse answers, and all customers would be exposed at once.")],
  "Two kinds of change are coming: what the API accepts, and how the model behaves. Each needs its own test.",
  ["migration", "develop_tests", "token_counting"])

q("5.3", "Turn forty costs the most",
  "An interactive agent has a 10,000-token fixed prefix and adds about 2,000 tokens per turn for 40 turns. Each request sends the whole history, and nothing is cached. Over a session, about 1.96 million input tokens are billed. A cache read costs 0.1 times the base price and a write 1.25 times. Which change saves the most on input without changing behaviour?",
  [("Cache the fixed prefix and also move a second breakpoint to the end of the history on each turn, so that every turn reads all earlier turns.", "Most of the tokens are repeated history. With rolling breakpoints, the input costs about 0.3 million token-equivalents, or 85% less.")],
  [("Cache the fixed prefix only, with one breakpoint after the system prompt and the tools, because this is the part which every request repeats.", "The prefix is 400,000 of the 1.96 million tokens, so this saves less than 20%."),
   ("Send the turns through the Message Batches API, because half the price on every token is a larger saving than a cache on a part of the input.", "An interactive agent needs each answer before its next step, so a batch does not fit. The saving would be 50% at most."),
   ("Remove the oldest turns once there are more than ten, so that the size of each request stays about the same from that point to the end.", "This would cut tokens, but the agent would lose information, so its behaviour could change.")],
  "Work out which tokens are repeated most: 40 x 10,000 for the prefix, against about 1.56 million for the growing history.",
  ["caching"])

q("5.3", "The same tools in a new order",
  "All users of an app have the same 25 tools. The tool definitions take 14,000 tokens and come before a cached system prompt. Cache reads are near zero, even for two requests sent one second apart with the same system prompt. The code that builds the request is shown below. Which change restores the cache reads?",
  [("Build the tool list in a fixed order, for example sorted by name, so that the start of the prefix is identical in every request that is sent.", "Tools come first in the prefix, and a Python set has no stable order. A different order makes a different prefix.")],
  [("Move the breakpoint from the system prompt to the last tool, so that the tools are cached by themselves and no longer depend on the prompt.", "The tools would still be in a different order on each request, so this entry would not be matched either."),
   ("Extend the lifetime of the cache to one hour, so that an entry with a given order of tools is still there when the same order comes up again.", "With 25 tools there are far too many possible orders for one to come up again in practice."),
   ("Shorten the tool descriptions, so that the tools take up fewer tokens and the system prompt makes up a larger part of the cached prefix.", "This lowers the cost a little and weakens tool selection, but the cache would still miss.")],
  "Same tools, same prompt, one second apart. The only thing left that can differ is the order.",
  ["caching"],
  '''enabled = set(user.tool_names)          # the same 25 names for every user
tools = [TOOL_DEFS[name] for name in enabled]
system = [{"type": "text", "text": PROMPT,
           "cache_control": {"type": "ephemeral"}}]''')

q("5.3", "Five thousand tokens to change one line",
  "A code-fix service sends a file to Claude and receives the whole corrected file. Average usage per call is 6,200 input tokens and 5,800 output tokens, with thinking excluded. Most fixes change fewer than five lines. Output costs five times as much as input per token. The team plans to add prompt caching. What would you advise?",
  [("Ask for only the changed sections in a structured form and apply them in code, because output makes up about 82% of the cost of each call.", "5,800 x 5 = 29,000 units for output against 6,200 for input. Caching can touch only the smaller part.")],
  [("Add the prompt caching as planned, because the input is the larger number of tokens and a cached read costs only a tenth of the base price.", "Input has slightly more tokens but only about 18% of the cost, and each file is different, so little of it would be read from a cache."),
   ("Lower `max_tokens` to 1,000, because the fixes are small and the limit will make Claude return only those lines that really need to change.", "The limit does not change what Claude tries to write. It would cut the returned files off."),
   ("Move to a smaller model tier, because the lower price per token applies to input and output alike, and most of the fixes are only a few lines.", "This might save money, but it risks the quality of the fixes and leaves 5,800 wasted tokens in each call.")],
  "Multiply the tokens by their price before choosing the lever.",
  ["pricing", "prompting"])
