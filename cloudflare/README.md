# VINUMA Cloudflare AI Website

The live browser assistant is deployed as a Cloudflare Worker:

- Website: https://vinuma-voice-demo.myvinuma.workers.dev
- Worker: `vinuma-voice-demo`
- AI model: `@cf/google/gemma-4-26b-a4b-it`
- AI binding: `AI` (Cloudflare Workers AI)
- Source: [worker.js](./worker.js)

## What works

- Real multi-turn AI chat through the website.
- Browser voice input and spoken responses, with a listen/respond loop.
- Responsive layout for phones and computers.
- Per-IP in-memory rate limit of 10 chat requests per minute.
- No OpenAI API key and no local model installation required.

## Usage and cost

Workers AI includes 10,000 Neurons per account per day at no charge. The daily allowance resets at 00:00 UTC. On the Workers Free plan, requests fail after the free allowance is exhausted; on Workers Paid, usage above the allowance is billed. Check the current [Cloudflare Workers AI pricing](https://developers.cloudflare.com/workers-ai/platform/pricing/) and monitor usage in the Cloudflare dashboard.

## Important beta limitations

- The site is public. The simple rate limit is an initial safeguard, not a full account/login system.
- Conversation history is held in the browser tab and is not synchronized or stored as a user account.
- Voice recognition and speech are supplied by the browser/operating system. Voice availability and whether a voice sounds female vary by device.
- Web search, reminders, persistent personal memory, and external app actions are not connected to this Worker yet.
- Do not enter passwords, API keys, financial credentials, or other highly sensitive information.

## Worker configuration

The Worker needs an AI binding named `AI`. A Wrangler configuration can use:

```toml
name = "vinuma-voice-demo"
main = "cloudflare/worker.js"
compatibility_date = "2026-12-30"

[ai]
binding = "AI"
```

Deploy with Wrangler after authenticating to the Cloudflare account. The deployed Worker source is maintained in this repository; never add account tokens or secrets to Git.
