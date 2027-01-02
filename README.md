# TENG AI SCHOOL skills

A skill teaches Claude how to do a job. You add these once, and then you just ask.

| Skill | What it does | Try saying |
|---|---|---|
| **teng-website-builder** | Interviews you about your business, then builds the website from tested templates with scroll animation. It only says what you told it is true. | "Use the teng-website-builder skill to build my website. Interview me first." |
| **teng-client-finder** | Finds local businesses whose websites need help, then writes the message, the follow-ups and a one-page quote. It can price a 3D animation and write that quote, too. Then it plays the owner, so you can practice saying the price. | "Use the teng-client-finder skill. Find me 15 landscapers in my town whose websites need help." |
| **teng-ad-maker** | Interviews you about one thing you sell, shows you the plan, then makes a 15-second commercial with your voice. It only says what's true. Use it in the Claude desktop app, under **Code**. The pictures and clips come from your own Higgsfield account. No Higgsfield? It writes the ad and gives you a list to film on your phone. | "Use the teng-ad-maker skill. Make a 15-second ad for my business. Interview me first." |
| **teng-video-maker** | Interviews you about one thing you sell, then writes one short video with three different first lines. You film it on your phone, or practice on a made-up backpack first. It finds the good takes, cuts the flubs, adds the captions and makes three finished videos. Then it helps you set up the word people comment, pick the days, and see which one won. Use it in the Claude desktop app, under **Code**. It works on Windows 10 or newer and macOS 13 or newer, and it asks before it puts its video tools on your computer. | "Use the teng-video-maker skill to make three videos for my business. Interview me first." |
| **teng-book-maker** | Interviews you about something you know how to do, then builds the paperback, its cover and the Kindle book, ready for Amazon. It needs a computer with Chrome or Edge. | "Use the teng-book-maker skill to write my book. Interview me first." |
| **teng-3d-animator** | Turns one "why does that happen?" question into a 15-second 3D animation, with a little robot acting out the answer. Want to sell one? It makes a single picture first, so a business can see its own question before you build the movie. Use it in the Claude desktop app, under **Code**. It needs Windows with at least 8 GB of memory, or a Mac with an Apple chip. It makes the pictures with a 3D program called Blender, and it asks before it installs it. | "Use the teng-3d-animator skill. Make a 3D animation that answers a question my customers always ask. Interview me first." |
| **teng-game-maker** | Interviews you about a business, or an idea a kid made up, and builds a small finished phone game with your name and your jokes in it. It plays the game itself to catch the bugs, then helps you put it online, print a sign or a sticker people can scan, and price it. Use it in the Claude desktop app, under **Code**. It needs a computer with Chrome or Edge, and there's nothing to install. | "Use the teng-game-maker skill to make a game for my business. Interview me first." |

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
