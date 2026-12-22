# Applied Geophysics II · Colorado School of Mines

**[Open the course website on GitHub Pages](https://jinwar.github.io/AppliedGeophysicsII-Mines/)**

Spring 2027 lecture notes are authored in Quarto. Presentations are maintained in Google Slides.
The separate [AppliedGeophysics_demos](https://github.com/jinwar/AppliedGeophysics_demos)
repository owns the Panel apps. This site embeds its published browser applications.

## Student setup

[Getting Started](https://jinwar.github.io/AppliedGeophysicsII-Mines/getting-started.html) · [Download the student starter](https://jinwar.github.io/AppliedGeophysicsII-Mines/downloads/AppliedGeophysicsII-Starter.zip)

Quarto runs `scripts/build_starter.py` before rendering. The small starter contains tutor instructions, lab folders, templates, a setup guide and an updater. The original `downloads/AppliedGeophysicsII.zip` and `downloads/version.json` remain the update endpoints for both old and new installations. The full ZIP packages the lecture sources linked from `index.qmd` as `topic/notes.qmd`, referenced figures, local embeds, the shared experiment script and a generated topic index. Future published lectures follow that pattern. Place approved lab guides in `student-starter/Course_Materials/Lab_Instructions/LabNN/*.md`. Keep keys, unpublished drafts and assessment materials outside that directory.

Run `python3 scripts/build_starter.py` then `python3 scripts/test_starter.py` for an offline package test. Generated downloads are build outputs. Each site check also tests both ZIP files with an offline update simulation. Changes under Course_Materials reach existing student folders through the updater. Changes to the starter's root files apply to fresh installations only.

## Week 1 · Seeing beneath the surface

- [Lecture 1 notes](introduction/notes.qmd)
- [Lecture 1 presentation in Google Slides](https://docs.google.com/presentation/d/1ltcR339tE0C2_4-hKEcXyHzvWjm4RTKhv82K_SkZ6Bk/present)

## Week 2 · Sampling and Fourier analysis

- `sampling-fourier/notes.qmd`: lecture notes, worked examples, exercises, answers, and essential Python snippets.
- [Week 2 presentation in Google Slides](https://docs.google.com/presentation/d/1UL58TUpukVi76TyEnU4uh_rxnyF089eewWdMRLCjWpk/present)
- `_sampling.html` and `_fourier.html`: reusable experiment embeds for the lecture notes.
- `sampling-fourier/assets/`: reproducible scientific figures, also available when an app is not loaded.
- `sampling-fourier/make_figures.py`: regenerate the original figures.
- `sampling-fourier/make_revised_figures.py`: regenerate the revised teaching figures with NumPy, SciPy, and matplotlib.
- `sampling-fourier/make_periodic_spectra.py`: regenerate Figure 5 with the 2 Hz and 2.25 Hz spectra.

Suggested teaching duration: 60–75 minutes or two shorter sessions. These are instructor materials for review, not a finalized syllabus.

## Build and preview

Install [Quarto](https://quarto.org/docs/get-started/) (CI uses 1.6.43), then run:

```sh
quarto render
python3 scripts/check_site.py
quarto preview --port 4200
```

The build produces `_site/`. Serve that directory over HTTP rather than opening files directly. The live apps and MathJax may require network access. The ordinary notes, figures, and navigation are static.

## GitHub Pages

In repository **Settings → Pages**, choose **GitHub Actions** as the publishing source.
The included workflow renders and validates on pull requests; pushes to `main`
also publish `_site`. No Render service is needed for the lecture site itself.

## Presenting experiments

Click **Load live experiment** only when needed. Unopened experiments do not start a Python runtime. The published Panel applications use Pyodide and can take time to initialize on the first visit. Microphone permission is optional; use synthetic sounds if recording is unavailable. **Open full app** is available as a fallback.

The current pilot embeds the full student applications. Their sidebars and long plots can scroll inside the slide. It does not automatically change app presets on slide advances. Select each named preset using the lecture instructions. Loaded frames retain their state across slide navigation. **Stop / reset** unloads a frame and its worker; reloading starts fresh. Click outside an app to give keyboard focus back to the presentation.

Print/PDF views show reference figures and app links in place of live controls. Review the output before distributing a PDF. Instructor notes and expandable answers are included in the public material and are not assessment secrets.

## Content maintenance

Update the Google Slides presentation directly when changing presentation content. Verify the actual app implementation before describing a control: the current Fourier app applies the selected window to both the whole-record FFT and the STFT. STFT length/overlap affect only the spectrogram.

The Week 2 lecture adapts the content of the 2026 N3.1 Sampling Theory lecture. Reference implementations and official NumPy/SciPy documentation are linked in the notes. Future lectures should follow the same folder structure.

Captions are separate numbered paragraphs below each figure. Edit the Notion notes first, then request a repository sync. Figure source scripts write into `sampling-fourier/assets/`.
