"""
Detecting an exoplanet from real NASA Kepler data
=================================================
This script downloads a real Kepler light curve, searches for the periodic
dimming caused by a transiting planet, folds the data on that period, and
estimates the planet's radius.

Default target: HAT-P-7 b (= Kepler-2 b), a "hot Jupiter" with a deep,
easy-to-see transit. Swap TARGET below to reproduce any transiting planet.

Requires: lightkurve matplotlib numpy
"""

# %% Imports and target setup -------------------------------------------------
import numpy as np
import matplotlib.pyplot as plt
import lightkurve as lk
import astropy.units as u

TARGET = "HAT-P-7"          # try also: "Kepler-10", "TRAPPIST-1", "WASP-126"
STELLAR_RADIUS = 1.993       # radius of the host star in solar radii (from literature)
PERIOD_RANGE = (1.0, 5.0)   # days; the range to search for the orbital period

# Download the real light curve -----------------------------------------
print(f"Searching NASA archive for {TARGET}...")
search = lk.search_lightcurve(TARGET, mission="Kepler", author="Kepler", cadence="long")
lc = search.download_all().stitch()
print(f"Downloaded {len(lc)} brightness measurements.")

# Clean the data --------------------------------------------------------
lc = lc.remove_nans().remove_outliers(sigma=5)
lc = lc.flatten(window_length=401)

# Show the raw flattened light curve 
ax = lc.scatter(s=1, alpha=0.5)
ax.set_title(f"{TARGET}: flattened Kepler light curve")
plt.tight_layout()
plt.savefig("01_lightcurve.png", dpi=150)

# Find the orbital period with Box Least Squares ------------------------
periods = np.linspace(PERIOD_RANGE[0], PERIOD_RANGE[1], 10000)
bls = lc.to_periodogram(method="bls", period=periods, frequency_factor=500)

planet_period = bls.period_at_max_power
planet_t0     = bls.transit_time_at_max_power
planet_dur    = bls.duration_at_max_power
depth         = bls.depth_at_max_power

print(f"\nDetected orbital period: {planet_period:.5f}")
print(f"Transit duration:        {planet_dur:.4f}")
print(f"Transit depth:           {depth*1e6:.0f} ppm")

ax = bls.plot()
ax.set_title(f"{TARGET}: BLS periodogram (peak = the planet)")
plt.tight_layout()
plt.savefig("02_periodogram.png", dpi=150)

# Phase-fold on the detected period -------------------------------------
folded = lc.fold(period=planet_period, epoch_time=planet_t0)

ax = folded.scatter(s=1, alpha=0.3, label="all data")
folded.bin(time_bin_size=5 * u.min).plot(ax=ax, color="red", lw=2, label="binned")
ax.set_xlim(-0.3, 0.3)
ax.set_title(f"{TARGET}: phase-folded transit")
ax.legend()
plt.tight_layout()
plt.savefig("03_folded_transit.png", dpi=150)

# Estimate the planet's radius ------------------------------------------
# Note: the estimation is ussually pretty off because BLS litteraly fits a box,
# when in reality it is more of a V shape
rp_over_rs = np.sqrt(depth)
rp_solar   = rp_over_rs * STELLAR_RADIUS          # planet radius in solar radii
rp_jupiter = rp_solar * 9.95                      # 1 R_sun = 9.95 R_jupiter
rp_earth   = rp_solar * 109.1                     # 1 R_sun = 109.1 R_earth

print("\n--- RESULT ---")
print(f"Rplanet / Rstar = {rp_over_rs:.4f}")
print(f"Planet radius   = {rp_jupiter:.2f} Jupiter radii  ({rp_earth:.1f} Earth radii)")
print(f"Orbital period  = {planet_period:.4f}")

plt.show()