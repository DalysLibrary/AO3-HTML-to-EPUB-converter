# Test status for Test Build 4 source

## Completed in the development environment

- Python syntax and bytecode compilation passed for all project modules.
- Seven automated tests passed.
- The tests cover:
  - AO3 metadata and Work ID extraction.
  - EPUB creation and structural validation.
  - Preservation of the AO3 preface in generated XHTML.
  - Multi-format orchestration using a controlled writer substitute.
  - Independent skip/overwrite behaviour.
  - Recursive HTML discovery.
  - Mirroring input subfolders in the destination.
  - Output-format validation.
- The supplied `great_happiness.html` sample produced a structurally valid EPUB:
  - Work ID: `77032191`
  - Sections: 3 (preface, work, afterword)
  - Generated size in this environment: 39,709 bytes
- The supplied `A_Pretty_Good_Bad_Idea.html` sample produced a structurally valid EPUB:
  - Work ID: `83263706`
  - Sections: 21 (preface, 19 chapters, afterword)
  - Generated size in this environment: 409,947 bytes

Generated size can differ because ZIP timestamps and source content can differ. Size is not an acceptance criterion.

## Still requiring external testing

The following could not be executed in the current development environment and must be checked before a public release:

1. Installation of the pinned Bookport `v0.4.0` dependency from GitHub.
2. Real AZW3, MOBI and PDF generation with Bookport.
3. Opening AZW3 and MOBI on the intended Kindle devices or reader applications.
4. Visual PDF review, including page breaks, links, images, Unicode and long chapters.
5. The GitHub Actions Windows build from a clean repository checkout.
6. Starting and using the packaged Windows executable on a clean Windows computer.
7. AvesO3 recognition of newly generated EPUB files on the target firmware.

## Recommended acceptance sequence

1. Run the GitHub Actions workflow and confirm all automated tests pass.
2. Download and extract the Windows artifact.
3. Convert one single-chapter and one multi-chapter source to EPUB only.
4. Confirm EPUB behaviour is unchanged from the earlier working build.
5. Repeat with AZW3 only, then MOBI only, then PDF only.
6. Run all four formats together and compare titles, authors and chapter order.
7. Check overwrite off, overwrite on, cancellation and recursive folders.
8. Only then test a larger library.

If the optional writer fails to install or package, keep EPUB enabled and do not publish the other formats as working until the dependency or PyInstaller recipe has been corrected.
