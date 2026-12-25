# Artus website, build files

These files write the separate pages of the Artus website (branch `separate-pages`).

1. `git archive f932eb9 --prefix=live/ | tar x` unpacks the one-page site from before the change. The legal, EPR, Tcycled and Certificates pages are read from it.
2. `./rebuild.sh` writes the finished site into `site/`.
3. `python3 tools/check_links.py` checks every link, picture and section. It always names four that are fine: two contact links that preselect an answer, and two effects inside the pages.

Where things are:

- `src/pages/` the text of each new page
- `src/shared.py` the menu, the footer and the closing band
- `src/css/pages.css` the look of the new pages
- `src/js/` the scripts, one per page plus `site.js` for all pages
- `src/parts/` sections taken over from the one-page site
- `img/` pictures made for the new pages
