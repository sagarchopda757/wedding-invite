# Chopda Parivar · Shubh Vivah 2027

Digital kankotri for **Chi. Drashti – Chi. Bhavya** (Thursday, 11 Feb 2027) and **Chi. Sagar – Chi. Rinkal** (Friday, 12 Feb 2027), Shri Ramji Mandir, Sundarpura.

Live site (after deploying): **https://sagarchopda757.github.io/wedding-invite/**

## What's in this folder

| Path | What it is |
|---|---|
| `index.html` | The website GitHub Pages serves. **Generated**, so don't edit it by hand. |
| `art/`, `thumb.png`, `favicon.png` | Illustrations, the WhatsApp link-preview image and the browser icon. |
| `kankotri.pdf`, `kankotri-cover.jpg` | The scanned printed card that guests can download, and its small preview. |
| `claude-artifact/index.html` | The source of the invite (the same page as the claude.ai version). Edit content here. |
| `source/build_pages.py` | Turns `claude-artifact/index.html` into `index.html` for GitHub Pages. |
| `source/thumb-card.html` | Source of `thumb.png` (the 1200×630 preview card). |
| `design-options/` | The four design directions that were considered. |
| `HOST-LINK.txt` | **Private.** Your groom access link. Never upload this. |

## Deploy on GitHub Pages

1. On GitHub, create a new repository named **`wedding-invite`** (Public), with no README.
2. Upload everything in this folder **except `HOST-LINK.txt`** (and the hidden `.claude` folder):
   - With the website's *Add file → Upload files*: drag in `index.html`, `favicon.png`, `thumb.png`, `kankotri.pdf`, `kankotri-cover.jpg`, `README.md`, `.nojekyll`, `.gitignore` and the `art`, `claude-artifact`, `design-options` and `source` folders. Uploading through the website ignores `.gitignore`, so leave `HOST-LINK.txt` out yourself.
   - Or with git from this folder (here `.gitignore` keeps `HOST-LINK.txt` out automatically):
     ```
     git init -b main
     git add .
     git commit -m "Wedding invitation"
     git remote add origin https://github.com/sagarchopda757/wedding-invite.git
     git push -u origin main
     ```
3. In the repository go to **Settings → Pages → Build and deployment**: Source *Deploy from a branch*, Branch **main**, folder **/ (root)**, then click **Save**.
4. After a minute or two the site is live at https://sagarchopda757.github.io/wedding-invite/

If you use a different repository name, change `SITE_URL` at the top of `source/build_pages.py` and the address in `HOST-LINK.txt`, then run `python source/build_pages.py` and upload the new `index.html`.

## Sending invites (groom only)

1. Open the link in `HOST-LINK.txt` once on each phone or laptop you'll send from. The **Send invites** button then stays on that device, and the secret part is removed from the address bar.
2. Type the guest's name, choose Gujarati or English, and optionally add their WhatsApp number.
3. Tap **WhatsApp પર મોકલો**. WhatsApp opens with the message and the guest's personal link, and their name appears on the invitation.

The sent list is saved in that device's browser only. Guests never see the button. The page holds only a one-way fingerprint (SHA-256) of your secret key, not the key itself.

## Changing content

Edit `claude-artifact/index.html`, then run:

```
python source/build_pages.py
```

and upload the regenerated `index.html`.
