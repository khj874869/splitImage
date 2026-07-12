# SVG Grid Splitter

Split one SVG into an exact grid of PNG tiles with Inkscape. Paths and dimensions are supplied through the CLI, so the tool works on Windows, macOS, and Linux without source edits.

```bash
python splitToImage.py input.svg output --rows 4 --columns 3 --dpi 600
```

Use `--inkscape "C:\\Program Files\\Inkscape\\bin\\inkscape.exe"` when Inkscape is not on `PATH`. Row and column placeholders are available in `--basename`, for example `tile_{row}_{column}.png`.

Run the dependency-free parser tests with:

```bash
python -m unittest -v
```
