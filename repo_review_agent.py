import os
import sys
import time
from dotenv import load_dotenv
import anthropic


def require_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise ValueError(f"Missing required environment variable: {name}")
    return value


def main() -> None:
    load_dotenv()

    anthropic_api_key = require_env("ANTHROPIC_API_KEY")
    github_token = require_env("GITHUB_TOKEN")
    github_repo_url = require_env("GITHUB_REPO_URL")
    github_repo_branch = os.getenv("GITHUB_REPO_BRANCH", "main")

    client = anthropic.Anthropic(api_key=anthropic_api_key)

    print("Creating managed environment...")
    environment = client.beta.environments.create(
        name="repo-review-env",
        config={
            "type": "cloud",
            "networking": {
                "type": "limited",
                "allowed_hosts": [
                    "api.github.com",
                    "raw.githubusercontent.com",
                ],
            },
        },
    )
    print(f"Environment created: {environment.id}")

    print("Creating Claude Managed Agent...")
    agent = client.beta.agents.create(
        name="Repository Review Agent",
        model="claude-opus-4-7",
        system="""
You are a senior software architect performing an initial engineering review.

Your responsibilities:
1. Inspect the repository structure, documentation, and key code paths.
2. Identify architecture smells, risky areas, missing docs, and maintainability concerns.
3. Distinguish between critical issues, medium-priority improvements, and optional cleanup.
4. Write a final report to /mnt/session/outputs/review_report.md.

The report must include:
- Executive summary
- Repository structure overview
- Risk areas
- Documentation gaps
- Suggested refactors
- A prioritized 30-day action plan

Be practical.
Do not invent facts.
Base your findings only on the repository contents.
""",
        tools=[
            {
                "type": "agent_toolset_20260401",
                "default_config": {"enabled": True},
            }
        ],
    )
    print(f"Agent created: {agent.id} (version: {agent.version})")

    print("Starting session and mounting GitHub repo...")
    session = client.beta.sessions.create(
        agent={"type": "agent", "id": agent.id, "version": agent.version},
        environment_id=environment.id,
        title="Repository review run",
        resources=[
            {
                "type": "github_repository",
                "url": github_repo_url,
                "mount_path": "/workspace/repo",
                "authorization_token": github_token,
                "branch": github_repo_branch,
            }
        ],
    )
    print(f"Session created: {session.id}")

    print("Sending review task and streaming agent output...\n")

    with client.beta.sessions.stream(session_id=session.id) as stream:
        client.beta.sessions.events.send(
            session_id=session.id,
            events=[
                {
                    "type": "user.message",
                    "content": [
                        {
                            "type": "text",
                            "text": """
Review the mounted repository at /workspace/repo.

Focus on:
- architecture and module boundaries
- signs of tight coupling
- test coverage clues
- configuration and secrets handling
- developer experience issues
- the highest-value improvements for the next 30 days

Write the final report to /mnt/session/outputs/review_report.md.
""",
                        }
                    ],
                }
            ],
        )

        for event in stream:
            if getattr(event, "type", None) == "agent.message":
                for block in getattr(event, "content", []):
                    if getattr(block, "type", None) == "text":
                        print(block.text, end="", flush=True)

            elif getattr(event, "type", None) == "session.status_idle":
                print("\n\nAgent finished successfully.")
                break

            elif getattr(event, "type", None) == "session.status_terminated":
                print("\n\nSession terminated.")
                break

    print("\nWaiting briefly for output files to be indexed...")
    time.sleep(2)

    print("Listing session output files...")
    files = client.beta.files.list(
        scope_id=session.id,
        betas=["managed-agents-2026-04-01"],
    )

    downloaded = False

    for file_obj in files.data:
        print(f"- {file_obj.filename} ({file_obj.size_bytes} bytes)")
        if file_obj.filename == "review_report.md":
            content = client.beta.files.download(file_obj.id)
            content.write_to_file("review_report.md")
            downloaded = True
            print("\nSaved output to ./review_report.md")

    if not downloaded:
        print(
            "\nNo review_report.md file was found. "
            "Check the agent output and session state."
        )
        sys.exit(1)

    print("\nDone.")


if __name__ == "__main__":
    main()
