# AO3 File Converter

AO3 File Converter is a Windows desktop application for converting original **Archive of Our Own (AO3) HTML downloads** in bulk.

The application works offline. It does not download works, sign in to AO3, or send files anywhere.

## Output formats

| Format | Purpose | Notes |
|---|---|---|
| **EPUB** | E-readers and reading apps | Primary format. Preserves the AO3 preface, Work ID, metadata, chapters, notes and local images. This is the format intended for AvesO3 recognition. |
| **AZW3** | Modern Kindle sideloading | Derived from the generated EPUB. Keeps modern XHTML/CSS where the target format supports it. |
| **MOBI** | Older Kindle devices and older apps | Legacy Kindle format. Complex styling may be simplified by the format. |
| **PDF** | Fixed-page reading or printing | Derived from the EPUB. Text reflows into fixed pages and will not behave like an ebook on small screens. |

You may select one format or several formats in the same batch.

> **AvesO3 note:** AvesO3's AO3 library recognition is EPUB-specific. AZW3, MOBI and PDF are provided for other readers; they should not be expected to appear as AO3 EPUBs in AvesO3.

## Main features

- Converts every `.html` or `.htm` file in a selected folder.
- Optional scanning of subfolders.
- Creates EPUB, AZW3, MOBI and PDF files.
- Allows several output formats in one run.
- Preserves AO3 title, author, Work ID, summary, tags and chapter order where present in the source HTML.
- Preserves author notes, end notes, inline formatting, work-skin CSS and supported local images.
- Does not fetch remote images or other Internet content.
- Skips existing files unless **Overwrite existing files** is selected.
- Continues after an individual file fails and records the reason in the log.
- Builds as a single Windows executable through GitHub Actions.

## Beginner's guide

### 1. Download AO3 works as HTML

For each work on AO3, use **Download > HTML**. Do not use **Save page as** in a web browser: browser-saved pages may have a different structure.

Place the downloaded HTML files in one folder. Local images may be kept beside the HTML file if the document refers to them with a local relative path.

### 2. Start the application

1. Download `AO3-File-Converter-Windows.zip` from the repository's latest GitHub Actions build.
2. Extract the ZIP file.
3. Open `AO3-File-Converter.exe`.
4. If Windows SmartScreen appears, review the publisher information and choose whether to run the unsigned test build. The project does not currently use a paid code-signing certificate.

The packaged application includes its conversion dependencies. A normal Windows user does not need to install Python or a separate ebook program.

### 3. Choose folders

- **AO3 HTML folder:** the folder containing the downloaded AO3 HTML files.
- **Destination folder:** a separate folder where converted books will be saved.
- **Include subfolders:** also finds HTML files below the selected input folder and mirrors those subfolders in the destination, preventing equal filenames from colliding.

Using a separate destination prevents converted files from becoming mixed with source downloads.

### 4. Choose output formats

Select at least one of **EPUB**, **AZW3**, **MOBI** and **PDF**. EPUB is selected by default.

For the first test, convert one or two works to EPUB and one additional format. Open the results in the devices or apps you plan to use before processing a large collection.

### 5. Convert

Click **Convert files**. The progress bar counts each requested format as one job. The log shows:

- `OK` — the output was created.
- `SKIPPED` — a file with that name already existed and overwrite was not selected.
- `FAILED` — the file could not be converted; the reason follows the filename.

**Cancel after current file** stops before the next HTML source starts. It does not interrupt a file while it is being written.

## File naming

Output filenames use the source HTML filename, with characters that Windows does not allow replaced by underscores. For example:

```text
A_Pretty_Good_Bad_Idea.html
A_Pretty_Good_Bad_Idea.epub
A_Pretty_Good_Bad_Idea.azw3
A_Pretty_Good_Bad_Idea.mobi
A_Pretty_Good_Bad_Idea.pdf
```

This avoids collisions between different works that happen to share a title.

## Important limitations

- Input must be an original AO3 HTML download containing the `preface` and `chapters` sections.
- Remote images are deliberately not downloaded. An image is included only when it exists locally, uses a safe relative path and is a supported type.
- Work skins can use browser CSS that a particular ebook format or reader does not support.
- MOBI is an old format and can lose layout details that EPUB or AZW3 can keep.
- PDF uses fixed pages, so line and page breaks depend on page size and font metrics.
- Password-protected, DRM-protected and damaged files are not supported.
- EPUB structure is checked automatically, but recognition and appearance still need testing on the intended reader or firmware.
- This multi-format build is a test build. Keep the original HTML downloads until the results have been checked.

## Troubleshooting

### "Not an AO3 Download > HTML file"

Download the work again with AO3's **Download > HTML** option. A page saved through the browser may not contain the required AO3 download structure.

### AZW3, MOBI or PDF says the optional-format engine is missing

This message applies when running the source directly. Install the repository requirements as described under **Developer setup**, or use the packaged Windows build. GitHub Actions installs and bundles the engine automatically.

### Images are missing

The application does not access the Internet. Confirm that the image is stored locally and that the HTML uses a relative path to that file. Remote `http://` and `https://` image links are skipped.

### A file was skipped

A same-named output already exists. Choose a different destination, remove the old output, or select **Overwrite existing files**.

### Windows blocked the application

The test executable is unsigned. Only use builds produced by a repository and commit you trust. A SHA-256 file hash is printed in the GitHub Actions build log.

### Conversion failed for one work

Keep the source HTML and copy the complete `FAILED` line from the log when opening an issue. Include the selected output format and Windows version. Do not upload a work publicly unless you have permission to share it.

## Privacy and responsible use

All conversion happens on the local computer. The application makes no AO3 requests and contains no account or download automation.

Use the application only with files you are permitted to possess and convert. Authors retain rights in their works. Conversion does not grant permission to redistribute a work.

## Technical design

The conversion pipeline is:

```text
AO3 HTML -> AO3 parser -> EPUB package -> optional AZW3 / MOBI / PDF writers
```

`ao3_epub.py` is the primary parser and EPUB generator. `ao3_formats.py` coordinates optional formats without changing that EPUB path. AZW3, MOBI and PDF are generated from the same validated EPUB so their title, author, description and available subjects begin from one metadata source.

The project is an independent Python implementation informed by AO3's published download structure, ebook conventions and the open-source OTW Archive code. It does not copy or run the OTW Rails application, and it is not affiliated with or endorsed by the Organization for Transformative Works or Archive of Our Own.

## Repository layout

```text
AO3_File_Converter/
├── ao3_epub.py                         # AO3 parser and EPUB writer
├── ao3_formats.py                      # AZW3/MOBI/PDF orchestration
├── ao3_file_converter.py               # GUI and command-line entry point
├── ao3_file_converter.spec             # PyInstaller build recipe
├── requirements.txt                    # Runtime source dependencies
├── requirements-build.txt              # Windows build dependencies
├── tests/test_converter.py             # Automated tests
├── .github/workflows/build-windows.yml # GitHub Actions Windows build
├── THIRD_PARTY_NOTICES.md
├── TESTING.md                          # Current verification status and acceptance plan
├── LICENSE
└── README.md
```

## Developer setup

Python 3.12 is used by the automated build.

```bash
python -m venv .venv
```

Activate the environment, then install dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements-build.txt
```

Run tests:

```bash
python -m unittest discover -s tests -v
```

Start the GUI:

```bash
python ao3_file_converter.py
```

Command-line example:

```bash
python ao3_file_converter.py --input "C:\AO3 HTML" --output "C:\AO3 Books" --formats epub,azw3,mobi,pdf --recursive
```

## Building the Windows application on GitHub

1. Upload the repository files with the workflow at `.github/workflows/build-windows.yml`.
2. Open the repository's **Actions** tab.
3. Select **Build AO3 File Converter for Windows**.
4. Choose **Run workflow**.
5. After the job completes, download the `AO3-File-Converter-Windows` artifact.
6. Extract `AO3-File-Converter-Windows.zip` and test the executable.

The workflow runs automated tests before building. It fails if the executable is missing or unexpectedly small.

## Testing checklist before a release

- Convert a single-chapter AO3 HTML download.
- Convert a multi-chapter work with chapter notes and end notes.
- Test Unicode characters and long filenames.
- Test local images and a work skin.
- Compare EPUB metadata with an AO3-downloaded EPUB of the same work.
- Confirm AO3 recognition on the target AvesO3 firmware.
- Open AZW3 and MOBI on the intended Kindle or reader app.
- Check page breaks, links and images in PDF.
- Run a larger folder with overwrite both off and on.
- Test the packaged executable on a clean Windows computer.

## Licences and acknowledgements

Project code is distributed under the licence in `LICENSE` (GNU GPL version 3). Runtime and build dependencies retain their own licences; see `THIRD_PARTY_NOTICES.md`.

Archive of Our Own is a project of the Organization for Transformative Works. AO3 and OTW names and marks belong to their respective owners.
