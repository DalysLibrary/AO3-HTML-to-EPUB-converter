# AO3 File Converter - Test Build 3

Offline AO3 HTML to EPUB batch converter. No Calibre required.

## Changes
- Renamed application and Windows executable to AO3 File Converter.
- AO3-inspired red, cream and grey Tkinter interface.
- Output-format selector: EPUB enabled; AZW3, MOBI and PDF visible but disabled pending separate backend implementations.
- The EPUB conversion functions are unchanged from the supplied working Test Build 2.

## Windows build using GitHub Actions
Upload `ao3_file_converter.py`, `LICENSE`, and `.github/workflows/build-windows.yml` to your repository at those paths. Open Actions > Build AO3 File Converter for Windows > Run workflow. Download and extract the AO3-File-Converter-Windows artifact, then launch `AO3-File-Converter.exe`. The workflow has not been executed here.

## Use
Choose a folder containing AO3 Download > HTML files, select an output folder, leave EPUB selected, and click Convert folder. Existing EPUBs are skipped unless Overwrite is selected. The converter processes top-level HTML files sequentially.

## Notes
AvesO3 recognition is not yet verified against the original firmware parser on-device. Other ebook formats are not implemented in this build. No Windows GUI or EXE execution test has been performed in this environment.
