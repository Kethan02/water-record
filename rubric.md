Project 2: A Data Exploration Agent
Build an agent that explores a dataset to answer questions people actually have, and deploy it to Google Cloud Run.

What you're building: Pick a dataset and a question to explore. Either the dataset or the question has to be unique:

- A unique dataset is one no other team uses. Maybe you found it online, scraped it yourself, or set up an account to get access to it.
- A unique exploration problem can use a well-known dataset (NYC Open Data, SEC filings, NOAA weather) if the kinds of questions you’re asking are unique.

Before you start, add your dataset, question(s) you’re exploring, and path to the [sign-up sheet](https://docs.google.com/spreadsheets/d/1Xf4Kk03xjnbAotORk5ywrnA45Bcc2052Ef6frqUsBkg/edit?usp=sharing). Entries are first-come and visible to everyone. You can reuse a listed dataset only if your question domain is clearly different (and vice-versa). If you’re unsure, add your entry and flag it on the Ed Discussion board as a private question.

Your agent must:
- Use data the model doesn't already know deeply.
- Get at the data through tools: SQL, files, search, or an API.
- Combine evidence into a supported claim.
- State if the data can't answer a question.
- Show its work. Keep the /chat response shape from Project 1. Sub-agent tool calls go in tool_calls too, with an agent field.
- Have a front end that says what the agent explores, who it's for and how to use it.
- Be deployed to GCP Cloud Run.


Deep Research Rules:
- At least three agent shapes with different jobs, for example Lead, Researcher and Writer.
- The Lead fans out to several Researchers in one turn, and they run in parallel in fresh contexts.
- The Lead goes back for more when the findings leave a gap, up to a turn cap.
- Vague input questions require clarification.
- The output is accurately cited.

For larger groups, use at least one data source per team member.

README Rules:
Each agent should come with a README.md that:
- Describes the project and who the target user is
- Where your data came from and how someone could load it (it’s not strictly necessary that the grader can load it, just that they understand where it came from).
- Lists three sample queries for the grader to test with. For each, give the answer you expect and the file, table or API endpoint it comes from.
- For each sample query, include the answer from the same model with no tools and no system prompt, next to your agent's answer. This will help us measure the effectiveness of how your agent uses the information even if the model already knows the domain.

How to submit:
Submit your GitHub repo URL on Courseworks. One person submits per group.

Grading:
- **Basics — 1 point:** README and valid `submission.json`.
- **Functionality — 9 points:** Deployed and reachable, with a clear purpose and correct answers to its research questions.
- **Data — 4 points:** A unique dataset or exploration problem, data the model does not already know deeply, and clear admission of what the data cannot answer.
- **Path — 7 points:** Completion of the selected path requirements. For this project, use the Deep Research rules above; Text2SQL and Evals path requirements do not apply.
- **Creativity — 4 points:** The frontend is changed from the starter, and the agent does something interesting.

Repo
At the root of your repo:
app.py, pyproject.toml and uv.lock
README.md
submission.json, listing every team member's Columbia UNI or email in authors, including your own:
Additionally, include a path field stating "text2sql", "research" or "evals".
{
  "deploy_url": "https://your-agent.example.run.app",
  "authors": ["abc1234", "xyz9876"],
  "path": "text2sql"
}

Deployment:
Deploy to Cloud Run with continuous deploy from GitHub, following the course-provided instructions for deploying to Cloud Run from GitHub.
Ship the data with the deploy. Commit it if it's under GitHub's 100 MB file limit. Otherwise, load it from a GCS bucket at startup.
Graders wait up to 5 minutes per answer. Raise Cloud Run's request timeout if you need more, and cap your agent's max_turns.
Keep it running until grades are released.
