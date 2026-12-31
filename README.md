# Diaspora research data

This branch holds the data, scripts and result tables from my work on where immigrant communities come from. It covers Chinese, Indian, Pakistani, Bangladeshi, Filipino, Mexican, Vietnamese and other groups in the US, Canada and Europe. It also has tables on jobs, income, migration, colleges and high schools. It shares no history with `main` and none of it feeds the map.

## Where to start

Open `results/index.csv`. It lists 343 tables with the date and columns of each one.

- `results/` has one CSV per table. When two tables cover the same place, use the later one because I corrected several estimates along the way.
- `data/` has the source extracts and intermediate files. I compressed the larger files with gzip.
- `scripts/` has the Python that made them. The folder names match the ones in `data/`.

## How reliable it is

Most origin shares are estimates. I inferred them from Facebook friendship ties, census language and birthplace answers and surnames. Treat a gap of 5 or 10 points as noise unless the table gives a tighter range.

The community and caste tables are the weakest. They rest on surnames or on my own assumptions about national levels. Surnames can't tell you the caste or home region of any one person.

ZIP code figures apply the mix of a larger census area to each ZIP code. Neighboring ZIP codes can share the same percentages for that reason.

## School and college tables

Tables 288 to 295 cover colleges. Tables 296 to 335 cover high schools. `data/hs/school-estimates.csv` covers 2,518 public high schools that are at least 7% Asian. It includes the magnet and charter schools that the top 50 tables skip. Indian, Chinese and Telugu estimates are there only for schools that are at least 18% Asian.

Schools report one Asian total. I split it by group using the mix of Asian residents near each school, so the group shares are estimates and not school records. In California I averaged that mix with the home languages the state reports. The estimates at the top California schools missed those language counts by about 6 points for Indian and Chinese students and 3 points for Korean students.

The Telugu shares are the roughest. The census splits Indian languages only for areas of 100,000 people or more. I scaled those shares up by 1.4 because they came out too low against school records in California and New Jersey. I assumed the same gap in other states.

The attendance zones date from 2015-16. Selective schools may not match the area around them. When a school has only a few Asian students the group counts are close to guesses.

## Hindi belt tables

Tables 336 to 338 rank US counties by Facebook ties to Uttar Pradesh, Madhya Pradesh and Haryana. They cover counties with at least 5,000 Indian residents. `data/hin/us-county-ties.csv` has 3,106 counties. The scripts are in `scripts/belt`.

These tables count friendship ties and not people. I weighted each Indian district by an estimate of its Facebook users. I then multiplied by county population to get each county's share of US ties. The census has no count of people from each Indian state to compare against.

Ties to Haryana follow ties to Punjab closely (r = 0.78 across counties). Read table 338 as Haryana origin and not as Haryanvi speakers.

Tables 342 to 344 split Haryana by region. US ties to its northern and western districts match Punjab's (r = 0.89 and 0.88 across 159 counties). Central Haryana is at 0.78. The south is at -0.21 because Gurgaon and Faridabad hold nearly all of its ties. The match could come from Punjabis living in Haryana or shared migration routes or friendships across the state border. These tables can't tell which.

Table 345 lists 15 districts outside Punjab and Haryana whose ties reach the same US counties and the same countries as Punjab's. I picked cutoffs of r above 0.6 for counties and about 0.4 for countries. `data/hin/india-district-punjab-match.csv` has all 633 districts.

At least 1% of people were Sikh in 11 of the 14 listed districts with 2011 census figures. That was true of 8 of the other districts outside Punjab and Haryana. The Sikh shares come from a [public copy](https://github.com/nishusharma1608/India-Census-2011-Analysis) of the census table. Its population and Sikh totals match the official ones. Newer districts have no Sikh share. The Facebook data I used has no Jammu and Kashmir districts.

Connecticut has no Indian resident counts here because the census now reports planning regions there. I included its three largest counties without that screen.

Table 341 found no reliable link between Hindi belt ties and 11 traits of Hindi speakers across 27 states.

## Kolkata flight tables

Tables 346 to 348 look at which nonstop flights could work from Kolkata. Jeddah or Riyadh and Muscat look strongest. London is possible but risky because earlier airlines left over weak business class demand.

Table 347 multiplies ties per resident by each country's rounded population. It misses tourists and pilgrims and business travelers. It comes out too low where few people use Facebook, so I left out Hong Kong and mainland China.

The passenger counts come from a [public copy](https://github.com/shashikiran797/aviation-statistics) of the Indian aviation regulator's data. They run through September 2026 and have no figures for January to March 2026. The yearly figures in table 346 add the four latest quarters available. I didn't check flight rights or airport slots or fares.

## Dhaka flight tables

Tables 349 to 351 do the same for Dhaka. Milan or Venice looks like the strongest new route because northern Italy has 49% of Italy's estimated ties to Bangladesh and only Rome has a nonstop. New York has strong ties too but Bangladeshi airlines can't fly to the US until the FAA raises the country's safety rating.

I found no passenger counts by route for Dhaka. Table 350 uses weekly departures from a [route map](https://www.gcpromap.com/airports/dac/) dated October 12 2026 instead. It counts nonstop flights only, so London looks low because most of its flights stop on the way. Ties to Indonesia look too high to trust. The US is 100 in both the Kolkata and Dhaka tables, so don't compare scores between the two cities.

## What I left out

- Files that list people by name such as political donors, licence holders and election candidates. I also left out the hashed versions and the full surname lists by ZIP code.
- Surname counts from 1 to 4 in the remaining surname tables.
- GADM boundary files because their licence doesn't allow redistribution. You can download them from https://gadm.org.
- PDFs, scans and saved web pages.
- Raw census microdata, attendance zone maps and the national school file. They are large and free to download from the links below.

Some scripts need those files, so they won't run from this branch alone. The scripts also expect uncompressed inputs in the original working folder. I haven't tested a full rerun from this copy.

## Main sources

- [Census microdata](https://www2.census.gov/programs-surveys/acs/data/pums/2024/5-Year/) and [Census tables](https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/data/5YRData/)
- [Facebook Social Connectedness Index](https://data.humdata.org/dataset/social-connectedness-index) from Meta
- [Statistics Canada](https://www150.statcan.gc.ca/) and the [UK Office for National Statistics](https://www.ons.gov.uk/) census tables
- [Elections Canada](https://www.elections.ca/) donor records and the US [health provider registry](https://npiregistry.cms.hhs.gov/), used only for surname counts
- [National Center for Education Statistics](https://nces.ed.gov/ccd/files.asp) enrollment by school for 2024-25 and [attendance zones](https://nces.ed.gov/programs/edge/data/SABS_1516_SchoolLevels.zip) for 2015-16
- [California Department of Education](https://www.cde.ca.gov/ds/ad/fileselsch.asp) home language counts and [New Jersey school reports](https://www.nj.gov/education/sprreports/)
- [University of California](https://visualizedata.ucop.edu/t/Public/views/Disaggregateddata/Enrollment) undergraduate counts by ethnic group
- [Quadfile](https://www.quadfile.org/) copies of college Common Data Sets, used under CC BY 4.0
