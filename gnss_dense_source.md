# GNSS replay: two independently processed orbit products, archived excerpts

The earlier plan called for a complete daily CNES/CLS final SP3. Instead, two public,
co-temporal, 5-minute archive excerpts were retrieved from the Stanford NavLab
`gnss_lib_py` test repository. Their original bytes were checked against Git blob
IDs and SHA-256 before extraction. No claim is made that the archived test files
are complete or byte-identical to their original data-center distributions.

Pinned repository revision: `2d26888e2fcd13ebb2d640630de9aa679339c4c9`.

| Product | Archive name | Git blob SHA-1 | SHA-256 | Body epochs (GPST) |
|---|---|---|---|---|
| CODE/AIUB MGEX final (filename) | COD0MGXFIN_20211180000_01D_05M_ORB.SP3 | 2275a0cbcdf39db78f3731f614873e0b7f6a7c65 | 6f43c30bffdc7314eaa9a9bb122a024fc87ba071e8cd19858a0459f2cc940391 | 73, Apr 28 18:00–Apr 29 00:00 |
| CNES/CLS/GRGS (header; delivery class not confirmed) | grg21553.sp3 | c768dab78e7bd1dc71aa4f81dd23323feb9d13d4 | 22a0576896ba0b12f91153cdaca5cd01b739c41bbae8aa787bf26cf39bdf18bd | 55, Apr 28 18:00–22:30 |

- [CODE archive](https://github.com/Stanford-NavLab/gnss_lib_py/blob/2d26888e2fcd13ebb2d640630de9aa679339c4c9/data/unit_test/sp3/COD0MGXFIN_20211180000_01D_05M_ORB.SP3)
- [GRGS archive](https://github.com/Stanford-NavLab/gnss_lib_py/blob/2d26888e2fcd13ebb2d640630de9aa679339c4c9/data/unit_test/sp3/grg21553.sp3)
- [CODE MGEX product reference in SP3 comment](https://doi.org/10.7892/boris.75882.3)
- [CNES/CLS product catalog](https://igsac-cnes.cls.fr/html/products.html)
- [IGS products](https://igs.org/products/)

Both headers identify IGb14, position mode, GPS time and 300 s spacing.
CODE #d header declares 289 epochs and GRGS #c declares 288; both begin at
00:00 in the header although the actual excerpt begins at 18:00. This mismatch
is explicitly allowed only for these pinned excerpts with known body counts.
Product generation timestamp is not available in the retained headers.
Satellite clock fields are ignored. No clock correction is inferred.

Raw bytes remain obtainable by pinned Git blob; the project stores only extracted
positions plus raw and fixture hashes. To regenerate from downloaded archive
files (not reconstructed or re-exported files), put both files in a directory
and run `python gnss_dense.py <directory>` followed by
`python gnss_dense.py > gnss_dense.json`. Both files use the exact same
satellites G01, G02, G03, G05 selected before results. Fixed comparison window
19:00–22:00 GPST, 28 April 2021; common interpolation support 18:00–22:30.

References are orbit products, not raw measurements or statistically independent
truth. Analysis centers can share tracking observations and common standards.
No actual maneuver or physical conjunction took place in this replay.
