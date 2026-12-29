# Candidate independent GNSS orbit product for the next replay

Date checked: 2026-12-29

## Why this source

The current GPS pair replay uses 15-minute IGS14 positions from a GeoRinex test archive. The next pre-registered targets in `PROGRESS.md` are G01/G02 and G03/G05. A denser, independently produced orbit series is needed before comparing encounter-time and range residuals.

The CNES/CLS IGS Analysis Center documents daily final products named:

`GRG0OPSFIN_YYYYDDD0000_01D_05M_ORB.SP3`

The product contains GPS, GLONASS and Galileo ephemerides at 5-minute intervals. CNES/CLS states that final products are available through IGS data centers. The IGS product description explains that final combined orbits are generated weekly and are the most consistent/highest-quality combined solution class.

Sources checked on 2026-12-29:
- CNES/CLS product catalogue: https://igsac-cnes.cls.fr/html/products.html
- IGS product description: https://www.igs.org/products/
- IGS product access locations: https://www.igs.org/products-access/
- NASA CDDIS orbit product description: https://cddis.nasa.gov/Data_and_Derived_Products/GNSS/orbit_and_clock_products.html

## Proposed replay protocol

1. Obtain one daily 5-minute final SP3 file for a date with complete coverage of G01, G02, G03 and G05.
2. Preserve the original compressed/downloaded bytes and record SHA-256, source URL, product filename, SP3 header, time system, coordinate frame, and product generation date.
3. Parse only the four pre-registered satellites. Reject missing epochs, duplicate epochs, non-monotonic timestamps, missing position records, and sentinel/missing coordinates.
4. Use a fixed common epoch interval for each pair. Do not select or replace pairs after viewing encounter results.
5. Compare a history-only propagated prediction with later SP3 epochs. Keep future epochs out of initialization. Report position residuals by satellite and RTN component, pair range residual, minimum-range epoch difference, and sampling/interpolation sensitivity.
6. Treat the second analysis-center product, if available for the same day, as a product-to-product comparison—not as truth. Do not convert a 5-minute final orbit series into an independent measurement of physical separation.

## Status and limitation

This run confirmed the documented 5-minute product family and public IGS distribution routes. It did not retrieve, hash, parse, or validate a daily SP3 file. Therefore no new orbit-accuracy result or test pass is claimed. The next executable step is obtaining the actual product bytes and freezing the four-satellite fixture.
