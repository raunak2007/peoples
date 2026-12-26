# Diaspora origin research data

This branch holds the data, scripts and result tables from my work on where immigrant communities come from. It covers Chinese, Indian, Pakistani, Bangladeshi, Filipino, Mexican, Vietnamese and other groups in the US, Canada and Europe. It shares no history with `main` and none of it feeds the map.

## Where to start

Open `results/index.csv`. It lists 188 tables with the date and columns of each one.

- `results/` has one CSV per table. When two tables cover the same place, use the later one because I corrected several estimates along the way.
- `data/` has the source extracts and intermediate files. I compressed the larger files with gzip.
- `scripts/` has the Python that made them. The folder names match the ones in `data/`.

## How reliable it is

Most origin shares are estimates. I inferred them from Facebook friendship ties, census language and birthplace answers and surnames. Treat a gap of 5 or 10 points as noise unless the table gives a tighter range.

The community and caste tables are the weakest. They rest on surnames or on my own assumptions about national levels. Surnames can't tell you the caste or home region of any one person.

ZIP code figures apply the mix of a larger census area to each ZIP code. Neighboring ZIP codes can share the same percentages for that reason.

## What I left out

- Files that list people by name such as political donors, licence holders and election candidates. I also left out the hashed versions and the full surname lists by ZIP code.
- Surname counts from 1 to 4 in the remaining surname tables.
- GADM boundary files because their licence doesn't allow redistribution. You can download them from https://gadm.org.
- PDFs, scans and saved web pages.

Some scripts need those files, so they won't run from this branch alone. The scripts also expect uncompressed inputs in the original working folder. I haven't tested a full rerun from this copy.

## Main sources

- [Census microdata](https://www2.census.gov/programs-surveys/acs/data/pums/2024/5-Year/) and [Census tables](https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/data/5YRData/)
- [Facebook Social Connectedness Index](https://data.humdata.org/dataset/social-connectedness-index) from Meta
- [Statistics Canada](https://www150.statcan.gc.ca/) and the [UK Office for National Statistics](https://www.ons.gov.uk/) census tables
- [Elections Canada](https://www.elections.ca/) donor records and the US [health provider registry](https://npiregistry.cms.hhs.gov/), used only for surname counts
