# Third-party notices

AO3 File Converter uses or refers to the following projects. Each project remains under its own licence.

## Bookport

- Project: `puretechteam/bookport`
- Version used by this source bundle: `v0.4.0`
- Purpose: read the generated EPUB and write AZW3, MOBI and PDF
- Licence: MIT
- Source: https://github.com/puretechteam/bookport

Bookport is installed by `requirements.txt` and bundled into the Windows executable by the PyInstaller specification. Its licence is compatible with distribution in this GPL-licensed application, but its copyright notice and licence must remain available to recipients.

## Beautiful Soup

- Project: Beautiful Soup 4 (`beautifulsoup4`)
- Purpose: parse AO3 HTML downloads
- Licence: MIT
- Source: https://www.crummy.com/software/BeautifulSoup/

## PyInstaller

- Project: PyInstaller
- Purpose: package the application as a Windows executable
- Licence: GPL-2.0-or-later with an exception permitting distribution of bundled applications
- Source: https://pyinstaller.org/

PyInstaller is a build dependency and is not used by the application after packaging.

## Organization for Transformative Works Archive code

- Project: `otwcode/otwarchive`
- Purpose: reference for AO3's published download structure and ebook conventions
- Licence: GPL-2.0-or-later
- Source: https://github.com/otwcode/otwarchive

The converter is an independent implementation. It does not package or run the OTW Ruby on Rails application.

## Names and marks

Archive of Our Own and AO3 are projects of the Organization for Transformative Works. Project and product names are used only to describe compatibility and file provenance. No endorsement is implied.
