# AI Seminar: Fuzzy Logic and Mamdani Inference

The report is in [`src/main.tex`](src/main.tex). It uses the included `src/IEEEtran.cls` and A4 conference layout. Task assignments are visible in the report and also recorded in [`workload.md`](workload.md).

## 1. Install VS Code and the LaTeX extension

1. Download and install [Visual Studio Code for Windows](https://code.visualstudio.com/download), or update your existing installation.
2. Open VS Code and press **Ctrl+Shift+X** to open Extensions.
3. Search for **LaTeX Workshop**, published by **James Yu**, and click **Install**. Check the extension ID is `James-Yu.latex-workshop`. You can also use its [official Marketplace page](https://marketplace.visualstudio.com/items?itemName=James-Yu.latex-workshop).

The extension provides editor and PDF-preview features. Install MiKTeX next to supply the actual compiler.

## 2. Download and install MiKTeX

1. Open the [official MiKTeX download page](https://miktex.org/download), select Windows, and download the Basic MiKTeX Installer.
2. Run the installer, review the license, and choose a **private installation for your user account**.
3. Keep the default installation folder unless you need a different location.
4. Select **A4** as the preferred paper size.
5. Set missing-package installation to **Always** so required packages can download during compilation. This needs an internet connection.
6. Finish the installation. See the [official Windows installation instructions](https://miktex.org/howto/install-miktex) if the installer screens differ.

Open **MiKTeX Console** from the Windows Start menu. Under **Updates**, choose **Check for Updates**, then **Update now**. Under **Settings → General**, confirm automatic installation of missing packages is enabled. These controls are described in the [MiKTeX Console guide](https://miktex.org/howto/miktex-console).

Completely close and reopen VS Code after installation so it receives the updated executable search path.

## 3. Check that the compiler is available

In VS Code, open **Terminal → New Terminal** and use PowerShell:

```powershell
pdflatex --version
where.exe pdflatex
```

The first command should print version information; the second should show the executable's location. If either fails, follow the PATH troubleshooting below before building.

## 4. Set up the workspace JSON file

1. Choose **File → Open Folder** and open the project root, `AI Seminar`, containing `README.md`, `docs`, and `src`.
2. Press **Ctrl+Shift+P** and run **Preferences: Open Workspace Settings (JSON)**. For a single-folder workspace, this opens or creates `.vscode/settings.json`.
3. Paste the configuration below and save. If settings already exist, merge these entries into the existing outer `{ ... }` object; preserve unrelated settings. Workspace settings are documented in the [VS Code settings guide](https://code.visualstudio.com/docs/configure/settings).

```json
{
  "latex-workshop.latex.autoBuild.run": "never",
  "latex-workshop.latex.outDir": "%DIR%",
  "latex-workshop.latex.recipe.default": "first",
  "latex-workshop.view.pdf.viewer": "tab",
  "latex-workshop.latex.tools": [
    {
      "name": "pdflatex",
      "command": "pdflatex",
      "cwd": "%DIR%",
      "args": [
        "-synctex=1",
        "-interaction=nonstopmode",
        "-file-line-error",
        "-halt-on-error",
        "-output-directory=%OUTDIR%",
        "%DOC_EXT%"
      ]
    }
  ],
  "latex-workshop.latex.recipes": [
    {
      "name": "pdflatex twice",
      "tools": ["pdflatex", "pdflatex"]
    }
  ]
}
```

This recipe runs in the main file's directory and writes output there. Two passes resolve the report's cross-references and inline bibliography. Automatic builds are disabled; build manually after saving. The placeholders and recipe settings follow the [LaTeX Workshop compilation guide](https://github.com/James-Yu/LaTeX-Workshop/wiki/Compile).

This project does not currently use a `.bib` file, so no BibTeX step is needed. The custom recipe calls `pdflatex` directly and does not require Perl. LaTeX Workshop's default `latexmk` recipe does require Perl with MiKTeX; see its [installation requirements](https://github.com/James-Yu/LaTeX-Workshop/wiki/Install).

## 5. Build and view the report

1. Open **`src/main.tex`**, not `conference_101719.tex`, which is the original template.
2. Save with **Ctrl+S**.
3. Press **Ctrl+Alt+B**, or run **LaTeX Workshop: Build LaTeX project** from the Command Palette. If selecting a recipe explicitly, choose **pdflatex twice**. See the [build command documentation](https://github.com/James-Yu/LaTeX-Workshop/wiki/Compile#building-the-document).
4. Allow the first build time to download any missing packages. Check **View → Output → LaTeX Workshop** for progress or errors.
5. After a successful build, run **LaTeX Workshop: View LaTeX PDF file** from the Command Palette. The PDF opens in a VS Code tab with the configuration above. See the [PDF viewer documentation](https://github.com/James-Yu/LaTeX-Workshop/wiki/View).

The generated report is **`src/main.pdf`**. Auxiliary files such as `main.aux`, `main.log`, and `main.synctex.gz` are also generated in `src`. Save and rebuild after edits to refresh the PDF.

### Build from PowerShell instead

Starting in the project root:

```powershell
Set-Location -LiteralPath '.\src'
pdflatex -synctex=1 -interaction=nonstopmode -file-line-error -halt-on-error main.tex
pdflatex -synctex=1 -interaction=nonstopmode -file-line-error -halt-on-error main.tex
```

Run the second pass only after the first succeeds. Keep `IEEEtran.cls` beside `main.tex`.

## Troubleshooting

| Problem | What to do |
| --- | --- |
| `pdflatex` is not recognized, or `spawn pdflatex ENOENT` | Restart VS Code first. If it still fails, locate the folder containing `pdflatex.exe` in your MiKTeX installation. Open Windows **Edit environment variables for your account**, edit the user **Path**, and add that folder. A common per-user location is `%LOCALAPPDATA%\Programs\MiKTeX\miktex\bin\x64`; verify your actual location. Restart VS Code and rerun the compiler checks. |
| A package or `.sty` file is missing | Check the internet connection, enable automatic package installation in MiKTeX Console, and check for updates. Rebuild. If using prompted installation, check for a MiKTeX dialog waiting behind VS Code. |
| A Perl or `latexmk` error appears | Select **pdflatex twice** and confirm the workspace JSON is saved. This guide's recipe does not invoke `latexmk`. |
| `IEEEtran.cls` cannot be found | Confirm `src/IEEEtran.cls` exists and build `src/main.tex`. For terminal builds, change into `src` first. |
| The PDF contains sample conference-template text | Activate `src/main.tex` and rebuild; make sure you view `main.pdf`, not `conference_101719.pdf`. |
| References display `??` | Finish both passes. If they remain unresolved, inspect the log for undefined labels or citations. |
| The build fails or the PDF remains unchanged | Read the first compiler error in `src/main.log` or the LaTeX Workshop output channel, correct it, and rebuild. An older PDF can remain after a failed build. |

The report currently includes intentional TODO placeholders and visible team-assignment notes. Fill in the content and remove drafting notes when preparing the final submission.
