# Lingyun Chen

[Academic homepage](https://franklyc.github.io/) · [CV](https://franklyc.github.io/Lingyun-Chen-CV.pdf) · [BibTeX](https://franklyc.github.io/publications.bib)

The site is static. GitHub Pages serves the repository root on `main`. The browser uses local fonts and illustrations. The interactive figure simulates a random-walk Metropolis chain on a Gaussian mixture.

## Update the site

1. Edit `content.json` to change the profile, research, projects, education or work experience.
2. Run the following commands from the repository root with Python 3.12.
3. Review the regenerated website, CV and citation files, then commit them with the source edits.

```sh
python -m pip install -r requirements.txt
python build.py
python verify.py
```

## Publications

Each entry needs a stable, unique `id`, a title, author names in publication order, a year, a venue, a URL, a link label and BibTeX fields. Set `selected` to true to include a paper in the default view. Use the optional `pdf`, `code`, `format` and `figure` fields for additional links, presentation type and a local illustration. A paper ID doubles as its citation key and page fragment, for example [#ga-srmc](https://franklyc.github.io/#ga-srmc).

The generator writes `index.html`, `Lingyun-Chen-CV.pdf`, `publications.bib` and individual files in `bib/`. If you remove a paper, remove its obsolete citation file too. Edit `src/page.html` to change the page layout and `src/cv.py` to change the CV layout. The CSS, browser script, figures, fonts and font licenses are in `assets/`.
