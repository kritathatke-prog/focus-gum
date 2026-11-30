# FOCUS gum

Mobile-first static landing page for a Thai functional chewing gum that is still in development. Plain HTML and CSS, no build step, no trackers, no paid services.

The live URL, after GitHub Pages is enabled, is:

https://kritathatke-prog.github.io/focus-gum/

## Change the brand name

The placeholder name is the uppercase word **FOCUS**.

1. In [`index.html`](index.html), replace that exact word. A note at the top of the file marks the spot. Leave the lowercase repository URL `focus-gum` as it is.
2. Refresh the social preview image and the web manifest (needs [Pillow](https://pypi.org/project/pillow/), used only on your machine):

```bash
python3 -m pip install pillow
python3 scripts/render-social-image.py
```

The favicon is a gum mark and does not contain the name.

## Change the waitlist address

Search `index.html` for `hello@example.com` and replace both occurrences. The button is a `mailto:` link. It opens the visitor's email app. There is no form, backend, or third-party service.

## Preview locally

From the repository root:

```bash
python3 -m http.server 8080
```

Open http://127.0.0.1:8080/

## Publish on GitHub Pages

The workflow [`.github/workflows/pages.yml`](.github/workflows/pages.yml) deploys the repository root on every push to `main`. It uses GitHub's static Pages starter: `upload-pages-artifact` and `deploy-pages`.

GitHub still requires one manual choice before the first deploy:

1. Merge the pull request into `main`.
2. Open [Settings → Pages](https://github.com/kritathatke-prog/focus-gum/settings/pages).
3. Under **Build and deployment**, set **Source** to **GitHub Actions**. Do not also choose **Deploy from a branch**.
4. Open the **Actions** tab. If **Deploy static content to Pages** failed on the merge (Pages was not switched on yet), open that run and choose **Re-run all jobs**.
5. When the run is green, the site is at https://kritathatke-prog.github.io/focus-gum/

This repository is public, so GitHub Pages is free. No custom domain and no billing change are required.

If Settings → Environments → `github-pages` asks you to approve the first deployment, approve it. On a personal public repository that prompt usually does not appear.
