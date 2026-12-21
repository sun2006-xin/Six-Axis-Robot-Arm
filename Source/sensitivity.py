"""Scenario analysis only. Assume radial contact, quasi-static lift and uniform ring temperature."""
import csv,itertools
from pathlib import Path
out=Path("Analysis")
out.mkdir(exist_ok=True)
with (out/"sensitivity.csv").open("w",newline="") as f:
 w=csv.writer(f)
 w.writerow(["force_per_pad_N","friction","transmission_efficiency","required_shaft_Nm","ideal_vertical_capacity_N","static_ratio_to_100g"])
 for force,mu,eta in itertools.product((2,4,6),(.06,.15,.25,.35,.50),(.5,.7,.9)):
  w.writerow([force,mu,eta,*[round(x,6) for x in (2*force*.0072/eta,2*mu*force,2*mu*force/.980665)]])
with (out/"bearing_thermal.csv").open("w",newline="") as f:
 w=csv.writer(f)
 w.writerow(["dT_Al_K","dT_steel_K","outer_clearance_change_um","inner_interference_change_um","retainer_gap_change_um"])
 for a,b in itertools.product((-10,0,10,20,30,40),repeat=2):
  diff=23e-6*a-12e-6*b
  w.writerow([a,b,*[round(x*1000,4) for x in (100*diff,80*diff,10.1*23e-6*a-10*12e-6*b)]])
