import hashlib
import unittest
from datetime import timedelta
from pathlib import Path
import numpy as np
from gnss_dense import (HERE, SOURCES, IDS, DT, ORIGIN, START, END, extract,
                        read_fixture, reference, initial_states, experiment)


class DenseChecks(unittest.TestCase):
    def test_hash_and_fixture(self):
        for name, count, digest in (
            ("code",73,"edb7d292a52b19aa3e9da50b8bef72d66461f03400e18197df37ef2b3b237d1a"),
            ("grgs",55,"0ba9430505edae93c2bc23ef101bf7ffaf61af123cf48b764ac1df3514b54534")):
            raw=(HERE/("gnss_"+name+".txt")).read_bytes()
            self.assertEqual(hashlib.sha256(raw).hexdigest(),digest)
            data=read_fixture(raw.decode(),count)
            self.assertEqual(data.shape,(count,4,3))
            lines=raw.decode().splitlines()
            for bad in (lines[1:], [lines[0]]+lines[:-1],
                        [lines[0].replace(lines[0].split()[1],"nan")]+lines[1:]):
                with self.assertRaises(ValueError):
                    read_fixture("\n".join(bad),count)

    def test_parser(self):
        header = ("#dP2021  4 28  0  0  0.00000000     289 d+D   IGb14 FIT AIUB\n"
                  "## 2155 259200.00000000   300.00000000 59332 0.0000000000000\n"
                  "%c M  cc GPS ccc cccc cccc cccc ccccc ccccc ccccc ccccc\n")
        rows=(HERE/"gnss_code.txt").read_text().splitlines()[:2]
        epochs=[]
        for i,row in enumerate(rows):
            epoch = ORIGIN + timedelta(seconds=i*DT)
            positions = row.split()[1:]
            epochs.append(("*  %d %2d %2d %2d %2d  0.00000000\n" %
                (epoch.year, epoch.month, epoch.day, epoch.hour, epoch.minute)) +
                "".join("P"+sat+"".join(f"{float(v):14.6f}" for v in positions[j*3:j*3+3])+"\n"
                        for j,sat in enumerate(IDS)))
        raw=header+"".join(epochs)+"EOF\n"
        self.assertEqual(extract(raw.encode(),2,289).splitlines(),rows)
        for bad in (raw.replace("GPS","UTC"), header+epochs[0]+epochs[0]+"EOF\n",
                    raw.replace("PG01","PG02",1), raw.replace("PG05","PG06",1),
                    raw.replace("EOF",""),raw.replace("300.00000000","900.00000000")):
            with self.assertRaises(ValueError):
                extract(bad.encode(),2,289)

    def test_history_only(self):
        data=read_fixture((HERE/"gnss_code.txt").read_text(),73)
        for conf in ((9,1),(13,1),(5,3),(5,1)):
            altered=data.copy()
            altered[START+1:]=np.nan
            np.testing.assert_array_equal(initial_states(data,conf),initial_states(altered,conf))

    def test_reference_interior_and_boundary(self):
        data=np.zeros((55,4,3))
        for t in (5432.,-50., 20000.):
            data[:,0,0]=(np.arange(55)-START)*DT-t
            data[:,0,1]=100.
            expected=np.clip(t,0,(END-START)*DT)
            for stride,stencil in ((1,9),(1,7),(3,7)):
                r=reference(data,(0,1),stride,stencil)
                self.assertAlmostEqual(r["seconds"],expected,places=6)
                self.assertAlmostEqual(r["range_m"],np.hypot(expected-t,100),places=6)

    def test_replay(self):
        out=experiment()
        p=out["product_comparison"]
        self.assertTrue(all(.02<x<.04 for x in p["max_position_difference_m"]))
        for product in out["products"].values():
            nominal,fine,equal_span,sparse,equal_order=product["runs"]
            self.assertGreater(max(nominal["max_position_error_m"]),400)
            np.testing.assert_allclose(nominal["max_position_error_m"],
                                       fine["max_position_error_m"],atol=.001,rtol=0)
            self.assertTrue(5000 < max(sparse["max_position_error_m"]) < 5050)
            self.assertLess(max(equal_span["max_position_error_m"]),400)
            self.assertLess(max(equal_order["max_position_error_m"]),460)
            for row,ref in zip(nominal["pairs"],product["references"]):
                # Correct initial boundary is not evidence of forecast skill.
                self.assertTrue(row["minimum_at_initial_epoch"])
                self.assertEqual(ref["five_min_9"]["seconds"],0.)
                self.assertLess(abs(row["range_delta_m"]),.01)
                self.assertGreater(row["sample_max_abs_range_error_m"],250)
            for ref in product["references"]:
                for key in ("five_min_7","fifteen_min_7"):
                    self.assertLess(abs(ref[key]["range_m"]-ref["five_min_9"]["range_m"]),.001)
