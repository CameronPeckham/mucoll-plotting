import os
import uproot
import awkward as ak
import numpy as np
import matplotlib.pyplot as plt


root_file = "/Users/cameronpeckham/Documents/Research/mucoll/jobs/job_0_WW/reco_output_0.edm4hep.root"


# with uproot.open(root_file) as f:
#     test = f["events"]["MCParticles"]["MCParticles.generatorStatus"].array(library="ak")
#     print(test.keys())

status = [0,1,2,0,0,0,1,0,0,1,1,1,2]
print(status == 1)