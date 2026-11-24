# Data sources

## Current runtime sources

- Users may manually enter job listings and profile information.
- Resume text is imported from a local file or browser upload and processed
  locally.
- Users may configure authorized HTTPS JSON job feeds. The configured feed is
  contacted when searching or refreshing; Jobcat does not scrape job boards.
- The Remote OK adapter uses its public API. Follow its current API terms and
  retain source attribution and the listing link.
- No external AI or occupational taxonomy service is required by the runtime.

Feed content is untrusted. Saved source and application URLs are checked for
HTTP(S) schemes; feed requests require HTTPS and have response-size and timeout
limits. Only use sources that you are authorized to access.

## Occupational taxonomy evaluation

No O*NET or ESCO data is currently downloaded, bundled, or queried by Jobcat.
These sources are candidates for a future, versioned skill taxonomy:

- **O*NET:** The downloadable O*NET 31.0 database is described as CC BY 4.0,
  subject to third-party license exceptions. Web Services data has a separate
  license and requires a registered account; that license does not grant
  transferable or sublicensable API-data rights. See the [database
  license](https://www.onetcenter.org/database.html),
  [license agreements](https://www.onetcenter.org/license_agreements.html),
  and [Web Services data license](https://services.onetcenter.org/help/license_data).
- **ESCO:** The [classification](https://esco.ec.europa.eu/en/use-esco) is
  available for download and through an API. EU-owned content is generally
  CC BY 4.0 unless otherwise indicated; attribute the source and indicate
  changes. The API software license (EUPL 1.2) is distinct from the data
  license. Review the [copyright notice](https://esco.ec.europa.eu/en/copyright-notice-esco-skills-competences),
  [download page](https://esco.ec.europa.eu/en/use-esco/download), and
  [API documentation](https://esco.ec.europa.eu/en/use-esco/use-esco-services-api).

This is a preliminary review of public documentation, not legal advice. Before
an import or redistribution, re-check the exact dataset release, individual
license exceptions, attribution requirements, API access conditions, and
current rate limits. Preserve dataset version, source, attribution, and license
alongside imported records.
