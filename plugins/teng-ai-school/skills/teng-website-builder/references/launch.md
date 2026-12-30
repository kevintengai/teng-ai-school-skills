# Going live

## Make the folder

```
python scripts/make_publish.py path/to/folder
```
It makes `publish` with the page and only the files it uses. The notes, the original film and unused photos stay behind. Without Python, copy `index.html`, `style.css`, `motion.js`, the photos the page shows and the film pictures yourself.

Open `publish/index.html`, scroll it at phone size and tap every button. Then have them look through the folder, because once it's online anybody can see it.

## Get a link

The simplest way is [Netlify Drop](https://app.netlify.com/drop): they drag the `publish` folder onto the page, then sign up to keep it. If you have a hosting tool connected, offer to do it, and ask before you publish. They create any account themselves.

Then:
- Change `og:image` to the full web address of the share photo and publish again, so links they text show the picture.
- Have them open it on their own phone with Wi-Fi off, and call or email themselves from the button.
- A concept for a business that hasn't said yes keeps "Concept" on it and `<meta name="robots" content="noindex">` in the head. Take both off when it's approved.

## If it's slow

They can test the link at [PageSpeed Insights](https://pagespeed.web.dev/) and paste the phone results to you. Fix in this order:
1. Photos wider than 2000 pixels, or PNGs that could be WebP
2. Too many film pictures (`--frames 80`), or quality above 66
3. Font weights the page doesn't use

Don't trade away how it looks to chase a perfect score.

## Their own domain

Never ask a client for their password. Send the changes instead. Give them the exact records the host shows, and nothing else:

```
Hi [name], your new website is ready to look at here: [link]

To put it on [their domain], sign in where you bought the domain, open the DNS settings and make these changes:
[the exact records from the website host]

Please leave everything else the way it is, especially anything marked MX or TXT. Those keep your email working. Text me once it's saved and I'll check it.
```

After they save it, check that the new address opens, that it opens with and without www, and that their email still works.

## A form instead of a phone number

This page has no server behind it, so a form needs a service to receive it. A phone, text, email or booking link is simpler and works today. If they really need a form, use the host's own form feature and send a test through it before you say it works.
