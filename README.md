# LISAN CAMeL Tools API

Python API for Arabic morphological analysis using CAMeL Tools and the
`calima-msa-r13` database (Modern Standard Arabic).

## Endpoint

- `GET /api/analyze` — service status.
- `POST /api/analyze` — analyze Arabic text.

Example request:

```json
{
  "text": "مكتوب"
}
```

The response contains candidate analyses. Fields such as root, lemma,
part of speech, pattern, and diacritized form are returned only when
provided by CAMeL Tools. Multiple candidates are preserved.

## Vercel deployment

Import this repository into Vercel. The Vercel install command installs
the Python dependency and downloads the official `morphology-db-msa-r13`
data package. The database is approximately 40.5 MB according to the
CAMeL Tools package documentation.

This API is a separate project and does not change the existing
`lisan-arabic-platform` deployment. Connect it to the LISAN frontend
only after a successful deployment and endpoint test.

## Notes

- This initial service targets Modern Standard Arabic (MSA), not dialects.
- CAMeL Tools is a morphological analyzer, not an Arabic-Russian translator.
- The `calima-msa-r13` database is distributed under GPL-2.0; review
  license obligations before public redistribution.
- Vercel Hobby limits, Python runtime compatibility, build size, and
  function execution limits must be tested during deployment.
