# Going live

## Make the folder

Check the page first with [checks.md](checks.md). Run those checks on the main folder, not on `publish`. Then:

```
python scripts/make_publish.py path/to/folder
```
It makes `publish` with the page and only the files it uses. The notes, the original film and unused photos stay behind. Without Python, copy `index.html`, `style.css`, `motion.js`, the photos the page shows, the photo for texted links and the film pictures yourself.

Three things to do before strangers see it:
- **The phone number or email on the button.** A number like 555-0142 is made up for movies, so ask if it's the real one.
- **Anything that isn't a real business yet.** For a practice page, or a business that hasn't said yes, write "Practice page" or "Concept" in the footer and add `<meta name="robots" content="noindex">` to the head, write it in `page-plan.txt` too, then make `publish` again. Tell them it only keeps the page out of search. Anybody with the link can still open it. Take it all off when it's real and approved.
- **Leave room at the bottom.** New Netlify accounts put a small badge in the bottom right corner, and it covers the last line on a phone. Add `.footer { padding-bottom: 6rem; }` to the `<style id="brand">` block.

Have them look through the folder, because once it's online anybody can see it.

## Get a link

The simplest way is Netlify. They do these steps themselves, because the account is theirs. Tell them exactly where the `publish` folder is on their computer, then give them this:

1. Make an account at https://app.netlify.com/signup, or log in.
2. Open https://app.netlify.com/drop and drag the whole `publish` folder onto the page. The folder, not the files inside it.
3. Click **Make public**. New accounts keep every website private at first, so without this step the link opens for them and for nobody else. They can change the name in the same place. The name is the first part of the link, like `petes-pond.netlify.app`.
4. Text the link to themselves and open it on their phone with Wi-Fi off. It always opens on the computer they're signed in on, so the phone is the real test.
5. Paste the link back to you, so you can finish the picture that shows up when they text it.

Can't find **Make public**? It's under **Manage**, **Your app**, **Who can see it**. Older accounts have it under **Project configuration**, **General**, **Visitor access**, **Project visibility**. Hosts move their buttons around, so if their screen doesn't match, ask what they see.

The "Powered by Netlify" badge in the corner is normal on a new account. For a client, hosting goes in an account the client owns, and the client can choose a plan without the badge.

If you have a hosting tool connected, offer to do it for them, and ask before you publish.

## When they send you the link

Change `og:image` to the full web address of the share photo and add `<meta property="og:url" content="their link">`. Then a text shows the photo instead of a plain gray box. The photo should be at least 900 pixels wide and under 600 KB. Use a solid JPG or PNG if you can, because a see-through picture can land on a plain black or white box. No photos on the page? Run `python scripts/look.py path/to/folder share`. It takes a picture of the first screen and saves it as `photos/share.jpg`, so the text still shows something good. Make `publish` again and give them the steps below.

## Put up a new version

The link stays the same. Make all the changes first, make `publish` again, and then they put it up once:

1. Open https://app.netlify.com and click the website under **Apps** first. Dropping the folder anywhere else makes a second website with a different link.
2. Drag `publish` onto **Drop files to deploy**, under the box you type in, and say yes to publishing it. On older accounts it's the drop area on the **Deploys** page.
3. Refresh the link on their phone.

If a text still shows a gray box after that, the phone is remembering the old one. Sending the link in a different chat usually helps.

## If it's slow

They can test the link at [PageSpeed Insights](https://pagespeed.web.dev/) and paste the phone results to you. 90 and up is green, so leave it alone. Under 90, fix in this order:
1. Photos wider than 2000 pixels, or PNGs that could be WebP
2. Too many film pictures (`--frames 80`), or quality above 66
3. Font weights the page doesn't use

Don't trade away how it looks to chase a perfect score.

## Their own domain

Never ask a client for their password. Send the changes instead. In Netlify, add the domain under **Manage**, **Your app**, **Name and address** (older accounts: **Domain management**, **Add a domain**, **Add a domain you already own**), and say they're keeping the DNS where it is. Netlify then shows the exact records. Give the client those and nothing else:

```
Hi [name], your new website is ready to look at here: [link]

To put it on [their domain], sign in where you bought the domain, open the DNS settings and make these changes:
[the exact records from the website host]

Please leave everything else the way it is, especially anything marked MX or TXT. Those keep your email working. Text me once it's saved and I'll check it.
```

It can take up to a day to start working. After that, check that the new address opens, that it opens with and without www, and that their email still works.

## A form instead of a phone number

This page has no server behind it, so a form needs a service to receive it. A phone, text, email or booking link is simpler and works today. If they really need a form, use the host's own form feature and send a test through it before you say it works.
