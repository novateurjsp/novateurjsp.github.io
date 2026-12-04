# Homepage opening section

The homepage has a full-screen introduction followed by the original academic content spanning the content area's full width. The separate profile sidebar is disabled with `author_profile: false`; the opening section retains the profile and contact links. Its two sky photographs are the exact assets requested from Dandy Weng's homepage, downloaded on December 2, 2026:

- `images/hero/sky-light.jpg`: https://www.dandyweng.com/images/atf-whiteout.jpg
- `images/hero/sky.jpg`: https://www.dandyweng.com/images/atf.jpg

The photographs are by Dandy Weng; their source is recorded here. They are copied unchanged, with no AI generation or image alteration. Source attribution does not imply a separate license grant.

The opening section is enabled by `home_hero: true` in `_pages/about.md`. Its layout is in `_includes/home_hero.html`, navigation in `_includes/hero_navigation.html`, styles in `_sass/_home-hero.scss`, and scroll behavior in `assets/js/home-hero.js`. The profile links use the existing `_config.yml` values. The homepage displays the full photograph from `images/shengpeng2.jpg` beside the introduction on wide screens and above it on narrow screens.

Below 768px, publication cards stack their full-width text above the image so the inherited image width cannot squeeze the text into a narrow column. The main stylesheet URL includes the site build time so mobile browsers receive updated styles after each deployment.

The background transitions from the bright sky to the sunset while the visitor scrolls through a short, 35%-of-viewport introduction. No video, canvas, timer, external animation library, or background tracking requests are needed. With JavaScript disabled or reduced motion enabled, the section remains a static, readable introduction and the navigation links still work.
