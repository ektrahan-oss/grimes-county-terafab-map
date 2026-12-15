"""County roads named as construction routes in the Road Use Agreement between Grimes County and SpaceX.

The agreement is Exhibit B (pages 39 to 48) of the county's fully executed tax abatement agreement.
Its last page lists the Designated Roads: CR 177, CR 176, CR 171, CR 164, CR 166 and CR 266. It does
not limit them to named segments. Only the parts within a mile of the reinvestment zone are drawn. CR 266 is not drawn: neither the state's
road file nor the Census Bureau's has a Grimes County road with that number (checked December 14, 2026).
SpaceX may change the list without the
county's consent to remove roads, and no updated list has been posted.

Road lines: Texas Department of Transportation roadway centerlines (public).

Run by hand when the county posts a changed list:
    python scripts/run_all.py --only haul
"""
import geopandas as gpd

from common import DATA, WORK_CRS, fetch_json, publish_geojson

AGREEMENT = ("https://grimescountytexas.gov/vertical/sites/%7B958238D0-27E6-4F6C-919E-F1D98542C5FD%7D/uploads/"
             "Tax_Abatement_Agreement_-_SpaceX_-_Grimes_County_(FULLY_EXECUTED).pdf")
ROADWAYS = "https://services.arcgis.com/KTcxiTD9dsQw4r7Z/arcgis/rest/services/TxDOT_Roadways/FeatureServer/0/query"
DESIGNATED = ["164", "166", "171", "176", "177", "266"]      # as listed in the agreement
OUT = DATA / "construction_routes.geojson"
NOT_IN_ROAD_FILE = ["266"]                                   # listed, but in no public road file
NEAR_MILES = 1                                               # draw only the parts this close to the reinvestment zone
AS_OF = "December 14, 2026"
POPUP = ("Designated construction route under the Road Use Agreement between Grimes County and SpaceX (June 3, 2026). "
         "Heavy construction trucks are limited to these county roads; $1,000 fine per truck on other county roads. "
         "SpaceX must repair damage and keep a $1 million escrow. SpaceX may update this list, and any updated list has not been posted.")


def main():
    numbers = ",".join(f"'{n}'" for n in DESIGNATED)
    found = fetch_json(ROADWAYS, {"where": f"COUNTY='Grimes' AND RTE_PRFX='CR' AND RTE_NBR IN ({numbers})",
                                  "outFields": "RTE_NBR", "outSR": 4326, "f": "geojson"}, timeout=180)
    roads = gpd.GeoDataFrame.from_features(found["features"], crs=4326)
    missing = sorted(set(DESIGNATED) - set(roads["RTE_NBR"]))
    if missing != NOT_IN_ROAD_FILE:
        raise SystemExit(f"Roads missing from the state road file: {', '.join(missing) or 'none'}; expected {', '.join(NOT_IN_ROAD_FILE) or 'none'}. "
                         "Update NOT_IN_ROAD_FILE. Nothing written.")
    note = (f"The agreement lists {len(DESIGNATED)} county roads. {len(roads['RTE_NBR'].unique())} are drawn. "
            + " ".join(f"County Road {n} is on the list but is not drawn, because public road files show no Grimes County road with that number." for n in missing)
            + f" Only the parts within {NEAR_MILES} mile of the reinvestment zone are drawn. List as signed June 3, 2026; checked {AS_OF}.")
    roads = roads.dissolve("RTE_NBR", as_index=False).sort_values("RTE_NBR").to_crs(WORK_CRS)
    whole = roads.length / 5280
    zone = gpd.read_file(DATA / "reinvestment_zone.geojson").to_crs(WORK_CRS).geometry.union_all()
    roads["geometry"] = roads.intersection(zone.buffer(NEAR_MILES * 5280))
    miles = roads.length / 5280
    roads["name"] = "County Road " + roads["RTE_NBR"]
    roads["description"] = POPUP
    roads["Length"] = [f"About {m:.1f} miles drawn" + ("" if w - m < 0.1 else f", of about {w:.1f} miles in all") for m, w in zip(miles, whole)]
    roads["Drawn"] = [("The whole road." if w - m < 0.1 else "Only the part within a mile of the reinvestment zone.")
                      + " The agreement names the road and does not say which part." for m, w in zip(miles, whole)]
    roads["Source"] = "Road Use Agreement, Exhibit B of the tax abatement agreement (pages 39 to 48); road lines from TxDOT"
    roads["As of"] = AS_OF
    roads["url"] = AGREEMENT
    roads["link"] = "Read the agreement (PDF)"
    size = publish_geojson("haul", "Construction routes", OUT, roads.drop(columns="RTE_NBR"), AGREEMENT, ("road", "roads"), key="name", note=note)
    print(f"Wrote {len(roads)} roads to {OUT.name} ({size / 1024:.1f} KB): " + ", ".join(f"CR {n} {m:.1f} mi" for n, m in zip(roads["RTE_NBR"], miles)))


if __name__ == "__main__":
    main()
