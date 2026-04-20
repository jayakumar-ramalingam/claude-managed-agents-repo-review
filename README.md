# Claude Managed Agents - GitHub Repo Review Agent

This repository contains a practical **Claude Managed Agents** example that mounts a GitHub repository, reviews its structure and codebase, and generates a Markdown report with risks, documentation gaps, and a prioritized action plan.

## What this example demonstrates

This project uses the Claude Managed Agents workflow to:

1. create a managed **environment**
2. create a reusable **agent**
3. start a **session**
4. mount a GitHub repository into the session
5. send a review task to the agent
6. stream the agent's progress
7. download the generated report file

The final output is saved as:

```text
review_report.md
```

## Why Claude Managed Agents is interesting

In a traditional agent setup, you would typically need to own more of the runtime plumbing:

- orchestration logic
- tool wiring
- cloud execution
- file handling
- streaming
- session management

With Claude Managed Agents, much of that execution model is handled by the managed platform, so the developer can focus more on:

- prompting
- behavior design
- tool access
- environment constraints
- output structure

That is what this repository is meant to demonstrate.

## Project files

```text
.
├── README.md
├── requirements.txt
├── .env.example
└── repo_review_agent.py
```

## Prerequisites

You need:

- Python 3.10+
- an Anthropic API key
- a GitHub token
- access to the repository you want to review

## Installation

Clone the repo and install dependencies:

```bash
pip install -r requirements.txt
```

## Configuration

Copy the example environment file:

```bash
cp .env.example .env
```

Then update `.env` with your values:

```env
ANTHROPIC_API_KEY=your_anthropic_api_key_here
GITHUB_TOKEN=your_github_token_here
GITHUB_REPO_URL=https://github.com/owner/repo
GITHUB_REPO_BRANCH=main
```

### Environment variables

- `ANTHROPIC_API_KEY`: your Anthropic API key
- `GITHUB_TOKEN`: a GitHub token that can access the target repository
- `GITHUB_REPO_URL`: the repository to mount and review
- `GITHUB_REPO_BRANCH`: branch to analyze, default is `main`

## Running the example

Run:

```bash
python repo_review_agent.py
```

The script will:

1. create a managed cloud environment
2. create a Claude Managed Agent configured for repo review
3. mount your target GitHub repository into the session
4. ask the agent to review the repository
5. save the generated report locally as `review_report.md`

## Example output

A typical generated report includes:

- Executive summary
- Repository structure overview
- Risk areas
- Documentation gaps
- Suggested refactors
- A prioritized 30-day action plan

## Notes

- This example uses a **managed cloud runtime**, so the point is not just the code itself. The point is that you do not have to build the full execution layer yourself.
- The environment in this example uses limited networking and only allows GitHub-related hosts.
- In a production system, you would usually create the agent and environment once and reuse them rather than creating them on every run.
- You should also version your prompt, tighten security controls, and place an application layer in front of user-triggered runs.

## Production improvements

If you want to evolve this example, good next steps would be:

- reuse the existing environment and agent IDs
- add better logging and structured error handling
- support public repositories without a token
- expose the workflow behind a simple API or UI
- store generated reports in object storage or a database
- add custom tools for CI status, issue counts, or deployment metadata

## Disclaimer

Claude Managed Agents is currently evolving, so some beta APIs or naming may change over time. Check the latest Anthropic documentation if anything in the SDK changes.

## License

MIT
