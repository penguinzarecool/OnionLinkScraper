import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import json

def crawl_table(start_url, base_url):
    results = []

    try:
        resp = requests.get(start_url, timeout=10)
        resp.raise_for_status()
    except Exception as e:
        print(f"Failed to fetch {start_url}: {e}")
        return results

    soup = BeautifulSoup(resp.text, "html.parser")

    rows = soup.find_all("tr")
    # print(f"Found {len(rows)} rows on the start page")

    for i, row in enumerate(rows, start=1):
        title_cell = row.find("td", class_="views-field-title")
        if not title_cell:
            continue

        anchor = title_cell.find("a", href=True)
        name = anchor.get_text(strip=True) if anchor else None
        link = urljoin(base_url, anchor["href"]) if anchor else None

        desc_cell = row.find("td", class_="views-field-field-ransomware-type")
        description = desc_cell.get_text(strip=True) if desc_cell else None

        # print(f"[{i}] Processing: {name} ({link})")

        onion_links = []
        if link:
            try:
                sub_resp = requests.get(link, timeout=10)
                sub_resp.raise_for_status()
                sub_soup = BeautifulSoup(sub_resp.text, "html.parser")

                # Find all cells that hold .onion domains
                onion_cells = sub_soup.find_all(class_="d-inline column column--link column--initial")
                onion_links = [cell.get_text(strip=True) for cell in onion_cells if ".onion" in cell.get_text(strip=True)]

                # print(f"    Found {len(onion_links)} .onion entries")
            except Exception as e:
                print(f"    Failed to fetch sublink {link}: {e}")

        if onion_links:
            results.append({
                "name": name,
                "description": description,
                "onion_links": onion_links,
            })

    return results


if __name__ == "__main__":
    for i in range(6):
        data = crawl_table("https://www.watchguard.com/wgrd-security-hub/ransomware-tracker?active=1&page="+str(i), base_url="https://www.watchguard.com")

        print("\nFinal Results:\n")
        for entry in data:
            print(f"name: {entry['name']}")
            print(f"description: {entry['description']}")
            print("onion links:")
            for link in entry["onion_links"]:
                print(f"  {link}")
            print("-" * 40)  # separator between entries
