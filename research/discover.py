"""Record bibliographic search scopes. These counts are NOT numbers of curated rules.

The public services change over time. Run from the checkout and redirect stdout
to a new snapshot. Does not submit molecules or download full text.
"""

import csv
import datetime
import json
import sys
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen

TERMS = [
    "phenol",
    "hydroxyl",
    "amine",
    "halogen",
    "fluorine",
    "methyl",
    "nitrile",
    "guanidine",
    "amidine",
    "carbonyl",
    "carboxylic",
    "phosphate",
    "sulfonamide",
    "amide",
    "ester",
    "urea",
    "linker",
    "peptide",
    "benzene",
    "heterocycle",
    "saturated",
    "bridged",
    "spiro",
    "fused",
    "scaffold",
    "pharmacophore",
]


def search(service, query, url, params, unpack, *, writer):
    link = url + "?" + urlencode(params)
    for attempt in range(3):
        try:
            req = Request(link, headers={"User-Agent": "BioIsosterHopping/0.1 (literature survey)"})
            with urlopen(req, timeout=20) as response:
                count, ids = unpack(json.load(response))
            break
        except (OSError, ValueError, KeyError) as error:
            if attempt == 2:
                print(service, query, error, file=sys.stderr)
                count, ids = "", []
            else:
                time.sleep(2**attempt)
    writer.writerow(
        [datetime.date.today(), service, query, count, " ".join(filter(None, ids)), link]
    )
    time.sleep(0.4)


def main(output):
    rows = csv.writer(output, lineterminator="\n")
    rows.writerow(["date", "source", "query", "hits", "sample_identifiers", "url"])
    for term in TERMS:
        query = f"TITLE_ABS:bioisoster* AND TITLE_ABS:{term}"
        search(
            "Europe PMC",
            query,
            "https://www.ebi.ac.uk/europepmc/webservices/rest/search",
            {"query": query, "format": "json", "pageSize": 10},
            lambda r: (r["hitCount"], [x.get("doi", x["id"]) for x in r["resultList"]["result"]]),
            writer=rows,
        )
        output.flush()
    query = "bioisosteric replacement"
    search(
        "PubMed",
        query,
        "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi",
        {"db": "pubmed", "term": query, "retmode": "json", "retmax": 10},
        lambda r: (r["esearchresult"]["count"], r["esearchresult"]["idlist"]),
        writer=rows,
    )
    search(
        "Crossref",
        query,
        "https://api.crossref.org/works",
        {"query.title": query, "rows": 10, "select": "DOI"},
        lambda r: (r["message"]["total-results"], [x["DOI"] for x in r["message"]["items"]]),
        writer=rows,
    )
    search(
        "OpenAlex",
        query,
        "https://api.openalex.org/works",
        {"search": query, "per_page": 10, "select": "id"},
        lambda r: (r["meta"]["count"], [x["id"] for x in r["results"]]),
        writer=rows,
    )
    output.flush()


if __name__ == "__main__":
    main(sys.stdout)
