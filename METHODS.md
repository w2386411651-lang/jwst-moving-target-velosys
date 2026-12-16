# Methods and provenance

[中文报告](README.md) · [English summary](ENGLISH.md) · [Offline checks](verify.py)

## Sample

The [main sample](data/exposures.csv) has 68 distinct calibrated exposures with distinct start times. It includes NIRSpec IFU G395H/F290LP NRS2 and MIRI MRS short-channel observations. Most use SDP 2026_2a and calibration software 3.0.0. An exposure of comet C/2014 UN271 uses SDP 2026_1b and calibration software 2.0.1. Its companion pointing was processed with different software and was taken at a different time. Comparing them cannot isolate a version effect.

We first examined 30 Europa and four Ganymede exposures. We then included Enceladus, Pluto and Orcus and four fixed fields. The expanded sample adds five MIRI observations, two observations of C/2014 UN271 and 20 of 3I/ATLAS. The observations are clustered by program and object. They were selected to test a particular explanation of a discrepancy. No population frequency or formal discovery significance is inferred.

The data tables contain selected header cards, source URLs, lengths and SHA-256 hashes. Each header hash covers exactly the first `header_bytes` bytes of the named public FITS file, including both primary and SCI headers with FITS padding. A later reprocessing can change the contents at the same URL. The raw images and proprietary software are not included. The [aberration sample](data/aberration.csv) overlaps the main sample. It contains 36 uncalibrated and seven calibrated headers for 43 NIRSpec exposures.

## Projection

For right ascension α and declination δ in degrees, convert to radians and form the unit vector

```text
n = (cos δ cos α, cos δ sin α, sin δ)
v = (JWST_DX, JWST_DY, JWST_DZ)          km/s
Vref = -1000 dot(v, n)                   m/s
Vx   = -1000 JWST_DX                     m/s
residual = VELOSYS - prediction          m/s
```

The [keyword dictionary](https://archive.stsci.edu/jwst/keyword/latest/meta_wcsinfo_velosys.html) uses RA_REF and DEC_REF. We also check TARG_RA and TARG_DEC in the two offset controls. The [NIRSpec wavelength transform](https://github.com/spacetelescope/jwst/blob/3.0.0/jwst/assign_wcs/nirspec.py#L1433-L1446) uses a [velocity factor](https://github.com/spacetelescope/jwst/blob/3.0.0/jwst/assign_wcs/util.py#L948-L966) of 1/(1 + VELOSYS/c) with consistent units. The observatory velocity and the moving target's range rate are different quantities.

The [velocity aberration scale](https://archive.stsci.edu/jwst/keyword/latest/meta_velocity_aberration_scale_factor.html) is checked from β = v/c, s = sqrt(1 − β·β), q = β·n. The expected scale is (1 + q)/s and the apparent direction is [s n + β(1 + q/(1 + s))]/(1 + q). In the 43 cases this matches the recorded scale and apparent pointing to numerical precision. Agreement of stored quantities is an internal consistency check, not a measurement of absolute astrometric accuracy.

Two extra fields were selected by apparent sky offset in a catalog query before reading their corrections. These [additional pointings](data/offsets.csv) are outside the 68. The angular separations of the catalog target and the reference point from the headers are 25.22 and 13.03 arcseconds. We required the predictions to differ by more than 1 m/s for a velocity comparison and 10 ms for a time comparison, and absolute residuals below 0.3 m/s or 1 ms for agreement. The SDSS field resolves the velocity choice only. The Arches field resolves the time choice only. At Arches the reference velocity is numerically closer but the predictions differ by only 0.114 m/s.

## Time fields

In [186 table entries](data/timing.csv) we compare the archived barycentric time minus UTC to the first-order diagnostic 69.184 s + r·n/c. We extrapolate the observatory position linearly from EPH_TIME with the header velocity. The fields are MJDs or JDs in days, and `record` is converted to MJD if necessary. See the [original byte ranges](data/time_sources.csv). For three moving exposures there are 155 GROUP endpoints and 21 INT_TIMES values. One fixed exposure has seven endpoints and three integration times. These repeated records do not add independent pointings. The estimate tests a projection convention, omitting finite-distance, relativistic and higher-order terms. No offset to UTC acquisition time is inferred. See [JWST time keeping](https://jwst-docs.stsci.edu/jwst-observatory-characteristics/jwst-time-keeping-accuracy-and-precision) for field-specific caveats. The three sampled moving headers have zero TDB-BEG, TDB-MID and TDB-END. The table tests use separate populated values.

An additional diagnostic uses the [historical time-difference routine](https://github.com/spacetelescope/jwst/blob/a0acab1b4b58e396431a6f137e94680d28b833cb/jwst/lib/utc_to_tdb.py#L74-L113). At these dates binary64 MJD spacing is 2⁻³⁷ days. A 1,000 s difference of rounded delays would imply a velocity grid of 299792458 × 86400 × 2⁻³⁷ / 1000 ≈ 0.18846235 m/s. All 68 velocities match that grid after rounding to 0.01 m/s. Finer nested grids also match. The test cannot determine the precise interval or the current production code. The [transfer of timing code to SDP](https://github.com/spacetelescope/jwst/pull/6996) limits inference about processing order.

## Spectra

The [eight Europa visits](data/europa.csv) use disk-integrated spectra from [archived cubes](data/cubes.csv). The speed estimates in this subsection are in km/s. The solar template is the [ACE-FTS spectrum](https://doi.org/10.5281/zenodo.19916162) from [Bhusal et al.](https://doi.org/10.3847/1538-4357/ae77f2). We used the windows 4.42–4.60, 4.60–4.80 and 4.80–5.00 μm. For each window we smoothed the template in wavenumber to resolving power 3365 at the window midpoint. Each spectrum was divided by a Gaussian-smoothed version with a six-sample standard deviation and then mean centered over the window. The normalized dot product was recorded every 0.5 km/s from −140 to +140 km/s.

The verifier starts at the [24 archived correlation curves](data/correlations.csv). It interpolates each peak using the adjacent samples, then takes the median of the three window estimates. The predicted reflected-light velocity is the sum of heliocentric range rate and JWST-relative range rate from [JPL Horizons](data/ephemeris.csv), minus the candidate correction. The scatter is the population standard deviation of measured minus predicted values across visits. Spectral zero points, reflection geometry, line spread functions and surface structure may contribute to the remaining offset. No cross-object generalization has been verified.

For a fresh copy, run `python -B verify.py`. The checks cover the contents of the data tables and the reported arithmetic. They do not repeat image calibration, spectral extraction or live archive downloads. The optional `python -B plot.py` regenerates the plot. The logarithmic axis shows absolute deviations and overlapping points are displaced vertically for visibility.

## Acknowledgements

We thank the observing teams and the NASA/ESA/CSA James Webb Space Telescope mission. The underlying observations come from the [Mikulski Archive for Space Telescopes](https://mast.stsci.edu/) at the Space Telescope Science Institute, operated by AURA for NASA. Program IDs are 1022, 1049, 1050, 1191, 1231, 1244, 1250, 1328, 1373, 4023, 5094, 6581 and 9230. The additional fixed controls use 1355 and 7169. See [mission acknowledgements](https://archive.stsci.edu/publishing/mission-acknowledgements). The publicly available material and the authors of the original programs are credited separately from the analysis presented here.
