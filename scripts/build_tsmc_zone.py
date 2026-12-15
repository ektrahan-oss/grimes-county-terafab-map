"""Proposed TSMC Reinvestment Zone No. 1, south of College Station in Brazos County.

Source: JETI application J0055 on the Texas Comptroller's website. The application has no boundary
file. It lists the zone's 85 properties by appraisal district property ID and prints 3,231.813 acres
in all. The outline in data/sources/tsmc_zone_outline.geojson was made by hand on December 14, 2026:
the listed IDs were matched to TxGIO StratMap Land Parcels for Brazos County (2026 release), the
shapes were merged, and road strips up to 120 feet wide between listed parcels were filled.
Only the merged outline is kept: no property IDs, owners or addresses.

Run by hand when the application's status changes:
    python scripts/build_tsmc_zone.py
"""
import geopandas as gpd

from common import DATA, WORK_CRS, publish_geojson

APPLICATION = "https://comptroller.texas.gov/economy/development/prop-tax/jeti/application-details.php?id=J0055"
OUTLINE = DATA / "sources" / "tsmc_zone_outline.geojson"
OUT = DATA / "tsmc_zone.geojson"
LISTED_ACRES = 3232            # the application prints 3,231.813
AS_OF = "December 14, 2026"


def main():
    zone = gpd.read_file(OUTLINE)[["geometry"]]
    mapped = round(zone.to_crs(WORK_CRS).area.sum() / 43560)
    if abs(mapped - LISTED_ACRES) > LISTED_ACRES * 0.05:
        raise SystemExit(f"The outline measures {mapped:,} acres, more than 5% off the application's {LISTED_ACRES:,}. Nothing written.")
    zone["name"] = "Proposed TSMC Reinvestment Zone No. 1"
    zone["description"] = ("Proposed TSMC semiconductor campus. College Station ISD approved tax agreement Dec. 10, 2026. "
                           "Governor decision due by Dec. 24. Brazos County vote expected January. "
                           "TSMC has not made a final investment decision.")
    zone["Size"] = f"About {LISTED_ACRES:,} acres listed in the application"
    zone["Location"] = "Brazos County, south of College Station and outside its city limits, around Koppe Bridge Road and Hopes Creek Road"
    zone["Outline"] = (f"Approximate. The application has no boundary file. This outline joins the state's shapes for the 85 properties "
                       f"the application lists, and measures about {mapped:,} acres. It includes some land owned by others.")
    zone["Source"] = "Texas Comptroller, JETI application J0055; parcel shapes from TxGIO"
    zone["As of"] = AS_OF
    zone["url"] = APPLICATION
    zone["link"] = "See the application"
    size = publish_geojson("tsmc", "Proposed TSMC zone", OUT, zone, APPLICATION, ("outline", "outlines"), key="name")
    print(f"Wrote {OUT.name} ({size / 1024:.1f} KB), {mapped:,} mapped acres.")


if __name__ == "__main__":
    main()
