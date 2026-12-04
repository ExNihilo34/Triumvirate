# Security

## Your keys
- Your Anthropic, OpenAI and Gemini keys live only in the `.env` file on your own PC. `.env` is never uploaded (see `.gitignore`); this repo ships only `.env.example`, which is empty.
- Before anything is sent to a model, Triumvirate redacts API keys and tokens with a known shape, webhook URLs, private-key blocks, and long letter-and-digit values (16 characters or more) of settings named like an API key, token, secret or password, including settings written as JSON, YAML, TOML, INI or Python. This is a safety net, not a guarantee: a short password, a password with symbols, or a key in an unusual format is not caught, so do not attach files that hold real keys or passwords.
- Never paste a key into an issue, a pull request or a screenshot. If one leaks, cancel it with the vendor and make a new one.

## Running agents Triumvirate builds
Agents are generated code. Read the user guide's safety section before giving an agent passwords, money or trading access.

## Reporting a problem
Please report security issues privately through this repository's **Security** tab ("Report a vulnerability") rather than in a public issue.

If you do not see that button, open a GitHub issue that only asks for a private way to get in touch. Do not include any details of the problem in the issue.
