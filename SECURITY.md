# Security

## Your keys
- Your Anthropic, OpenAI and Gemini keys live only in the `.env` file on your own PC. `.env` is never uploaded (see `.gitignore`); this repo ships only `.env.example`, which is empty.
- Triumvirate redacts API keys and webhook URLs before anything is sent to a model.
- Never paste a key into an issue, a pull request or a screenshot. If one leaks, cancel it with the vendor and make a new one.

## Running agents Triumvirate builds
Agents are generated code. Read the user guide's safety section before giving an agent passwords, money or trading access.

## Reporting a problem
Please report security issues privately through this repository's **Security** tab ("Report a vulnerability") rather than in a public issue.

If you do not see that button, open a GitHub issue that only asks for a private way to get in touch. Do not include any details of the problem in the issue.
