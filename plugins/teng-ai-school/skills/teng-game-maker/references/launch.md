# Putting it online

## On their own phone or tablet, before it's online

The game is a file on their computer, and phones and tablets don't open those well. So don't send them hunting for it. If you can publish a page to claude.ai, offer it: "Want it on your phone right now? I can put it on a private link that only you can open." With their yes, publish `index.html` from their game's folder, and they open it on the phone or tablet where they're signed in to Claude. Nobody else can see it until they share it. "You pick" isn't a yes for putting something online. Ask once more in plain words, and for a kid's game ask the grown-up. If you can't do that, they play it on the computer for now, and the phone test happens as soon as it has a link. To get it to somebody far away, like a grandma, it has to be shared too. See "A Claude link" below.

## Get it ready

Run `send`. It plays the game one more time, then makes a folder called `send` with two files: `index.html`, which is the whole game, and `share.jpg`, the picture people see when somebody texts them the link. There's also a `game.zip` for itch.io. If the check finds something broken, it stops there. When they have to drag the folder somewhere, run `open <folder> send` so it's already on their screen.

Before strangers see it, look at three things with them: every word in the game, where the button goes, and `concept: true` if the owner hasn't said yes yet. If their phone number is in there, anybody with the link can see it, so make sure the owner's fine with that. Never put up a game where the button still goes nowhere.

## Pick where it goes

| They want | Use |
|---|---|
| To text it to a friend in the next minute | A Claude link |
| A real link for a business | Netlify |
| A page with their other games, and players who find it by themselves | itch.io |
| It on the business's own website | See below |

They do the signing in and the last click. Ask before you publish anything for them. Companies move their buttons around, so if the screen doesn't match, ask what they see. The buttons are in English. If they don't read English, say what each one means next to its name.

### A Claude link

If you have a tool that publishes a page to claude.ai, offer it. Publish `index.html` from the `send` folder. It starts out private. Then they open it, press **Share** at the top, choose **Anyone with the link,** and copy the link. People can play without an account. On a work plan, the owner of the account may have to allow it first.

Visitors see a small note that the page is made by a user and isn't verified. That's fine for a friend. For a business, use Netlify. Have them tap the last button in there too, because some pages don't let a link open.

### Netlify

1. Make an account at https://app.netlify.com/signup, or log in.
2. Open https://app.netlify.com/drop and drag the whole `send` folder onto the page. The folder, not the files inside it.
3. Click **Make public.** New accounts keep every page private at first, so without this the link works for them and for nobody else. They can change the name in the same place. The name is the first part of the link, like `lous-game.netlify.app`.
4. Open the link on a phone with the Wi-Fi off. It always works on the computer they're signed in on, so the phone is the real test.

Can't find **Make public?** It's under **Project configuration, General, Visitor access, Project visibility.** New free accounts get a small "Powered by Netlify" badge in the bottom right corner. It doesn't cover anything in the game. For a client, the account should be the client's.

### itch.io

1. Make a new project. For **Kind of project,** pick **HTML.**
2. Upload `game.zip`, and tick the box next to it that says it's played in the browser.
3. Set the size to 390 wide and 720 tall. Turn on **Mobile friendly** and the **fullscreen button.**
4. Save it as a draft, play it from there, then make it public.

**Games people play in the browser can only take donations there.** To charge a price, it has to be a download, and nobody wants to download a one-minute game. That's why the money is in making one for a business. itch.io keeps 10% unless they change it.

### On their own website

Put a button on the site that opens the link, or show it right on the page:

```
<iframe src="https://lous-game.netlify.app" title="Lou's game" allow="autoplay; fullscreen" style="display:block;width:100%;max-width:400px;height:700px;margin:0 auto;border:0;border-radius:20px"></iframe>
```

If you made their website with `teng-website-builder`, copy the `send` folder into the website's `publish` folder and name it `play`. Then the game lives at `theirsite.com/play`.

## When they have the link

Did they put it up themselves, before you made the `send` folder? Then you don't know which version is online. Do step 2 anyway.

1. Put it in `game.js`: `online: 'https://lous-game.netlify.app'`.
2. Run `send` again and have them put the new folder up. Now a text shows the picture.
3. Run `sign`. It makes `sign.pdf`, one page that says "Bored?" with a picture from the game, the name, a code to scan and the address. Look at it yourself in `checks/sign.png`, then run `open <folder> sign` to put it on their screen. Print it on normal paper. The words can change with `sign` in `game.js`. Once it's on a wall, don't change the link, because the code can't change with it.
4. **Scan it with two different phones, from where people will sit,** before it goes on the wall.

### On a sticker, a card, a cup or a van

`sign` also makes `sticker.png`, a square with only the name and the code. Any sticker or print shop can use it. `open <folder> sticker` shows it.

**How big?** A good rule of thumb is one inch of code for every ten inches between the code and the phone. On a coffee cup, an inch is plenty. On a van, where somebody stands three feet away, the code should be about four inches, so that's a six-inch sticker. Have them print one and scan it before they order a stack. And the link can't change after that, because the sticker can't change with it.

## On the TV in the waiting room

Add `#demo` to the end of the link, like `https://lous-game.netlify.app#demo`, and open it on the TV's browser, a tablet or an old laptop. It plays itself all day, with the code in the corner so people can jump in on their own phone. Turn off the screen saver on whatever's running it.

If they want to play it *on* the TV, plug a laptop into it with an HDMI cable, open the normal link, and use the arrow keys. TV remotes don't work well for this. Say you haven't seen their TV, so they should try it before the doors open.

## A new version

Make the change, run `check`, then `send`. The link stays the same, so the printed sign still works.

- **Netlify:** open https://app.netlify.com, click the project first, and drag the new `send` folder onto the box under **Production deploys,** on the **Deploys** page. Dropping it anywhere else makes a second page with a different link.
- **itch.io:** edit the project, upload the new `game.zip`, and delete the old one.
- **Claude link:** publish to the same page again.

Then refresh it on a phone. If it still looks old, close the tab and open the link again.

## Test it like a stranger

Somebody else's phone, not signed in to anything, on mobile data. Try an iPhone and an Android if you can.

| Problem | Usually |
|---|---|
| The link asks for a password or a login | It's still private. **Make public,** or **Anyone with the link** |
| No sound | The sound starts after they tap Start. On an iPhone, check the silent switch on the side |
| A text shows a gray box | `online` is missing, or the phone remembers the old one. Send the link in a different chat |
| The phone offers to translate it | It's asking by itself. Tell them to tap no |
| It opens as code, or downloads | They sent the file, not the link. A file lives on a computer, a link lives on the web |
| The button does nothing | `link` is empty, or a website is missing `https://`. A phone number only calls from a phone, and it's written under the button for everybody else |
