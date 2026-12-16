# Direction of the velocity correction in selected JWST moving-target spectra

**Lead researcher · Yu Ge (w2386411651-lang)**  
16 December 2026 · Archival technical note · Not peer reviewed

[中文报告](README.md) · [Methods, scope and data](METHODS.md) · [Exposure table](data/exposures.csv)

**Which direction was used to calculate VELOSYS?** In 62 moving-target observations, the stored correction matches the negative X component of the observatory's barycentric velocity within 0.170 m/s. The [reference direction specified by STScI](https://archive.stsci.edu/jwst/keyword/latest/meta_wcsinfo_velosys.html) gives absolute differences of 382 to 57,474 m/s. In six fixed-field controls these differences are below 0.245 m/s. These are comparisons of projection rules. They do not measure target speeds or establish absolute errors in every extracted spectrum.

![Velocity residuals under each projection](projection.svg)

The [supplementary fixed-field pointings](data/offsets.csv) distinguish two similar astronomical coordinates. For SDSSJ1723+3411, the target direction predicts the velocity correction to 0.073 m/s, compared to 3.346 m/s for the reference point. For the Arches field, the analogous difference is clear in the light-time term. The velocity contrast there is too small to discriminate. Aberration parameters are consistent with the reference pointing. This distinction matters even in the fixed controls.

The spectra provide a separate test of the coordinate convention. For eight Europa visits, reflected sunlight gives residual scatter of 0.482 km/s with the stored correction, 16.163 km/s with the reference projection, and 9.795 km/s with the correction omitted. A mean offset of −2.603 km/s remains in the first case. A relative test across these visits cannot calibrate arbitrary observations.

The X direction corresponds to zero right ascension and zero declination. The data are consistent with a placeholder direction during part of the processing. The actual run-time inputs, processing order, scope across modes, and origin of the difference remain unresolved. This technical note makes no claim of priority or institutional confirmation. Do not replace a wavelength solution based on these sample statistics.

Run `python -B verify.py` from the repository with Python 3.10 or later. The offline calculations start from selected metadata, tabulated timing records and saved cross-correlation curves. [Sources and conventions](METHODS.md) document the reductions behind these tables.
