# AO3 File Converter

**AO3 File Converter** is a simple Windows application for turning HTML stories downloaded from [Archive of Our Own (AO3)](https://archiveofourown.org/) into EPUB ebooks. It can convert a whole folder of stories in one go, without needing an internet connection while converting.

The application has an AO3-inspired red-and-cream interface and is designed for readers who prefer buttons and folder selection over command-line instructions.

> **Current release: Test Build 3.** EPUB is the only working output format. AZW3, MOBI and PDF appear as planned options but cannot be selected yet.

## What it can do

- Convert AO3 **Download → HTML** files to EPUB.
- Convert multiple HTML files from one folder in a single batch.
- Keep the story's title, author, available tags, summary, chapters and notes where the source HTML and converter support them.
- Include an AO3 work identifier in EPUB metadata when one can be found in the source.
- Include locally available images referenced by the HTML, subject to supported formats and size limits.
- Show progress and a log of converted, skipped or failed files.
- Skip existing output files, or replace them if you choose **Overwrite existing EPUB files**.
- Stop a batch after the current file using **Cancel after current file**.

**What it does not do:** download stories from AO3, search AO3, convert unrelated web pages, or currently produce AZW3, MOBI or PDF files.

## Getting started (Windows application)

1. Download the Windows build from the project's GitHub **Actions** artifacts or another release location provided by the project maintainer.
2. Extract the downloaded ZIP file.
3. Double-click **`AO3-File-Converter.exe`**. The packaged application is intended to run without installing Python or additional conversion software.
4. If Windows or your organisation blocks an unfamiliar executable, follow your normal security guidance. Do not bypass security restrictions.

**Note:** The GitHub Actions workflow is supplied with the source, but this build has not been independently verified on every Windows configuration.

## How to convert your AO3 downloads

### 1. Download stories as HTML

On AO3, open a work, select **Download**, then choose **HTML**. Save one or more HTML files to a folder on your computer.

### 2. Select the folders

In AO3 File Converter:

1. Next to **AO3 HTML folder**, click **Browse** and select the folder containing your downloaded `.html` or `.htm` files.
2. Next to **Output folder**, click **Browse** and select a *different* folder for the finished ebooks.
3. Leave **EPUB** selected under **Output format**.

The converter looks at HTML files directly inside the selected folder. It does **not** search subfolders.

### 3. Start converting

Click **Convert folder**. The application processes the files one at a time and displays progress and results.

Each source HTML file creates a separate `.epub` file in your chosen output folder. The EPUB filename is based on the source HTML filename, with characters unsupported by Windows replaced where necessary.

### 4. Check your ebooks

Open the output folder and try the EPUBs in your usual ebook reader. For AvesO3, copy a generated EPUB to the device and check that the book opens, its metadata is recognised and the chapter navigation works.

**AvesO3 compatibility is a design goal, not a guarantee:** recognition and indexing have not yet been fully validated against the target firmware on a device.

## Converting more files later

You can add new AO3 HTML files to the same source folder and run another batch.

- **SKIPPED:** An output EPUB with the expected filename already exists, and overwrite is off.
- **OK:** The file was converted and saved.
- **FAILED:** The file could not be converted; the application continues with other files.
- **Overwrite existing EPUB files:** Replaces matching output files. Use this if you have downloaded an updated version of a work and want to convert it again.

The application does not automatically detect whether a story has changed on AO3. It only checks whether the output filename already exists.

## Limitations to know about

- EPUB is the only supported output format in Test Build 3.
- Only HTML files saved using AO3's own download option are intended as input.
- Remote images are **not downloaded** during conversion; some pictures or external media may be missing.
- Complex work skins, unusual formatting and links to notes within a story may not appear or behave exactly as they do on AO3.
- The converter performs basic EPUB structure checks, not a complete EPUBCheck standards audit.
- Large batches are processed sequentially; cancellation takes effect between files.
- Some metadata may be incomplete if it is absent from the downloaded HTML or cannot be extracted.
- Output filenames may collide after invalid filename characters are replaced. Review the output folder when converting similarly named files.

## Troubleshooting

**No HTML files found**  
Make sure the selected folder contains `.html` or `.htm` files directly, rather than in subfolders.

**A file was skipped**  
An EPUB with that output name already exists. Select **Overwrite existing EPUB files** if you want to replace it.

**A file failed**  
Check that it was downloaded from AO3 using **Download → HTML**, then look at the application's log for the error message. Try converting that file on its own.

**An image is missing**  
The converter works offline and does not fetch images hosted on the internet. Locally referenced images must be available alongside the HTML in a supported format.

**The EPUB opens but is not recognised as an AO3 work on AvesO3**  
Please report the firmware version, what the device displays, and whether ordinary reading works. AO3 recognition and metadata indexing still require device-level verification.

**The Windows application does not open**  
Check that you downloaded the Windows executable artifact, extracted the ZIP and are running it on Windows. If there is an error, include the exact message in a bug report.

## For developers: source code and building

The application source is **`ao3_file_converter.py`**. It uses Python, Tkinter and BeautifulSoup, and creates EPUB packages directly. The Windows executable is built using PyInstaller.

To run from source on a computer with Python installed:

```bash
python -m pip install beautifulsoup4
python ao3_file_converter.py
```

To build the Windows executable without installing development tools on your own PC, use the included GitHub Actions workflow at **`.github/workflows/build-windows.yml`**:

1. Place `ao3_file_converter.py` in the repository root and the workflow at the path shown above.
2. In GitHub, open **Actions** → **Build AO3 File Converter for Windows** → **Run workflow**.
3. When the job finishes successfully, download the **AO3-File-Converter-Windows** artifact and extract `AO3-File-Converter.exe`.

The workflow may also run automatically on pushes to the `main` branch.

## AO3, OTW and acknowledgements

This is an **independent, unofficial tool** designed to work with HTML downloads from Archive of Our Own, a project of the [Organization for Transformative Works (OTW)](https://www.transformativeworks.org/).

The converter follows AO3's downloadable HTML structure and uses AO3's published software and ebook output conventions as technical references. Its Python EPUB-generation implementation is not a bundled copy of OTW's Ruby web application. **Compatibility with AO3 formats does not mean this project is developed, approved or supported by OTW.**

OTW publishes the [AO3 application source](https://github.com/otwcode/otwarchive) under **GPL-2.0-or-later**. This project's repository currently includes a `LICENSE` file containing **GNU GPL version 3**. These are distinct licensing facts: the included project license does not change OTW's license, and anyone adding or adapting OTW source code must comply with the applicable licensing terms and preserve required notices.

AO3 and Archive of Our Own are associated with the Organization for Transformative Works. AvesO3 is a separate firmware project; this converter is not an official AvesO3 component.

## Reporting problems

When reporting a bug, please include:

- The application version (Test Build 3).
- What you were trying to convert (single chapter, multiple chapters, unusual formatting, etc.).
- The exact error or unexpected result shown in the log.
- Whether the EPUB opens in another reader and, if relevant, what happens on AvesO3.
- Your Windows version and AvesO3 firmware version, if relevant.

If possible, provide a sample AO3 HTML download that reproduces the issue. Avoid sharing private information or content you do not have permission to distribute.

## Project status

This is a test release. The core HTML-to-EPUB conversion and batch interface are implemented; additional output formats, broader compatibility testing and further polish remain future work.
