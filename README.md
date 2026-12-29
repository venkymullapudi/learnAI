# learnAI

A free course for AI engineering roles: lessons, runnable labs, projects and interview questions.

**Site:** https://venkymullapudi.github.io/learnAI/

- `content/` holds the lessons (Markdown), role tracks and site assets
- `content/deep/` holds the in-depth concept pages
- `content/links.json` controls links between pages, linked terms and references
- `labs/` holds small Python programs that need only the standard library
- `docs/` is the generated site, served by GitHub Pages

## Edit

```bash
pip install markdown pygments
python build.py
```

The build runs every lab a lesson uses and inserts its real output. It stops if a link in `links.json` points to a missing page or section. Commit `docs/` with your change.
