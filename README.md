# alessandrolevi.com

A plain static site: no build step and nothing to install.

- `index.html` is the home page. Each menu item has its own folder, such as `about/index.html`.
- `style.css` holds the design. The header and footer are repeated in every page, so change them in all of them.
- `blog/`, `patents/` and `2021/` forward old WordPress addresses. The patent PDFs keep their old address under `wp-content/`.
- `scripts/update_posts.py` fills the list on the Writing page from the Medium and Substack feeds. GitHub runs it once a day (`.github/workflows/site.yml`) and publishes the site. The feed addresses are at the top of that script.
- In Settings > Pages, set the source to "GitHub Actions".
- Fonts are served from `assets/`, under the Open Font License.

When the domain moves over, set the custom domain in the repository's Settings > Pages. Do not add it earlier: GitHub would send preview visitors to the domain, where the old site still lives.

## Photo credits

- `assets/ai.jpg` and `assets/video/ai.mp4` (animated from the photo): Igor Omilaev, Unsplash License, https://unsplash.com/photos/computer-processor-chip-with-gold-pins-IsYT5rUuVcs
