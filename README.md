# AO3 HTML to EPUB - Test Build 2

This is a Calibre-free prototype with a graphical interface. It converts locally saved **AO3 Download > HTML** files to EPUB, including multi-chapter works. **AvesO3 recognition is not yet confirmed on device.**

## Windows testing: beginner steps
1. Extract the ZIP to a new folder.
2. Install Python 3.10 or newer from python.org. During setup tick **Add Python to PATH**.
3. Open Command Prompt in the extracted folder (type `cmd` in the File Explorer address bar and press Enter).
4. Run: `py -m pip install beautifulsoup4`
5. Run: `py ao3_epub_gui.py`
6. Choose a folder containing AO3 HTML downloads, choose a DIFFERENT output folder, and click **Convert folder**.
7. Review the status log. Open the EPUB in an EPUB reader, and then test it on your AvesO3 device.

The app itself does not use Calibre or the internet. The initial Python and BeautifulSoup installation needs to be done only once.

## Windows executable packaging (optional, not performed here)
On a Windows PC, in the extracted folder:
- `py -m pip install beautifulsoup4 pyinstaller`
- `py -m PyInstaller --onefile --windowed --name AO3-HTML-to-EPUB ao3_epub_gui.py`
- Find the EXE in `dist`.

This produces an EXE that does not require Python to be installed by the recipient. **The EXE has not been built or tested in this Linux environment.** Test it on Windows before sharing it with other users.

## What to test
1. Convert `great_happiness.html`: expect **Preface, Work, Afterword**.
2. Convert `A_Pretty_Good_Bad_Idea.html`: expect **Preface, 19 chapters, Afterword**.
3. Check title, author, fandom, relationships, tags, chapter headings and notes in your EPUB reader.
4. Copy generated EPUBs to AvesO3 and check whether they appear in the AO3 library, whether indexing works, and whether filtering displays the correct metadata.
5. Compare against the official AO3 EPUB as a **structural** reference only. Word count and content can legitimately differ across download dates.
6. If AvesO3 does not recognise the book, please provide the observed behaviour (e.g. regular EPUB only, metadata missing, indexing failure) and, if available, the firmware build version.

## What has been tested here
- Both supplied real AO3 HTML files were parsed and converted successfully.
- The multi-chapter example produced 21 reading sections: preface + 19 chapters + afterword.
- EPUB ZIP layout and XML were checked programmatically.
- No actual Windows GUI session, EPUBCheck run or AvesO3 device test has been performed.

## Known limitations
- Only top-level `.html` and `.htm` files are scanned.
- Remote images are not downloaded; local relative images are embedded when found.
- Some custom AO3 work skins, complex formatting and chapter-internal links may differ from the original AO3 EPUB. Internal `#anchor` links are currently omitted rather than rewritten across chapter files.
- AO3 work IDs are written as `ao3WorkId` OPF metadata when detected. The exact compatibility with AvesO3 1.6.1 Beta still needs verification against the implementation and device.
- EPUB XML/container checks are basic and do not replace EPUBCheck.
- The source HTML is never modified. Existing output EPUBs are skipped unless **Overwrite** is selected.
