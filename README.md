# learnAI

A free course for AI engineering roles: lessons, runnable labs, projects and interview questions.

**Site:** https://venkymullapudi.github.io/learnAI/

- `content/` holds the lessons (Markdown), role tracks and site assets
- `labs/` holds small Python programs that need only the standard library
- `docs/` is the generated site, served by GitHub Pages

## Edit

```bash
pip install markdown pygments
python build.py
```

The build runs every lab a lesson uses and inserts its real output. Commit `docs/` with your change.
