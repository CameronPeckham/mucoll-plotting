import os
import uproot
import awkward as ak
import numpy as np
import matplotlib.pyplot as plt


root_file = "/Users/cameronpeckham/Documents/Research/mucoll/jobs/job_0_WW/reco_output_0.edm4hep.root"


with uproot.open(root_file) as f:
    gen_status = f["events"]["MCParticles"]["MCParticles.generatorStatus"].array(library="ak")
    print(gen_status.show())
