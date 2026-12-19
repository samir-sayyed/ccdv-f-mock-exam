# Form E, domains 3-5
q("3.1", "Six tasks, one endless session",
  "A developer uses one Claude Code session for the whole day. In the morning they fix a bug in the payment code, then write a page for the help centre, then change a build script. In the afternoon, Claude mixes rules from the morning into new tasks, answers more slowly, and each message costs more. The tasks have nothing to do with each other. Which habit helps most?",
  [("Use `/clear` before each unrelated task and keep lasting rules in CLAUDE.md, because the files of a finished task only distract.", "Old files and decisions of a finished task only cost tokens and distract. Lasting rules belong in a file.")],
  [("Use `/compact` after each message, so that the session always contains a short summary of all the tasks from the whole of the day.", "The summary would still mix the tasks, and each compaction costs time and tokens."),
   ("Use a larger model in the afternoon, so that Claude can keep the rules of the different tasks apart although all are in the session.", "The irrelevant content would remain, and each message would cost even more."),
   ("Use a longer first message for each task, so that the new instructions have more text than the old ones that are still in the session.", "More text does not remove the old rules from the context.")],
  "Ask what the help page needs to know about the payment bug.",
  ["best_practices", "commands"])

q("3.1", "Back on my own machine",
  "A developer started a task as a cloud session from the phone. The session has changed the code and is waiting for a decision. Now the developer sits at the laptop, where the test database is, and wants to go on with the same conversation and the same changes in the terminal. `claude --resume` does not list the session. Which step is right?",
  [("Run `claude --teleport` in the repository, because it brings a cloud session with its conversation and its branch into the terminal.", "`--resume` lists only conversations that are stored on this machine. Teleport is the way from the cloud to the terminal.")],
  [("Run `claude --continue` in the repository, because it opens the latest session of the account, on whichever device it was started.", "It opens the latest conversation of this machine and does not know about cloud sessions."),
   ("Run `claude --cloud` in the repository, because it connects the terminal with the cloud session that was used most recently there.", "With a task description, this starts a new cloud session. It does not bring one back."),
   ("Run `/compact` on the phone and paste the summary in a new session, because the conversation in the cloud cannot be moved to a laptop.", "It can be moved. A pasted summary would lose details and the link to the changes.")],
  "Ask where the conversation is stored and which command reads from there.",
  ["cloud", "cc_sessions"])

q("3.1", "Edits without a question, but not the tests",
  "A developer works in the mode that accepts edits. Claude changes files without asking, as wanted. But it asks for permission each time before `npm test`, about 30 times a day. The developer trusts this one command, but not other commands such as `npm publish`. What is the best setting?",
  [("Add an allow rule for `Bash(npm test)` to the settings and stay in this mode, so that only this one command runs without a question.", "The mode covers edits and simple file commands. A rule adds exactly the one command that is trusted.")],
  [("Switch to the mode that skips all permission checks, so that the tests run without a question and the work is no longer interrupted.", "Then `npm publish` and every other command would run without a question as well."),
   ("Add an allow rule for `Bash(npm *)` to the settings, so that the tests and all the other commands of this program run without a question.", "This rule also covers `npm publish`, which the developer does not trust."),
   ("Add a line to CLAUDE.md that the tests are allowed, so that Claude knows the permission and no longer has to ask for it every time.", "The question comes from the permission system, which does not read CLAUDE.md.")],
  "One command, no more. Look for the setting that is exactly as wide as that.",
  ["permissions", "permission_modes"],
  '''$ claude --permission-mode acceptEdits
Edit  src/cart.ts                      done
Bash  npm test                         Allow this command? (y/n)''')

q("3.2", "Which two rules are in the right place?",
  "A team sorts its rules for Claude Code. (1) Never push directly to `main`, without any exception. (2) We use the word \"client\" and not \"customer\" in all texts. (3) The 12 steps for a database release, about once a month. (4) Run the linter after each edit. Which TWO assignments use the right mechanism?",
  [("Rule 1 as a deny rule or a PreToolUse hook, because \"without any exception\" needs a check that runs before the command is carried out.", "A hard limit belongs in a layer that blocks the action and does not depend on the model."),
   ("Rule 3 as a skill, because the steps are long and rarely needed, so they should be loaded only when somebody makes a database release.", "A skill keeps a procedure out of the context until it is used.")],
  [("Rule 2 as a PreToolUse hook, because the choice of a word has to be checked by a program each time before a tool may be started.", "This is a general convention for all texts and fits in CLAUDE.md. A hook on tool calls would not see every text."),
   ("Rule 4 as a line in CLAUDE.md, because Claude reads this file at the start of a session and then runs the linter after each edit.", "A step that must follow each edit is a case for a PostToolUse hook."),
   ("Rule 1 as a sentence in CLAUDE.md in capital letters, because a rule without any exception only needs to be written clearly enough.", "CLAUDE.md is context. It can be overlooked and does not block anything.")],
  "For each rule, ask: guarantee, general knowledge, or a procedure for some cases?",
  ["features", "hooks"])

q("3.2", "The helper lost its brakes",
  "A team has a subagent in `.claude/agents/` with the settings shown below. The hook checks each database command. The team moves the subagent into a plugin, to share it with other teams. There it works, but the hook no longer runs, and the subagent does not use the `plan` mode. There is no error message. What explains this?",
  [("Subagents from plugins ignore `hooks` and `permissionMode` for security reasons, so put the check in the plugin's own hooks or the settings.", "A plugin must not change permissions through a subagent. The check needs a place that is still supported there.")],
  [("Subagents from plugins run in the cloud, so the script of the hook has to be uploaded before it can check the commands on the database.", "They run in the same session as other subagents. No upload is involved."),
   ("Subagents from plugins need a higher version number, so the version of the plugin must be raised before the hook is loaded for the first time.", "The subagent was loaded. The two fields are ignored, whatever the version is."),
   ("Subagents from plugins use the hooks of the user, so each user has to turn on the hook in their own settings before it runs in the plugin.", "There is no switch that brings back the field in the plugin's subagent.")],
  "The same file in two places. Ask which fields a plugin is allowed to set.",
  ["subagents", "plugins_ref"],
  '''---
name: db-helper
description: Answers questions about the sales database
tools: Bash, Read
permissionMode: plan
hooks:
  PreToolUse:
    - matcher: Bash
      hooks: [{type: command, command: ./check-sql.sh}]
---''')

q("3.2", "Always the latest diff",
  "A skill `/summary` should write a short text about the current changes. Its first line is \"Look at the current changes with git and then summarise them.\" Sometimes Claude looks at only one file, or at the last commit in place of the current changes. The right command is always `git diff HEAD`. How can the skill make sure that Claude always gets the right data?",
  [("Put the command into the skill as an injected command with an exclamation mark, and then its output is in the text before Claude reads it.", "The line is replaced by the output of the command. Claude no longer has to decide which command to run.")],
  [("Put the sentence \"Be careful and check all the files\" into the skill, so that Claude takes more time to choose the right git command.", "Claude would still choose the command itself, with the same possible mistakes."),
   ("Put the output of the command into the skill file once, so that Claude has an example of what the current changes usually look like.", "The changes are different each time. The old output would be wrong at the next use."),
   ("Put the skill into a subagent with a larger model, and as a result the right command is found more often than by the model of the main session.", "The command is known. It does not have to be found.")],
  "The command never changes. Who should run it?",
  ["skills"])

q("4.1", "What does \"good\" mean?",
  "Two people and an LLM judge rate 100 answers of a support assistant with the instruction \"Give 1 to 5 points for quality.\" The three often differ by two points. One person values politeness, the other one completeness, and the judge prefers long answers. The team wants to use the judge for every release. What has to come first?",
  [("Replace \"quality\" by single criteria with an example for each level, so that all three raters measure the same, and then check agreement.", "As long as nobody has defined what is rated, each rater measures something else. Agreement must come before automation.")],
  [("Replace the two people by the judge at once, because a single rater always agrees with itself and so gives the most consistent results.", "The judge would be consistent in its preference for long answers."),
   ("Replace the scale from 1 to 5 by a scale from 1 to 100, because a finer scale shows the differences between three raters more clearly.", "The differences come from the unclear question and not from the scale."),
   ("Replace the 100 answers by 1,000 answers, because the differences between the raters become smaller when there are more answers to rate.", "With an unclear criterion, the disagreement stays the same for any number.")],
  "Three raters, three different questions in their minds.",
  ["develop_tests"])

q("4.1", "It calls the tool, but should it?",
  "A team has improved the description of a search tool, because Claude used it too rarely. The evaluation has 150 questions that all need a search. The rate of correct calls rose from 70% to 98%. After the release, the costs doubled, because Claude now also searches for greetings and simple sums. How should the evaluation have been built?",
  [("With questions that need the tool and others that must not use it, so that missed calls and needless calls both become visible in the result.", "A test with only one kind of case rewards a tool that is always called. Both errors have to be visible.")],
  [("With more questions that need a search, so that the rate of 98% is confirmed before the new description is released to all the users.", "All these questions call for the tool, so needless calls could still not appear."),
   ("With a judge that rates the quality of the answers, and as a result the team sees whether the answers have become better through the searches.", "The answers to greetings would still be fine. The needless call would stay hidden."),
   ("With a comparison of two search tools, so that the team can choose the one which Claude calls more often for the same 150 questions.", "\"More often\" is not the goal, as the result after the release shows.")],
  "What would a tool score in this test that is called every single time?",
  ["develop_tests", "define_tools"])

q("4.1", "Better in the test, unchanged in life",
  "A shop's assistant gets a new prompt. In the offline evaluation, the rate of correct answers rises from 84% to 91%. The goal of the change was that fewer customers call the hotline. Four weeks after the full release, the number of calls is the same, but there was also a price campaign at that time. How can the team find out whether the prompt helps?",
  [("Give the old and the new prompt to random groups at the same time and compare their calls, because the campaign then affects both groups.", "Both groups see the same campaign. The remaining difference comes from the prompt, and it is measured on the real goal.")],
  [("Repeat the offline evaluation with a larger number of cases, because a more exact rate of correct answers also shows the effect on calls.", "The offline rate says nothing about whether customers call the hotline."),
   ("Compare the calls of this month with those of the same month last year, because the season is the same and only the prompt has changed.", "Many other things have changed as well, such as the campaign and the number of customers."),
   ("Ask the assistant at the end of each chat whether it has solved the problem, because it knows best which customers will still call later.", "The assistant cannot know what the customers do afterwards.")],
  "Two changes at the same time. How can they be separated?",
  ["develop_tests"])

q("4.1", "Good on average, bad in one language",
  "Before a release, a team runs 400 test cases once and gets 93%. The target is 90%. The result is reported as one number. Two weeks later, users of the Portuguese version complain. The team finds that only 12 of the 400 cases are in Portuguese, and that 6 of these 12 had failed. Portuguese makes up 20% of the real traffic. What is the best change to the process?",
  [("Build the set with enough cases for each important group and a target for each, so that a weak group can no longer hide in the average.", "The average hid a group with 50% errors. With enough cases and its own target, such a group stops the release.")],
  [("Raise the target for the average from 90% to 95%, so that weak groups can no longer be hidden behind the result of the other cases.", "With 12 of 400 cases, even a group with 50% errors costs only 1.5 points."),
   ("Remove the cases in Portuguese from the set, because 12 cases are too few for a reliable statement and only distort the total result.", "Then the weak group would be completely invisible."),
   ("Run the same 400 cases three times, because the mean of three runs is more reliable and would have shown the problem before the release.", "The share of the cases would stay the same, and so would the hidden result.")],
  "Calculate how much the 12 cases can change the total.",
  ["develop_tests"])

q("4.2", "The first block is not the text",
  "A service worked for months. Then the team turned on thinking for more difficult questions. Since then, some requests fail in the line shown below with `AttributeError: 'ThinkingBlock' object has no attribute 'text'`. Other requests work. The API reports no errors, and the answers are complete in the log. Which layer has the fault, and what is the correction?",
  [("The parsing in the app, which must look for blocks of type `text`, because with thinking the first block is not always the answer.", "The content is a list of typed blocks. With thinking, another block can come first.")],
  [("The API, which returns the blocks in the wrong order, so the request must be repeated until the text is the first block in the list.", "The order is right. Thinking comes before the answer."),
   ("The prompt, which must tell Claude to write its answer before it starts to think, so that the text block is the first one in the list.", "The order of the blocks is given by the API and not by the prompt."),
   ("The model, which is too weak for difficult questions, so a larger one must be used that can answer them without thinking about them.", "The answers are complete. Only the reading of the response fails.")],
  "The log has the answer, and the app does not find it.",
  ["messages", "thinking"],
  '''response = client.messages.create(**request)
answer = response.content[0].text      # AttributeError''')

q("4.2", "Right tool, old price",
  "An assistant tells a customer the price of 49 euros. The right price is 59 euros. The trace is shown below. The price was changed this morning. The same question gives the right answer in the evening. The prompt and the model have not been changed for weeks. Where is the fault, and what should be changed?",
  [("In the tool's cache, which returned an old price, so shorten its lifetime or empty it for each article whose price has been changed.", "Claude repeated what the tool returned. The trace shows a hit in the cache with an age of nine hours.")],
  [("In the model, which remembers a price from its training, so tell it in the prompt that it must use only the prices from the tool.", "Claude did use the price from the tool. It was the tool that was out of date."),
   ("In the prompt cache, which returned an old answer, so turn caching off for all questions that are about the price of an article.", "The prompt cache stores the processed input. It never returns an old answer."),
   ("In the tool's description, which does not say that prices can change, so add this to it, and as a result Claude calls the tool two times.", "The second call would get the same stored value.")],
  "Follow the number 49 from the end to its origin.",
  ["guide", "caching"],
  '''user    "How much is the blue lamp?"
call    get_price(article="L-204")
tool    source=cache age=9h10m  -> {"price": 49, "currency": "EUR"}
claude  "The blue lamp costs 49 euros."''')

q("4.2", "Only when nobody is looking",
  "An extraction service works well in tests with single documents. In production, about 4% of the results have fields from a different document. The logs show that the prompt for these requests contains two documents. The service builds each prompt from a template and fills it from a shared buffer. Model, prompt text and schema are the same in both environments. What should be examined first?",
  [("The code that fills the template, because the prompt itself is already wrong, so the fault is there before Claude gets the request.", "Claude extracts what it is given. The log shows the mix-up in the input, and the shared buffer is the obvious suspect.")],
  [("The schema of the output, because strict fields would stop Claude from taking over a value which belongs to another document.", "A schema checks the form. A value from the wrong document has the right form too."),
   ("The choice of the model, because a larger one can tell two documents apart and then uses only the one that belongs to the request.", "Claude cannot know which of the two was meant, and the second one should not be there."),
   ("The wording of the prompt, because a clear rule such as \"use only one document\" keeps fields from different documents apart.", "This would hide the fault in the code, and Claude might choose the wrong document.")],
  "Find the first place at which the data are wrong.",
  ["guide", "develop_tests"])

q("5.1", "Twenty names that sound the same",
  "A marketing team needs 20 different names for a new drink. A script sends the same request 20 times: \"Suggest a name for a fruit drink.\" Twelve of the answers are nearly the same. The team wants a broad choice of ideas and can work with any output format. Which change leads most reliably to different names?",
  [("Ask for 20 clearly different names in one request, with several directions to cover, and as a result Claude can see what it has already used.", "Separate requests do not know about each other, and each one tends to the most likely answer. In one request, the names can be kept apart.")],
  [("Send the request 60 times in place of 20, and delete names that appear twice, so that 20 different ones are left over in the end.", "This triples the cost, and the rest will still be close to the same idea."),
   ("Send the 20 requests at the same moment, and as a result the model cannot remember the names that it has suggested in the requests before.", "The model never remembers earlier requests. This is the reason for the repetition."),
   ("Send the requests with a larger `max_tokens`, so that Claude has more room for each name and is less likely to repeat a short one.", "A name needs only a few tokens. The limit has no effect on the variety.")],
  "What does request 13 know about requests 1 to 12?",
  ["prompting", "messages"])

q("5.1", "The limit is not a wish",
  "A developer wants reports of about 800 words and sets `max_tokens` to 1,100. Some reports have 500 words, and others stop in the middle of a sentence. The developer asks why Claude does not plan its text to fit the limit. No length is named in the prompt. What is the right explanation, and what should be done?",
  [("The limit only cuts the output and is no target for the text, so name the length in the prompt and set the limit clearly above it.", "Claude plans by what the prompt says. `max_tokens` is a safety limit that should rarely be reached.")],
  [("The limit is a target that Claude can miss by 30%, so set it to 800 tokens, and the average length will then be right in most cases.", "The limit does not steer the length. More reports would be cut off."),
   ("The limit counts the input as well, so shorten the prompt, and then more of the 1,100 tokens are left for the text of the report.", "`max_tokens` counts only the output."),
   ("The limit works only with streaming, so turn on streaming, so that Claude can see during the writing how many tokens are still left.", "Streaming changes how the text is sent and not how it is planned.")],
  "Where could Claude have read that 800 words were wanted?",
  ["stop_reasons", "prompting"])

q("5.1", "It will learn from this, won't it?",
  "A support team corrects Claude's answers in the chat: \"No, the warranty is three years.\" In this chat, Claude then answers correctly. The team expects that other chats will also be right after some corrections. After a month, new chats still say two years. The answer comes from an old document in the system prompt. What should the team know, and do?",
  [("A correction works only inside its own conversation, so change the document in the system prompt, which each new chat reads again.", "The model does not learn from use. What should hold in every chat has to be in the input of every chat.")],
  [("A correction works only after many repetitions, so have the team correct the same point in at least 100 chats until it is learned.", "The number of corrections makes no difference to other conversations."),
   ("A correction works only for the same user, so have each customer tell Claude the right warranty at the beginning of the conversation.", "Customers cannot be the source of the company's warranty."),
   ("A correction works only with a higher effort level, so raise it, and then Claude thinks about what it was told in the earlier chats.", "Earlier chats are not part of the request, whatever the effort level is.")],
  "What does a new chat contain, and what does it not contain?",
  ["messages", "models"])

q("5.2", "Where do you begin?",
  "A team has a new idea: Claude should compare technical drawings with delivery lists. Nobody knows whether this is possible at all. One developer wants to start with the smallest model, because the budget for production is tight. Another wants to write a month of prompts first. There are 60 examples with known results. Which procedure is best?",
  [("Test with a very capable model whether the task can be solved, then try smaller ones on the same 60 cases until the target is missed.", "A failure with a small model would not show whether the idea is bad or the model is too weak. First show that it works, then save.")],
  [("Test with the smallest model only, and give up the idea when it fails, because production cannot pay for a larger model in any case.", "A failure would not say whether the task can be solved, and the cost of a larger model is not yet known."),
   ("Test without examples and with all models at once, and choose the one whose answers look most convincing to the team in a meeting.", "There are known results. An impression from a meeting is a weaker measure."),
   ("Test only after the prompts have been improved for a month, because each model gives the same results when the prompt is good enough.", "Models differ even with a good prompt, and a month is spent before the first result.")],
  "Two questions: is it possible, and how cheap can it be? Put them in order.",
  ["models", "develop_tests"])

q("5.2", "Same price, higher bill",
  "A company moves a service to a newer model with the same price per token. The prompts are unchanged. The bill rises by 22%, and some long documents now exceed limits that fitted before. The quality is better. The developers suspect an error in the bill. The migration guide says that the new model uses a different tokenizer. What should they do?",
  [("Count typical requests again for the new model and adjust budgets and limits, because the same text can have more tokens on another model.", "The same text can have a different number of tokens on another model. Estimates have to be made for each model.")],
  [("Ask for a correction of the bill, because the same text has the same number of tokens in every model and so must cost the same.", "The number of tokens depends on the tokenizer, which can change with a model."),
   ("Cut all documents by 22%, because the new model reads more text than the old one and can therefore do without a part of the content.", "The text is the same. Cutting it could remove important content."),
   ("Turn on the batch service for all requests, because it uses the old way of counting and so brings back the earlier number of tokens.", "The batch service gives a discount. It does not change how tokens are counted.")],
  "The price per token is the same. What else is in the calculation?",
  ["migration", "token_counting"])

q("5.3", "Thirty measurements between two requests",
  "An assistant watches a machine. Between two requests, the app adds about 30 small text blocks with measurements to the conversation. The code sets one cache breakpoint on the last block of each request. Earlier blocks are never changed, and the rounds follow each other within seconds. Nevertheless, `cache_read_input_tokens` is zero in most rounds. The data are shown below. What is the cause, and what is the correction?",
  [("The last stored entry is more than 20 blocks behind the new breakpoint, so set one more breakpoint in between in each of the rounds.", "The search for an earlier entry goes back only about 20 blocks. A breakpoint closer to the old entry finds it.")],
  [("The entry has expired between two of the rounds, so choose the lifetime of one hour, so that it is still there for the next request.", "The rounds follow each other within seconds, so the normal lifetime is long enough."),
   ("The blocks are too small for the cache, so wait until there are 100 of them, and then the minimum length for an entry is reached.", "The minimum length applies to the whole prefix, which is long enough, as the written tokens show."),
   ("The measurements are never stored, so move the breakpoint to the system prompt, which is the only part that the cache can hold.", "Blocks in messages can be cached. This would give up the cache for the growing conversation.")],
  "Count the blocks between the two breakpoints.",
  ["caching"],
  '''round  blocks in total  breakpoint on  cache_read  cache_creation
1             31              31              0          18,000
2             62              62              0          37,000
3             93              93              0          55,000''')

q("5.3", "A workspace for each customer",
  "A company gives each of its 300 customers a workspace of their own. All of them use the same 30,000-token system prompt with a cache breakpoint. Each customer sends one request about every 20 minutes. The dashboard shows almost only cache writes. A colleague says that 300 customers with the same prompt must lead to many cache reads. What is the right reading?",
  [("The cache is separate for each workspace, so each customer needs an entry of their own, which has expired before the next request.", "On the Claude API, entries are not shared between workspaces. With 20 minutes between two requests, the five-minute lifetime is too short, and the one-hour option is worth testing.")],
  [("The cache is shared by all the workspaces, so the system prompts must differ in some character, which should be found and corrected.", "Entries are not shared between workspaces, even when the text is exactly the same."),
   ("The cache is limited to 100 workspaces, so 200 of the customers get no entry at all and should be moved to a second organisation.", "There is no such limit, and a second organisation would not share entries either."),
   ("The cache stores a prompt only after ten uses, so the customers have to send more requests before the first reads can be expected.", "An entry is written at the first use.")],
  "Two questions: who may read an entry, and how long does it live?",
  ["caching", "workspaces"])

q("5.3", "The largest saving first",
  "A nightly job writes a report for each of 5,000 shops. A report has 20,000 tokens of shared instructions, 1,000 tokens of data about the shop, and 600 tokens of output. The results are needed in the morning. Nothing is cached, and all requests are sent in the normal way. Which TWO measures bring the largest saving without changing the reports?",
  [("Put the shared instructions first with a cache breakpoint after them, because they make up most of the input and are the same each time.", "About 95% of the input repeats. Reading it from the cache costs a small part of the normal price."),
   ("Send the requests through the Message Batches API, because the reports can wait until the morning and all the tokens then cost half.", "There is enough time, and the discount applies to input and output.")],
  [("Cut the reports to 300 tokens, because output tokens are the most expensive ones, and half of the output saves half of the total cost.", "This changes the reports, and the output is only a part of the cost."),
   ("Join the data of 50 shops in one request, because the shared instructions are then sent 50 times less often than they are at present.", "This changes the task and can mix up shops. Caching gives most of the saving without this risk."),
   ("Send the requests one after another and not in parallel, because requests that do not overlap are charged at a lower price at night.", "There is no such night price, and the order does not change the cost.")],
  "Which part repeats, and how much time is there?",
  ["caching", "batch"])
