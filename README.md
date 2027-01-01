# TENG AI SCHOOL skills

A skill teaches Claude how to do a job. You add these once, and then you just ask.

| Skill | What it does | Try saying |
|---|---|---|
| **teng-website-builder** | Interviews you about your business, then builds the website from tested templates with scroll animation. It only says what you told it is true. | "Use the teng-website-builder skill to build my website. Interview me first." |
| **teng-client-finder** | Finds local businesses whose websites need help, then writes the message, the follow-ups and a one-page quote. | "Use the teng-client-finder skill. Find me 15 landscapers in my town whose websites need help." |
| **teng-book-maker** | Interviews you about something you know how to do, then builds the paperback, its cover and the Kindle book, ready for Amazon. It needs a computer with Chrome or Edge. | "Use the teng-book-maker skill to write my book. Interview me first." |
| **teng-3d-animator** | Turns one "why does that happen?" question into a 15-second 3D animation, with a little robot acting out the answer. Use it in the Claude desktop app, under **Code**. It needs Windows with at least 8 GB of memory, or a Mac with an Apple chip. It makes the pictures with a 3D program called Blender, and it asks before it installs it. | "Use the teng-3d-animator skill. Make a 3D animation that answers a question my customers always ask. Interview me first." |

## Add them to Claude

1. Open [Plugins](https://claude.ai/customize/plugins) in Claude.
2. Click **Add**, then **Add marketplace**. If it asks, choose **Add from a repository**. Paste this address:

   ```
   https://github.com/kevintengai/teng-ai-school-skills
   ```

3. Open **TENG AI SCHOOL** in the list and click **Add**.
4. Turn on **Sync automatically**, so new skills show up by themselves.

If Claude says it can't run one, open **Settings**, then **Capabilities**, and turn on **Code execution and file creation**.

In Claude Code, run these two lines instead:

```
/plugin marketplace add kevintengai/teng-ai-school-skills
/plugin install teng-ai-school@kevin-teng
```
