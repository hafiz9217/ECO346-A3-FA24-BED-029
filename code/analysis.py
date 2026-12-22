"""ECO346 Assignment 3: world solar power, Python analysis.
Run from any directory: python code/analysis.py
Data are read directly from the course repository; the GeoPackage is held in memory.
"""
from pathlib import Path
from io import BytesIO
from urllib.request import urlopen
import geopandas as gpd
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize, TwoSlopeNorm
from matplotlib.patches import Patch, Circle
from matplotlib.cm import ScalarMappable
from matplotlib.collections import PatchCollection

BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)
REG = 29
MISSING = "#c8ccd0"
SOURCE = "Source: OWID energy data; course repository"

# Read the supplied data directly from its URLs (no input files saved locally).
world = gpd.read_file(BytesIO(urlopen(BASE + "geo/world_ne110.gpkg", timeout=60).read()))
solar = pd.read_csv(BASE + "external/owid_energy_solar.csv")
countries = pd.read_csv(BASE + "countries.csv")
k = ((REG - 1) % 217) + 1
focus = countries.iloc[k-1]
code = focus["iso3"]

valid = solar["iso_code"].notna() & solar["iso_code"].str.strip().ne("") & ~solar["iso_code"].str.startswith("OWID_", na=False)
valid &= solar["solar_share_elec"].notna()
clean = solar.loc[valid, ["iso_code","country","year","solar_share_elec"]].copy()
s23 = clean.loc[clean.year.eq(2023)].copy()
assert not s23.iso_code.duplicated().any(), "Unexpected duplicate country code in 2023"

keys = ["ISO_A3", "ISO_A3_EH", "ADM0_A3"]
joins = {key: world.merge(s23, left_on=key, right_on="iso_code", how="left", validate="many_to_one") for key in keys}
counts = {key: int(join.solar_share_elec.notna().sum()) for key, join in joins.items()}
best = max(keys, key=counts.get)
joined = joins[best]
map_without = joined.loc[joined.solar_share_elec.isna() & joined.ADMIN.ne("Antarctica"), "ADMIN"].tolist()
data_without = s23.loc[~s23.iso_code.isin(world[best])]
focus23 = s23.loc[s23.iso_code.eq(code), "solar_share_elec"]
focus_in_map = bool(world[best].eq(code).any())

print("Focus row:", k, focus["country"], code)
print("Q1: 2023 filtered country count:", len(s23))
print("Q1 join counts:", counts, "best:", best)
print("Q1 map units with no data (excluding Antarctica):", map_without)
print("Q1 data rows with no map unit:", len(data_without))
print("Q1 data rows without map, names:", ", ".join(data_without.country))
print("Q1 focus value:", float(focus23.iloc[0]) if len(focus23) else "no value", "map unit:", focus_in_map)
print("ISO_A3 missed but best key joined:", joined.loc[joined.solar_share_elec.notna() & ~joined.ISO_A3.isin(s23.iso_code), ["ADMIN","ISO_A3",best]].to_string(index=False))

mapped = joined.loc[joined.ADMIN.ne("Antarctica")].copy()
base_world = world.loc[world.ADMIN.ne("Antarctica")].copy()
area = {}
for label, epsg in [("Web Mercator",3857), ("Equal Earth",8857)]:
    p = base_world.to_crs(epsg)
    v = p.geometry.area.groupby(p.CONTINENT).sum()
    area[label] = v / v.sum() * 100
table = pd.DataFrame(area).sort_index()
print("Q2 continent area shares (%):\n", table.round(1).to_string())
table.round(1).to_csv(ROOT/"continent_shares.csv")

# Shared styles: identical breaks for both projection panels.
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"svg.fonttype":"none","figure.facecolor":"white"})
norm23 = Normalize(0, float(s23.solar_share_elec.max()))

def draw(ax, data, projection, variable, cmap, norm, label):
    p = data.to_crs(projection)
    p.plot(column=variable, ax=ax, cmap=cmap, norm=norm, linewidth=.24, edgecolor="#b0b0b0",
           missing_kwds={"color":MISSING, "edgecolor":"#b0b0b0","linewidth":.24})
    ax.set_axis_off()
    ax.set_title(label, fontsize=12, fontweight="bold", pad=12)

def decorate(fig, axes, title, cmap, norm, units, stem):
    fig.suptitle(title, fontsize=18, fontweight="bold", y=.96, color="#132b3e")
    fig.text(.5,.90,SOURCE,ha="center",fontsize=10,color="#53616e")
    sm = ScalarMappable(norm=norm,cmap=cmap)
    fig.colorbar(sm,ax=axes,orientation="horizontal",fraction=.09,pad=.07,aspect=35,shrink=.62,label=units)
    fig.legend(handles=[Patch(facecolor=MISSING,edgecolor="#ffffff",label="No data")],loc="lower center",bbox_to_anchor=(.5,.015),frameon=False)
    fig.subplots_adjust(left=.025,right=.975,top=.85,bottom=.13,wspace=.07)
    fig.savefig(FIG / (stem+".svg"),bbox_inches="tight")
    plt.close(fig)

fig, ax = plt.subplots(figsize=(13,7))
draw(ax,mapped,8857,"solar_share_elec","viridis",norm23,"Equal Earth (EPSG:8857)")
decorate(fig,ax,"Solar share of electricity, 2023 (%)","viridis",norm23,"Solar share of electricity (%)","q1_solar_2023_equal_earth")

fig = plt.figure(figsize=(17,7.4))
axes = [fig.add_axes([.03,.19,.45,.59]),fig.add_axes([.52,.19,.45,.59])]
draw(axes[0],mapped,3857,"solar_share_elec","viridis",norm23,"")
draw(axes[1],mapped,8857,"solar_share_elec","viridis",norm23,"")
fig.suptitle("Solar share of electricity, 2023 (%) — projection comparison",fontsize=18,fontweight="bold",y=.97,color="#132b3e")
fig.text(.5,.90,SOURCE,ha="center",fontsize=10,color="#53616e")
fig.text(.255,.81,"Web Mercator (EPSG:3857)",ha="center",fontweight="bold",fontsize=12)
fig.text(.745,.81,"Equal Earth (EPSG:8857)",ha="center",fontweight="bold",fontsize=12)
fig.colorbar(ScalarMappable(norm=norm23,cmap="viridis"),cax=fig.add_axes([.26,.105,.48,.027]),orientation="horizontal",label="Solar share of electricity (%)")
fig.legend(handles=[Patch(facecolor=MISSING,label="No data")],loc="lower center",bbox_to_anchor=(.5,.01),frameon=False)
fig.savefig(FIG/"q2_projection_comparison.svg",bbox_inches="tight")
plt.close(fig)

# Change is expressed in percentage points, not percent growth.
wide = clean.loc[clean.year.isin([2013,2023])].pivot(index="iso_code",columns="year",values="solar_share_elec").dropna(subset=[2013,2023])
wide["change_pp"] = wide[2023] - wide[2013]
changes = wide["change_pp"].reset_index()
change_map = base_world.merge(changes,left_on=best,right_on="iso_code",how="left",validate="many_to_one")
has_change = change_map.dropna(subset=["change_pp"])
largest = has_change.loc[has_change.change_pp.idxmax()]
fall = int(has_change.change_pp.lt(0).sum())
rise = int(has_change.change_pp.gt(0).sum())
unchanged = int(has_change.change_pp.eq(0).sum())
print("Q3 map countries with change:", len(has_change), "fall:", fall, "rise:", rise, "unchanged:", unchanged)
print("Q3 falling map unit:", has_change.loc[has_change.change_pp.lt(0),["ADMIN","change_pp"]].to_string(index=False))
print("Q3 largest increase on map:", largest.ADMIN, largest.change_pp)
print("Q3 max across all matched-year data:", wide.change_pp.idxmax(), wide.change_pp.max())
print("Q3 focus change:", float(wide.loc[code,"change_pp"]) if code in wide.index else "no change can be computed")

# A diverging palette centers zero because change has both signs.
lim = float(has_change.change_pp.abs().max())
norm_change = TwoSlopeNorm(vmin=-lim, vcenter=0, vmax=lim)
fig, ax = plt.subplots(figsize=(13,7))
draw(ax,change_map,8857,"change_pp","RdBu_r",norm_change,"Equal Earth (EPSG:8857)")
decorate(fig,ax,"Change in solar electricity share, 2013–2023","RdBu_r",norm_change,"Change (percentage points)","q3_solar_change_2013_2023")

# Optional bonus: a Dorling-style population cartogram.
# Use map representative points as anchors; let proportional circles repel one another.
wdi = pd.read_csv(BASE + "wdi_multi.csv",usecols=["iso3","year","pop"])
pop23 = wdi.loc[wdi.year.eq(2023) & wdi["pop"].gt(0),["iso3","pop"]]
assert not pop23.iso3.duplicated().any()
dorling = mapped.merge(pop23,left_on=best,right_on="iso3",how="left",validate="many_to_one").dropna(subset=["pop"]).copy()
anchors = dorling.to_crs(8857).geometry.representative_point()
xy = np.column_stack([anchors.x,anchors.y]) / 1e7
radii = .15*np.sqrt(dorling["pop"].to_numpy()/dorling["pop"].max())
pos = xy.copy()
n = len(pos)
i,j = np.triu_indices(n,1)
# Repeated displacement removes overlap while preserving approximate geographic position.
for step in range(1100):
    if step < 800:
        pos += .007*(xy-pos)
    delta=pos[j]-pos[i]
    dist=np.linalg.norm(delta,axis=1)
    overlap=radii[i]+radii[j]+.002-dist
    sel=overlap>0
    if not sel.any() and step>=800:
        break
    ii,jj=i[sel],j[sel]
    d=delta[sel]/np.maximum(dist[sel,None],1e-12)
    move=.58*overlap[sel,None]*d
    ri,rj=radii[ii],radii[jj]
    np.add.at(pos,ii,-move*(rj/(ri+rj))[:,None])
    np.add.at(pos,jj,move*(ri/(ri+rj))[:,None])

fig,ax=plt.subplots(figsize=(13,7))
cmap=plt.get_cmap("viridis")
for (x,y),r,value in zip(pos,radii,dorling.solar_share_elec):
    ax.add_patch(Circle((x,y),r,facecolor=MISSING if pd.isna(value) else cmap(norm23(value)),edgecolor="#ffffff",linewidth=.4))
ax.set_aspect("equal")
ax.set_xlim((pos[:,0]-radii).min()-.05,(pos[:,0]+radii).max()+.05)
ax.set_ylim((pos[:,1]-radii).min()-.05,(pos[:,1]+radii).max()+.05)
ax.set_axis_off()
ax.set_title("Dorling cartogram — geographic anchors in Equal Earth (EPSG:8857)",fontsize=11,fontweight="bold",pad=10)
fig.suptitle("Solar share of electricity, 2023 (%) — population cartogram",fontsize=17,fontweight="bold",y=.96,color="#132b3e")
fig.text(.5,.90,"Sources: OWID solar share and WDI population; course repository",ha="center",fontsize=10,color="#53616e")
fig.text(.5,.855,"Circle area is proportional to the 2023 population",ha="center",fontsize=10)
fig.colorbar(ScalarMappable(norm=norm23,cmap=cmap),ax=ax,orientation="horizontal",fraction=.08,pad=.07,aspect=35,shrink=.62,label="Solar share of electricity (%)")
fig.legend(handles=[Patch(facecolor=MISSING,label="No solar data")],loc="lower center",bbox_to_anchor=(.5,.015),frameon=False)
fig.subplots_adjust(left=.025,right=.975,top=.81,bottom=.12)
fig.savefig(FIG/"bonus_population_dorling.svg",bbox_inches="tight")
plt.close(fig)
print("Bonus cartogram mapped units with population:",len(dorling),"; units without population:",len(mapped)-len(dorling))
