# AO3 HTML to EPUB: project handoff (9 December 2026)

## Objective
Create a user-friendly Windows application that batch converts **AO3's own Download > HTML** files to EPUB, **without Calibre**. Final distribution must be self-contained (no Python installation for end users). Preserve AO3 metadata and chapters, and ensure files are recognised as AO3 works by **original AvesO3 1.6.1 Beta** firmware parser. Do not modify firmware. EPUB only; no AZW3/MOBI/PDF scope.

## Prior files supplied
- `ao3_batch_convert.py`, `README.md`, `changes_vs_original.diff`: original Calibre-based batch script and documentation.
- `great_happiness.html`: single-chapter AO3 example, work ID 77032191.
- `A_Pretty_Good_Bad_Idea.html` and `A Pretty Good Bad Idea.epub`: HTML and official EPUB of another work, work ID 83263706, 19 chapters. Their content/word counts may differ because AO3 works are edited between downloads. Treat HTML as source of truth, EPUB as structural reference.

## Implementation status
- `ao3_epub_gui.py`: Python/BeautifulSoup/Tkinter offline GUI, no Calibre.
- Basic metadata in OPF, including AO3 Work ID when discoverable; preface is first spine item.
- Multi-chapter parsing groups AO3 chapter heading/notes, body, endnotes; tested on supplied 19-chapter HTML.
- Basic EPUB ZIP/XML validation; local images where available; remote images skipped.
- Successfully generated EPUBs from both supplied real HTML files: multi-chapter output has 21 sections (preface + 19 chapters + afterword); single-chapter has 3.
- **NOT VERIFIED**: AvesO3 1.6.1 Beta recognition and indexing; Windows GUI execution; full EPUBCheck; unusual AO3 skins, anchor links, images.
- No native Windows EXE was produced in the Linux tool environment. GitHub Actions workflow included to build EXE on Windows without installing anything locally.

## Build the EXE without local installation
1. Create a GitHub repository and upload `ao3_epub_gui.py` plus `.github/workflows/build-windows.yml` at the indicated paths.
2. In GitHub, open **Actions**, select **Build Windows AO3 converter**, click **Run workflow**.
3. Once completed, download artifact `AO3-HTML-to-EPUB-Windows`, unzip and run the EXE.
4. If organizational policy blocks downloaded executables, do not bypass that restriction; test on a permitted personal machine.

## Next work and acceptance tests
1. Inspect original SiliconAves/AvesO3 1.6.1 Beta `Ao3Librarian.cpp` line-by-line and establish exact AO3 EPUB recognition fields and first-spine HTML selectors. Do not assume `ao3WorkId` alone suffices.
2. Compare official AO3 EPUB with generated output (OPF metadata, first spine preface, chapter navigation). Ignore word count/content drift due to live updates.
3. Run EPUBCheck and inspect visual output; preserve chapter notes, custom work skins and anchor links.
4. On device: check book opens, AO3 recognition, title/author, fandom/relationship tags, indexing, filtering and navigation.
5. Resolve failures and then release tested self-contained Windows executable.

## Important constraints
User cannot install software on current machine; will test packaged build and source on another machine later. Keep precise source-file paths and do not claim unperformed tests. User may return in a new Copilot session with bug reports; use this handoff and the supplied code to resume.
