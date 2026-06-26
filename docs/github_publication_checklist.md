# GitHub Publication Checklist

This repository is designed to be public-safe.

## Safe to commit

- Source code in `src/`, `scripts/`, `sql/`, `dbt/`, `tests/`.
- Custom API source in `api/`.
- Documentation in `README.md`, `docs/`, `frontend/README.md`, `site/README.md`.
- React source in `frontend/src/`, `frontend/public/`, `frontend/package.json`, `frontend/package-lock.json`.
- Static portfolio source in `site/`.
- Small markdown/csv reports that explain model outputs.
- `.env.example`, because it contains placeholders and public URLs only.

## Do not commit

- Real `.env` files or `.env.*` files.
- Raw source dumps in `data/raw/`.
- Processed CSV exports in `data/processed/`.
- Local DuckDB files in `data/warehouse/`.
- Trained binary models in `models/*.joblib`.
- Build outputs such as `frontend/dist/`.
- Dependency folders such as `frontend/node_modules/`.
- Browser profiles, caches, temporary files, local agent folders and OS metadata.
- Personal generated exports such as `output/`.

## Data note

The portfolio app uses generated public/demo analytics files:

- `frontend/public/data.json`
- `site/data.js`

These files should not contain credentials or private user data. They are generated from the ETL/export layer and are kept only so the public demo can render without requiring a database connection.

Before publishing, run:

```powershell
git status --short --ignored
rg -n --hidden -S "(api[_-]?key|secret|token|password|authorization|bearer|client_secret|private_key)" -g "!.git/**" -g "!frontend/node_modules/**" -g "!frontend/dist/**"
```
