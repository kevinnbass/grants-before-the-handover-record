# What the government signed before it changed hands

Between an election and an inauguration there are about eleven weeks. The old administration is still in office, and it can still sign grants that the next one has to pay. This repository counts what was signed in those weeks, from the government's own spending records, and holds it against the same weeks of other years. Each page has the tables, the rule by which a grant counts as new, the script that adds it up again, and what the page does not show.

## The pages

![Fourteen bars, one for each winter from 2012/13 to 2025/26, with the new grants signed from November 5 to January 19, and the one of 2024/25 far above the others](figures/new_grants_of_the_whole_government_after_three_elections/CARD.png)

- [After the election of 2024 the Energy Department signed 500 new grants in 76 days, for $15.1 billion. After the election of 2020 it was 36, for $41 million](figures/energy_department_grants_after_the_election_four_handovers/) · Four handovers and all eighteen winters since 2008, every one of the 500 grants with its day, what had been announced before the election (most of it) and what was picked only after it, and which ones the department later put on its lists of grants to end.
- [In the eleven weeks after the 2024 election the government signed $52 billion in new grants. In the same weeks a year earlier it was $8 billion](figures/new_grants_of_the_whole_government_after_three_elections/) · Fourteen winters by one rule, by department and year, how much of it had been announced before the election (most of it), what was announced only after it, and what the White House said to its staff that December.

## The records

- **The spending site:** [USAspending.gov](https://www.usaspending.gov/), where every department reports its grants. The numbers here come from its public interface and, for fiscal year 2025, also from its complete file of grants, which gives the same total within half a percent.
- **A new grant** is one whose first entry on that site falls into the weeks that are counted. The pages count project grants and cooperative agreements, not loans, not payments to states by formula and not contracts.
- **Signed is not the same as chosen.** Many grants are announced months before they are signed. Where we found the earlier announcement, the page says so.

## Other pages on federal grants

- [What USAID spent, by partner, country and year](https://github.com/kevinnbass/usaid-spending-record)

## How to check it

```sh
sha256sum --check --quiet MANIFEST.sha256 && echo "every file listed matches"
```

Each page has a check of its own that needs only that folder.

Made by scripts and AI models, among them Claude, which is made by Anthropic. The licence is in [LICENSE.md](LICENSE.md).
