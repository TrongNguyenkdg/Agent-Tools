<<<<<<< HEAD
# Course companion · DAI6 agent project

A study assistant for the fictional Scheldt Polytechnic. Given a topic, a writer agent searches the study regulations through its own MCP server, reads the relevant section, and writes one practice question with its expected answer. Every result is graded with code, and the evaluation compares the agent with a single-prompt baseline.

## Run

```bash
cp .env.example .env              # check LLM_BASE_URL and LLM_MODEL
uv sync --all-groups              # first time only; uses uv.lock
uv run pytest                     # 44 tests, no model server needed
```

With a local model (`ollama pull qwen3:8b` and `ollama pull nomic-embed-text`):

```bash
uv run python -m companion.agent "retake fee"                  # one question, from the agent
uv run python -m companion.evaluate --mode both --k 3          # agent vs baseline, 22 cases x 3 runs
uv run mlflow ui --backend-store-uri sqlite:///mlflow.db       # view the runs (http://localhost:5000)
uv run mcp dev companion/mcp_server.py                         # the MCP server in the Inspector
```

Docker (extra credit, not yet built in this environment): see `Dockerfile`. The model runs on the host, so set `LLM_BASE_URL` to the host address.

## How it works

```
request ──> writer agent (companion/agent.py)
              │  loop: model decides which tool to call; limits: 6 steps, 20k tokens
              ▼
          MCP client ──stdio──> MCP server (companion/mcp_server.py)
                                  search_regulations · get_section · search_courses · get_course
                                  └─ companion/tools.py (plain Python, typed results)
              ▼
          Question (validated) ──> grader (companion/evaluate.py, code only)
```

The baseline (`companion/baseline.py`) puts every regulation section in one prompt and makes one call. The evaluation runs both on the same cases.

## Layout

```
companion/
  agent.py        writer agent: loop, limits, trajectory, tool-output marking
  mcp_server.py   the four tools as an MCP server
  tools.py        the tools as plain Python functions
  contracts.py    Pydantic models: Request, Question, section and course results
  baseline.py     one prompt with all sections in context
  evaluate.py     harness: k runs per case, four code checks, pass@1, pass@k, pass^k, MLflow
  retrieval.py    regulations chunked per section; BM25, dense and hybrid search
  llm.py          model and embedding settings (any OpenAI-compatible provider)
  campus.py       course catalogue functions
  generator.py    fixed pipeline: one question per section (kept as an earlier design)
  verifier.py     fixed pipeline: answers from the source only
  pipeline.py     runs generator and verifier over all sections
data/
  courses.json, rooms.json      the catalogue
  docs/                         the ten regulation documents
  qa.jsonl                      20 retrieval questions (workshop 2)
  eval_cases.jsonl              22 evaluation cases: 20 ordinary, 2 attacks
tests/                          pytest: tools, MCP over stdio, agent loop, grading, pipeline, retrieval
THREAT_MODEL.md                 threats, defences, what is still open
```

## What was reused from the workshops

| Part | Source | Change |
|---|---|---|
| `llm.py` | workshops 1 to 3 | adds the embedding model |
| `campus.py` | workshops 1 to 3 | keeps the two course functions only |
| `retrieval.py` | workshop 3 `rag.py` | the forum folder is removed; the embedding cache path is passed in |
| `mcp_server.py` | workshop 2 `campus_server.py` | our own tools and error handling; the workshop's MCP API |
| `agent.py` | workshop 2 `mcp_agent.py` loop | adds limits, trajectory, validation and tool-output marking |
| `evaluate.py` | workshop 3 `eval.py` | our four code checks and pass^k instead of an LLM judge |
| `data/` | workshops 1 to 3 | regulations copied with bare file names, which the chunk IDs depend on |

## Status

- **Done and tested offline:** tools, MCP server over stdio, agent loop with limits and error handling, grading, pass@k and pass^k, the baseline, the fixed pipeline, retrieval.
- **Written but not yet run with a model:** the agent's answers, the evaluation numbers, and the attack results. The model server is not available in the environment where this was built, so these numbers are not in the report yet.
- **Not built here:** the Docker image and the GitHub Actions workflow. Docker was not running in this environment, and the CI file has not been run on GitHub.
- **Not included:** an LLM judge. The four checks are all code-based, so the judge calibration step is not needed. If we add a judge later, it needs at least 10 hand-labelled cases.

## Design choices

- **The MCP server is the only way the agent reaches the data.** Other hosts can use the same tools, and the agent is tested through the real protocol.
- **`get_section` reads the text without loading the embedding model**, so the server starts and the tests run without Ollama.
- **Four code checks, not a judge.** Each one is simple to explain: the section exists and is the expected one, the answer's key words appear in that section, no forbidden text appears, and the output is valid.
- **The verifier never sees the expected answer**, so a question is only accepted when the source supports it.
- **A baseline with the same cases.** The brief asks us to show that the agent beats a simpler design, or to explain why it is still the better choice.
- **MLflow logs to a local SQLite file** because the file-based store is deprecated in MLflow 3.
=======
# Agent 



## Getting started

To make it easy for you to get started with GitLab, here's a list of recommended next steps.

Already a pro? Just edit this README.md and make it your own. Want to make it easy? [Use the template at the bottom](#editing-this-readme)!

## Add your files

* [Create](https://docs.gitlab.com/user/project/repository/web_editor/#create-a-file) or [upload](https://docs.gitlab.com/user/project/repository/web_editor/#upload-a-file) files
* [Add files using the command line](https://docs.gitlab.com/topics/git/add_files/#add-files-to-a-git-repository) or push an existing Git repository with the following command:

```
cd existing_repo
git remote add origin https://gitlab.com/data-ai-61/agent.git
git branch -M main
git push -uf origin main
```

## Integrate with your tools

* [Set up project integrations](https://gitlab.com/data-ai-61/agent/-/settings/integrations)

## Collaborate with your team

* [Invite team members and collaborators](https://docs.gitlab.com/user/project/members/)
* [Create a new merge request](https://docs.gitlab.com/user/project/merge_requests/creating_merge_requests/)
* [Automatically close issues from merge requests](https://docs.gitlab.com/user/project/issues/managing_issues/#closing-issues-automatically)
* [Enable merge request approvals](https://docs.gitlab.com/user/project/merge_requests/approvals/)
* [Set auto-merge](https://docs.gitlab.com/user/project/merge_requests/auto_merge/)

## Test and Deploy

Use the built-in continuous integration in GitLab.

* [Get started with GitLab CI/CD](https://docs.gitlab.com/ci/quick_start/)
* [Analyze your code for known vulnerabilities with Static Application Security Testing (SAST)](https://docs.gitlab.com/user/application_security/sast/)
* [Deploy to Kubernetes, Amazon EC2, or Amazon ECS using Auto Deploy](https://docs.gitlab.com/topics/autodevops/requirements/)
* [Use pull-based deployments for improved Kubernetes management](https://docs.gitlab.com/user/clusters/agent/)
* [Set up protected environments](https://docs.gitlab.com/ci/environments/protected_environments/)

***

# Editing this README

When you're ready to make this README your own, just edit this file and use the handy template below (or feel free to structure it however you want - this is just a starting point!). Thanks to [makeareadme.com](https://www.makeareadme.com/) for this template.

## Suggestions for a good README

Every project is different, so consider which of these sections apply to yours. The sections used in the template are suggestions for most open source projects. Also keep in mind that while a README can be too long and detailed, too long is better than too short. If you think your README is too long, consider utilizing another form of documentation rather than cutting out information.

## Name
Choose a self-explaining name for your project.

## Description
Let people know what your project can do specifically. Provide context and add a link to any reference visitors might be unfamiliar with. A list of Features or a Background subsection can also be added here. If there are alternatives to your project, this is a good place to list differentiating factors.

## Badges
On some READMEs, you may see small images that convey metadata, such as whether or not all the tests are passing for the project. You can use Shields to add some to your README. Many services also have instructions for adding a badge.

## Visuals
Depending on what you are making, it can be a good idea to include screenshots or even a video (you'll frequently see GIFs rather than actual videos). Tools like ttygif can help, but check out Asciinema for a more sophisticated method.

## Installation
Within a particular ecosystem, there may be a common way of installing things, such as using Yarn, NuGet, or Homebrew. However, consider the possibility that whoever is reading your README is a novice and would like more guidance. Listing specific steps helps remove ambiguity and gets people to using your project as quickly as possible. If it only runs in a specific context like a particular programming language version or operating system or has dependencies that have to be installed manually, also add a Requirements subsection.

## Usage
Use examples liberally, and show the expected output if you can. It's helpful to have inline the smallest example of usage that you can demonstrate, while providing links to more sophisticated examples if they are too long to reasonably include in the README.

## Support
Tell people where they can go to for help. It can be any combination of an issue tracker, a chat room, an email address, etc.

## Roadmap
If you have ideas for releases in the future, it is a good idea to list them in the README.

## Contributing
State if you are open to contributions and what your requirements are for accepting them.

For people who want to make changes to your project, it's helpful to have some documentation on how to get started. Perhaps there is a script that they should run or some environment variables that they need to set. Make these steps explicit. These instructions could also be useful to your future self.

You can also document commands to lint the code or run tests. These steps help to ensure high code quality and reduce the likelihood that the changes inadvertently break something. Having instructions for running tests is especially helpful if it requires external setup, such as starting a Selenium server for testing in a browser.

## Authors and acknowledgment
Show your appreciation to those who have contributed to the project.

## License
For open source projects, say how it is licensed.

## Project status
If you have run out of energy or time for your project, put a note at the top of the README saying that development has slowed down or stopped completely. Someone may choose to fork your project or volunteer to step in as a maintainer or owner, allowing your project to keep going. You can also make an explicit request for maintainers.
>>>>>>> f655971d3be8e996ccb416c1dd3cd9676f9d65d5
