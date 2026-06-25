# Detecting an Exoplanet in Kepler Data

Recovering the confirmed exoplanet **HAT-P-7 b** — its orbital period and radius — directly from real NASA *Kepler* light curves, using the transit method.

![Phase-folded transit of HAT-P-7 b](03_folded_transit.png)

*The phase-folded light curve: thousands of individual brightness measurements from ~4 years of Kepler data, stacked onto a single 2.2-day orbit. The dip is the planet passing in front of its star. Red is the binned average.*

## What it does

Given nothing but a star's name, the script:

1. Downloads the real *Kepler* light curve from the NASA archive (via [`lightkurve`](https://docs.lightkurve.org/)).
2. Cleans it — removes outliers and flattens out the star's slow brightness variations, leaving only the sharp transit dips.
3. Searches for the orbital period using **Box Least Squares (BLS)**.
4. **Phase-folds** the data on that period so every orbit stacks into one clean transit.
5. Estimates the planet's radius from the transit depth.

## Method

When a planet crosses in front of its star (a *transit*), it blocks a small fraction of the starlight, causing a periodic dip in brightness. The fractional depth of that dip equals (R<sub>planet</sub> / R<sub>star</sub>)², so the size of the dip gives the planet's size. The challenge is that a single transit is tiny and buried in noise — the trick is to find the orbital period and fold thousands of orbits on top of each other, building one high-signal transit out of many faint ones.

## Result

Run on HAT-P-7 (a hot Jupiter in the original Kepler field):

| Quantity | This project | Literature |
|---|---|---|
| Orbital period | 2.2047 days | 2.20473 days |
| Planet radius | ~1.3 R<sub>Jup</sub> | 1.51 R<sub>Jup</sub> |

The **period matches the published value to four decimal places**. The radius comes out ~15% low, for a reason worth explaining (below).

| Light curve | Periodogram |
|---|---|
| ![light curve](01_lightcurve.png) | ![BLS periodogram](02_periodogram.png) |

The periodogram's single dominant peak at 2.2 days is the planet's orbital period; the smaller peaks at 1.1 and 4.4 days are aliases (half and double the true period).

## A note on the radius

BLS fits a flat-bottomed **box** to the transit, but a real transit is a rounded "U" with sloped sides (from the planet's finite ingress/egress time and from limb darkening — the star being brighter at its center than its edge). Averaging a box over that shape gives a depth shallower than the true mid-transit depth, which makes the radius come out low. Recovering the literature value of 1.51 R<sub>Jup</sub> requires fitting a proper **limb-darkened transit model** instead of reading the box depth — a natural next step. I think the gap between the quick estimate and the modeled value is the most interesting part of the project.

## Running it

```bash
pip install lightkurve matplotlib numpy
python detect_exoplanet.py
```

The first run downloads ~4 years of Kepler data. To try a different planet, change the `TARGET` variable at the top of the script and change the star's radius.

## Limitations

- Only works for planets that **transit** (orbits seen edge-on). Most known exoplanets, found by radial velocity, do not transit and are invisible to this method.
- Easiest targets are large, short-period planets. Earth-sized planets around Sun-like stars produce ~100 ppm dips, near Kepler's noise floor.
- Reports a single planet; a real multi-planet search would mask each detection and re-run.

## Possible extensions

- Fit a limb-darkened transit model ([`batman`](https://lkreidberg.github.io/batman/)) for an accurate radius, inclination, and impact parameter.
- Iterative multi-planet search (find → mask → repeat).
- Vetting checks (odd-vs-even transit depth, secondary-eclipse search) to distinguish real planets from false positives.

## Data & credits

Light curves from the NASA *Kepler* mission, accessed through the [MAST archive](https://archive.stsci.edu/) via `lightkurve`. HAT-P-7 b was discovered by [Pál et al. (2008)](https://arxiv.org/abs/0803.0746).