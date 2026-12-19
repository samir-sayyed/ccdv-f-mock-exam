# Form D, domains 3-5
q("3.1", "Look first, then touch",
  "A developer has to change the login flow in a code base that they do not know. They want Claude Code to read the code, ask questions and propose an approach. Not a single file may be changed until they have agreed to the approach. Their usual mode accepts file edits automatically. What is the best way to start?",
  [("Start in plan mode and switch to a mode that allows edits after the plan is accepted, so that Claude can only read and propose until then.", "Plan mode is made for exploring before changing. The agreement is the point at which editing begins.")],
  [("Stay in the usual mode and ask Claude not to change anything yet, because it follows an instruction in the prompt in nearly all cases.", "The mode would accept an edit at once if Claude made one. The developer wants certainty."),
   ("Use the mode that skips all the permission checks, because Claude can then read each file without a question and finishes its plan sooner.", "This mode also allows every change, which is the opposite of what is wanted."),
   ("Stay in the usual mode and use `/rewind` afterwards, because each change that was made too early can be taken back with a single command.", "The rule is that nothing changes before the agreement. Undoing a change is not the same.")],
  "Look for the setting that matches \"explore, propose, wait\".",
  ["permission_modes"])

q("3.1", "A progress bar for the headless run",
  "A company builds a web page that starts `claude -p` on a server. Runs take several minutes, and the page should show live which tool is being used and what Claude is writing. Today the page gets one JSON object when the run has ended. Which change gives the page the data that it needs?",
  [("Use `--output-format stream-json --verbose` and read one event per line, because events arrive during the run and not only at its end.", "This format sends events as they happen. The single JSON object exists only at the end.")],
  [("Keep `--output-format json` and read the file with the result every second, so that the page can show each part as soon as it is there.", "The result is written once, at the end. There is nothing to read before that."),
   ("Use `--output-format text` and look for tool names in the text, and as a result the page can guess which of the tools is being used at the moment.", "The text format gives the final answer and does not report tool calls."),
   ("Keep `--output-format json` and show the error output, so that the page can display the log lines that are meant for a developer.", "Log lines have no stable structure for a program. A documented event format exists.")],
  "Compare when each format delivers its data.",
  ["headless", "cli"],
  '''$ claude -p "Update the changelog" --output-format json
(three minutes without any output)
{"type": "result", "subtype": "success", "num_turns": 14, "result": "..."}''')

q("3.1", "When is it safe to skip the prompts?",
  "A team wants to let Claude Code upgrade a library in 60 repositories overnight without any permission prompts. One engineer wants to use `bypassPermissions` on a laptop that holds cloud credentials. Which TWO conditions should be met before this mode is used?",
  [("The runs take place in isolated containers that contain only the repository and have no access to the engineer's files and credentials.", "Without prompts, the environment is the main protection. What is not there cannot be damaged or leaked."),
   ("Network access is limited to the hosts that the upgrade needs, and the results arrive as pull requests that people review before a merge.", "This limits what can leave the container and keeps a person between the run and the main branch.")],
  [("The prompt says that Claude must not touch anything outside the repository, so that the missing prompts are replaced by a clear instruction.", "An instruction is no replacement for isolation, above all when foreign code and texts are read."),
   ("The engineer stays awake and watches the output of all the runs, so that a harmful command can be stopped as soon as it appears there.", "Nobody can watch 60 runs, and a harmful command is over before someone reacts."),
   ("The laptop has a recent backup, so that each of the files which Claude has deleted or changed by mistake can be restored in the morning.", "A backup restores files. It does not bring back credentials that have been copied.")],
  "The prompts are gone. Ask what still limits the damage.",
  ["permission_modes", "sandboxing"])

q("3.2", "Every file formatted, every time",
  "A team wants each file that Claude Code edits to be formatted with `prettier`. The rule is in CLAUDE.md, and Claude follows it most of the time. In long sessions it is forgotten, and the CI check fails. The formatting takes less than a second and needs no judgement. What is the right mechanism?",
  [("A PostToolUse hook with a matcher for `Edit|Write` that runs the formatter on the changed file, because a hook runs after every such call.", "A fixed step without judgement belongs in code that always runs.")],
  [("A skill named `format-files` with a good description, because Claude then loads the rule again each time that it has changed some files.", "Whether the skill is used would still be Claude's decision."),
   ("The same rule at the top and at the end of CLAUDE.md, because a rule that stands in two places is less likely to be forgotten in a session.", "This may help somewhat, but \"each file\" needs a guarantee."),
   ("A subagent that formats all the files at the end, because it starts with an empty context and so cannot forget the rule on formatting.", "Someone would still have to start it, and a model is not needed for this step.")],
  "\"Each file\", no judgement, less than a second.",
  ["hooks", "features"])

q("3.2", "It works in my plugin folder",
  "A plugin has the files shown below. On the author's machine it works. After colleagues install it from the marketplace, the hook reports that `check.sh` was not found. The author starts Claude Code with `--plugin-dir` from the repository. The permissions of the file are right. What is the cause, and what is the correction?",
  [("Only the plugin's own folder is copied when it is installed, so the script has to be moved into this folder and the path corrected.", "The variable points to the installed copy, and next to it there is no shared folder. That folder exists only in the author's repository.")],
  [("The colleagues have an older shell, so the script has to be written again without any commands that only the author's machine supports.", "The message says that the file was not found. It was never started."),
   ("The marketplace has not finished its update, so the colleagues have to install the plugin once again on the day after it was released.", "The plugin is installed. Its reference points to a place outside its folder."),
   ("The variable points to the project's folder, so each of the colleagues has to create a folder named `shared` next to their project.", "The variable points to the plugin and not to the project, so the new folder would not be found.")],
  "Follow the two dots, starting from the place where the plugin was installed.",
  ["plugins_ref", "plugins"],
  '''repo/
  shared/check.sh
  lint-plugin/
    .claude-plugin/plugin.json
    hooks/hooks.json      "command": "${CLAUDE_PLUGIN_ROOT}/../shared/check.sh"''')

q("3.2", "The server that only one person has",
  "A developer added an MCP server for the team's test database with `claude mcp add testdb ...` and no further option. It works for them in this project. A colleague clones the repository and does not see the server. The team wants everyone who works in this repository to have it, without any password in Git. What should the developer do?",
  [("Add it again with `--scope project` and an environment variable for the password, so that the committed `.mcp.json` file holds no secret.", "The default scope is private to the developer. The project scope is shared through the repository, and the variable keeps the secret out.")],
  [("Add it again with `--scope user`, because this scope makes a server available to all the users who work in the same repository.", "The user scope means all projects of one user. It is not shared with other people."),
   ("Write the command into CLAUDE.md, because Claude then adds the server by itself at the start of the first session of each colleague.", "CLAUDE.md is guidance and not a place for configuration, and the result would depend on each session."),
   ("Commit the file `~/.claude.json` from the home folder, because it contains the server and all the other settings that a colleague needs.", "This file holds personal data and settings. It must not be shared.")],
  "Ask where the command has stored the server when no scope is given.",
  ["cc_mcp"])

q("4.1", "The judge that likes its own style",
  "A team compares two prompts for customer letters. One runs on the model that is also used as the judge, and the other on a different model. The judge prefers the first one in 71% of the cases. Four customer service experts, who do not know which letter comes from where, prefer the second one in 60% of the same cases. What should the team do?",
  [("Trust the experts for now, and use another model as the judge once it agrees with them, because a judge can favour texts in its own style.", "A judge can favour texts in its own style. Its ratings are useful only when they match those of people.")],
  [("Trust the judge, because it has read all of the letters with the same rubric, while the four experts may have had different personal tastes.", "The experts rated without knowing the source. A judge that is always the same can be wrong in the same way each time."),
   ("Take the average of both results, because the judge and the experts have different errors, which cancel each other out in the average.", "The average of a distorted and a careful measurement is still distorted."),
   ("Repeat the comparison with ten times as many letters, because a difference between the judge and the experts disappears in a larger sample.", "A preference for its own style is not a matter of chance and stays in a larger sample.")],
  "Ask who wrote the letters that the judge prefers.",
  ["develop_tests"])

q("4.1", "The answer was in the question",
  "An evaluation gives a model 200 support cases and checks whether it finds the right category. The score is 99%. In production it is 78%. An engineer looks at the test prompts and finds the line shown below in each of them. The cases themselves are real and recent. What is wrong, and what comes next?",
  [("The expected category is part of the prompt, so remove everything from the input that production does not have, and then measure again.", "The model could copy the answer. A test input must contain only what the system will have in real use.")],
  [("The test has too few cases, so collect at least 2,000 of them, because a score of 99% on only 200 cases is not reliable enough to use.", "The difference of 21 points has a visible cause. More cases with the same line would give the same score."),
   ("The model is not the same as in production, so compare the versions first, because a different model explains a gap of this size best.", "Nothing points to another version, and the line in the prompt explains the score."),
   ("The cases are too recent, so use older ones, because the model may have seen the newest cases while it was being trained on public data.", "Private support cases are not public data, and recent ones are the least likely to be known.")],
  "Read the prompt as the model would, and look for the easiest way to the right answer.",
  ["develop_tests"],
  '''<case id="1182" queue="billing" expected="billing">
  I was charged twice for March. Please help.
</case>
Which category fits? Answer with one word.''')

q("4.1", "One number hides three goals",
  "A team rates its assistant with one score from 1 to 10. Version B has 8.1 and version A has 7.9, so B is released. Afterwards, complaints about wrong medical information double. Later the team finds that B is much friendlier and slightly less correct. How should the evaluation be changed?",
  [("Score correctness, safety and tone separately with a minimum for each, so that a gain in one of them cannot make up for a loss in another.", "One number mixes goals of different weight. Minimum values keep a pleasant tone from hiding wrong content.")],
  [("Use a scale from 1 to 100 for the one score, so that a small loss in correctness becomes visible as a difference of several points.", "A finer scale still mixes the goals. The friendlier tone would again hide the loss."),
   ("Ask three judges for the one score and use their average, so that a single judge who likes friendly answers has less influence on it.", "All three would still weigh tone against correctness in a way that nobody has defined."),
   ("Release a version only when its score is at least one point higher, and as a result small differences like this one no longer decide a release.", "A large gain in friendliness could reach one point and still hide wrong content.")],
  "Ask what the 0.2 points consist of.",
  ["develop_tests"])

q("4.1", "The bug that came back",
  "In March, a support assistant told customers a wrong cancellation period. The team corrected the prompt on the same day. In July, after two other prompt changes, the same error appeared again and was noticed only through complaints. The evaluation set has 300 cases and is run before each release. What was missing?",
  [("The failed cases from March should have been added to the evaluation set, and as a result each later change is tested against this error again.", "A correction without a test can be lost without notice. Each incident should leave a case behind.")],
  [("The prompt should have been protected against changes after March, so that nobody could remove the correction without a second approval.", "Prompts have to change. The problem was that nobody could see the effect of the change."),
   ("The evaluation should have been run every day and not only before a release, so that an error is found on the day on which it appears.", "The set does not contain this case, so it would have passed on each day."),
   ("The correction should have been written in stronger words in March, and then later changes of the prompt could not weaken its effect.", "Strong words give no signal when they stop working.")],
  "The 300 cases were run and passed. Ask why.",
  ["develop_tests"])

q("4.2", "A hundred times too much",
  "An agent refunds customers through a tool. In the trace of a wrong refund, the customer asked for 45 euros, and Claude called the tool as shown below. The payment system then paid out 45 cents. In other cases, a colleague's agent paid 100 times too much with another tool. What is the most direct correction?",
  [("Say in the name and the description of the parameter which unit it expects, such as `amount_cents`, and check the amount in the tool.", "The definition leaves the unit open, so Claude has to guess. A clear name removes the question, and a check catches the rest.")],
  [("Add a rule to the system prompt that Claude must think carefully about amounts of money before it makes a call to any one of the tools.", "Careful thought does not tell Claude which unit the tool expects."),
   ("Have Claude call the tool twice with the same amount, and then the payment system can compare the two calls and notice a difference.", "Both calls would have the same wrong unit."),
   ("Move the agent to a larger model, because a more capable model knows that payment systems usually work with the smallest unit of money.", "\"Usually\" is a guess. The tool should say what it needs.")],
  "Read the tool definition and ask whether 45 means euros or cents.",
  ["define_tools", "guide"],
  '''definition  refund(order_id: string, amount: number)  "Refunds an order"
call        refund(order_id="A-771", amount=45)
tool log    paid out: 0.45 EUR''')

q("4.2", "Good pieces, missing sentence",
  "A help assistant answers \"Returns are possible within 30 days\" but leaves out \"except for opened software\". The help page has both sentences, one after the other. The search log shows that the passage which was sent to Claude ends after the first sentence. The search found the right page at rank 1. Which component needs the correction?",
  [("The way pages are cut into passages, so that a rule and its exceptions stay together, for example with larger or overlapping passages.", "The search found the right place, and Claude used what it was given. The second sentence was cut off before both steps.")],
  [("The ranking of the search, so that the right help page appears higher in the list and is sent to Claude before all of the other pages.", "The right page is already at rank 1."),
   ("The prompt for the answer, so that Claude always mentions possible exceptions, even when the passage does not contain any of them.", "Claude would have to invent exceptions or add vague warnings to every answer."),
   ("The model that writes the answer, so that a more capable one can notice that the passage is incomplete and knows the missing exception.", "The model cannot know the company's rule, and the passage looks complete.")],
  "Compare the page, the passage and the answer. Between which two is the sentence lost?",
  ["develop_tests", "hallucinations"])

q("4.2", "\"Tomorrow\" was last year",
  "A booking assistant understands \"next Friday\" wrongly in about a third of the cases and once suggested a date in the past year. Dates such as \"14 March 2027\" always work. The system prompt describes the tone and the booking rules. No date appears in the request. A tool creates the booking. What is the cause, and what is the correction?",
  [("Claude does not know today's date, so send the current date and the user's time zone, and have the tool refuse dates that are in the past.", "Relative dates need a reference. The app knows it, and the check in the tool catches mistakes that remain.")],
  [("Claude cannot calculate with dates, so ask users to enter only full dates, and refuse each message that contains a relative date.", "The calculation is not the main problem. Without a reference nobody could solve it."),
   ("Claude's training data is too old, so move to the newest model, which knows the current date because it was trained a short time ago.", "No model knows the date of the request from its training."),
   ("Claude prefers dates from its examples, so remove all examples from the prompt, and as a result no old date can appear in a suggestion any more.", "The stem says that there is no date in the request, so there are no such examples.")],
  "Try to say what date \"next Friday\" is, with only the text of the request.",
  ["guide", "prompting"])

q("5.1", "Nine seconds for one line",
  "An app asks Claude for a product description and shows only the title at first. The whole answer has about 900 tokens and takes nine seconds. The input has 400 tokens. Users leave the page before the title appears. A developer plans to shorten the input to 200 tokens. Which change helps the users most?",
  [("Stream the response and ask for the title first, because the time grows mainly with the output, and the title can then be shown at once.", "Output is produced token by token. With streaming, the first line arrives long before the last one.")],
  [("Shorten the input as planned, because the model has to read all of the input before it can begin to write the first word of the title.", "Reading 400 tokens takes very little time. The 900 output tokens take the nine seconds."),
   ("Turn on prompt caching for the input, because a cached input is read faster and the title then appears in a fraction of the present time.", "The input is too short to matter or to be cached, and the output takes the time."),
   ("Send the request through the batch service, because it handles many requests at the same time and so makes the single answer faster.", "Batch processing can take hours. It lowers the price and not the waiting time.")],
  "Ask which part of the request takes the nine seconds.",
  ["streaming", "messages"])

q("5.1", "The same text, a third more tokens",
  "A company translates its English prompts and documents into Thai for a new market. The texts say the same, but some requests now exceed the context limit, and the cost per request rises. The team had estimated the size with a rule of four characters per token. What is the right conclusion?",
  [("The number of tokens depends on the language, so count real requests with the token counting endpoint and plan limits for each market.", "Tokenisation differs between languages. A rule of thumb from English text does not hold for Thai.")],
  [("The number of tokens depends only on the meaning, so the translation must contain additional content that should be found and removed.", "Tokens are pieces of text and not units of meaning. The same content can need more of them."),
   ("The number of tokens is the same, so the API must count the Thai text twice, and the team should report this as an error in the bill.", "There is no double counting. The text really has more tokens."),
   ("The number of tokens depends on the model's country settings, so the team has to choose a region that supports the Thai language first.", "There is no such setting that changes how a text is split into tokens.")],
  "The estimate came from English text.",
  ["token_counting"])

q("5.1", "Longer thinking, the same labels",
  "A team sorts short messages into five clear groups. At low effort, 97% are right and an answer takes 0.8 seconds. Someone sets the effort to the highest level \"to be safe\". Now 97% are right, the answer takes 6 seconds, and the cost per message has risen several times. What does this result show?",
  [("The task does not need deep reasoning, so use the lowest level that meets the target, and keep higher levels for tasks that gain from them.", "Effort is a trade between quality, time and cost. Here there is no gain in quality to pay for.")],
  [("The highest level needs time to show its effect, so keep it for some weeks, because the quality increases with the number of messages.", "The model does not learn from the messages that it handles."),
   ("The low level was measured wrongly, so repeat the test, because a higher level always leads to more right answers for each type of task.", "More thinking helps where a task needs it. It is no general guarantee."),
   ("The five groups are too simple for the model, so use a smaller number of examples, because examples make the thinking take much longer.", "The time comes from the effort level that was changed and not from the examples.")],
  "One value stayed the same and two got worse.",
  ["effort", "adaptive"])

q("5.2", "The letter with a date in it",
  "Anthropic announces that a model which a company uses in four services will be retired on a certain date in some months. All four services work well. A manager says: \"We change nothing that works. If there are problems after that date, we will react.\" What should the developer answer?",
  [("Requests to a retired model fail, so test the recommended successor on your evaluation set now and move the services one after another.", "A retirement is a fixed end and not a recommendation. The time before it is meant for testing and for a gradual change.")],
  [("Requests to a retired model are passed on to its successor without notice, so it is enough to check the quality some days after that date.", "They are not passed on. They end with an error."),
   ("Requests to a retired model go on working at a higher price, so the manager only has to compare this price with the cost of a change.", "After the retirement, the model is no longer available at any price."),
   ("Requests to a retired model work for companies that pinned the version, so it is enough to add the exact model name in the four services.", "A pinned name makes sure that the model does not change. It does not keep the model alive.")],
  "Ask what happens to a request on the day after the date.",
  ["deprecations", "migration"])

q("5.2", "One model for five steps?",
  "A document workflow has five steps. The trace below shows the quality of each step with a small and with a large model, and the share of the total cost today, when the large model does everything. The target for each step is 95%. Which plan saves the most and still meets the target?",
  [("Use the small model for the first, second and fifth step, keep the large one for the third and fourth, and test the whole workflow again.", "The small model meets the target in three steps, which make up 70% of the cost. The final test checks how the steps work together.")],
  [("Use the small model for all five steps, because its average quality over the five steps is close enough to the target of 95% for each step.", "The target applies to each step, and two of the steps are clearly below it."),
   ("Use the large model for all five steps, because a workflow with two models is harder to maintain than a workflow that has only one model.", "This gives up the saving in three steps that do not need the large model."),
   ("Use the small model for the third and fourth step, because these two steps are hard, and several fast attempts are worth more than one.", "These are exactly the two steps in which the small model misses the target.")],
  "Go through the table line by line and compare the small model with the target.",
  ["models", "pricing"],
  '''step               small   large   share of cost
1 detect language    99%     99%        5%
2 extract fields     96%     97%       40%
3 check the clauses  81%     96%       20%
4 assess the risk    77%     95%       10%
5 write summary      95%     97%       25%''')

q("5.3", "The tool that arrived in the middle",
  "A chat app adds tools to the request when the user opens a new area of the app, for example `create_invoice` in the area \"Finance\". Conversations are long, and the cache usually works well. Each time that an area is opened, one request becomes slow and expensive, and `cache_read_input_tokens` falls to zero. What explains this, and what helps?",
  [("Tools stand at the start of the cached prefix, so a change there makes all that follows invalid. Keep the tool list stable from the start.", "The order is tools, system, messages. A change at the front affects everything after it. Tools that are rarely needed can be loaded later through tool search.")],
  [("New tools are checked by the API before they are used for the first time, so send each of them once in a short request before it is needed.", "There is no such check that would explain the empty cache."),
   ("The conversation has become too long for the cache, so delete the oldest messages whenever the user opens one of the areas in the app.", "The cache works until the tools change. Deleting messages would change the prefix as well."),
   ("The cache entry has expired while the user opened the area, so choose the longer lifetime, which keeps an entry for a full hour.", "The fall happens at each change of area, however fast it is. The lifetime is not the cause.")],
  "Recall the order in which the parts of a request form the prefix.",
  ["caching", "tool_search"])

q("5.3", "Two discounts at once",
  "Every night, a company checks 30,000 contracts against the same 40,000-token rule book. The results are needed by the next evening. Today, each request is sent normally and without caching. The team wants the lowest price without a change in the results. Which plan is the best?",
  [("Send batches with the rule book first and a one-hour cache breakpoint after it, because the two discounts can be combined in one request.", "The two discounts add up. Batches can take longer than five minutes, so the longer lifetime gives more cache reads.")],
  [("Send the requests normally with a cache breakpoint after the rule book, because the discount for caching cannot be used inside a batch.", "Both discounts can be combined, so the saving from the batch would be lost."),
   ("Send the requests as batches without caching, because the discount for a batch is larger than the one for reading tokens from the cache.", "A cache read costs a tenth of the normal price, and the rule book makes up most of the input."),
   ("Send the requests as batches and put the contract before the rule book, and as a result each contract is stored in the cache with its own entry.", "Then each prefix would be different, and the rule book could never be read from the cache.")],
  "Is there enough time? Is there a large part that repeats? Then ask whether both can be used.",
  ["batch", "caching"])

q("5.3", "Pictures larger than they need to be",
  "A shop sends product photos to Claude and asks for the colour and the type of product. Each photo is sent in the full resolution of the camera. The input tokens for the images make up 90% of the cost. In a test with photos at a quarter of the size, the answers were the same in 500 out of 500 cases. What should the shop do?",
  [("Reduce the size of the photos before they are sent, because the tokens depend on the size and the test shows that the details are not needed.", "The number of image tokens depends on the size of the image. The test shows that the details are not needed here.")],
  [("Send the photos through the Files API, because an image that is referred to by its id is not counted in the number of input tokens.", "The id makes the request smaller in bytes. The image is still processed and counted."),
   ("Put a cache breakpoint after each photo, because a photo that was read once costs only a tenth of the price when it is sent again.", "Each photo is sent only once, so there would be writes and no reads."),
   ("Ask for shorter answers, because a colour and a type need only a few words and the output is the most expensive part of each request.", "The images make up 90% of the cost. The output cannot be the largest part.")],
  "Find the part that costs 90% and ask what the test says about it.",
  ["vision", "pricing"])
