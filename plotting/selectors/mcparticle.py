import uproot
import awkward as ak


class MCParticleFinalStateSelector:
    name = "mcparticle"
    object_label = "MCParticles"

    def load_momentum(self, root_file):
        with uproot.open(root_file) as f:
            tree = f["events"]
            px_all = tree["MCParticles"]["MCParticles.momentum.x"].array(library="ak")
            py_all = tree["MCParticles"]["MCParticles.momentum.y"].array(library="ak")
            pz_all = tree["MCParticles"]["MCParticles.momentum.z"].array(library="ak")
            status_all = tree["MCParticles"]["MCParticles.generatorStatus"].array(library="ak")
        
        mask = status_all == 1
        px = px_all[mask]
        py = py_all[mask]
        pz = pz_all[mask]
        return px, py, pz

    def load_counts(self, root_file):
        with uproot.open(root_file) as f:
            tree = f["events"]
            status = tree["MCParticles"]["MCParticles.generatorStatus"].array(library="ak")
        return ak.to_numpy(ak.sum(status == 1, axis=1))